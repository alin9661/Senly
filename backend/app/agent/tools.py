import logging

from langchain_core.tools import tool

from app.services.pinecone_service import search_text
from app.sources.sec_edgar import SECEdgarSource

logger = logging.getLogger(__name__)


@tool
async def search_documents(query: str, top_k: int = 10) -> str:
    """Search financial documents using semantic search.
    Use this to find relevant document chunks about companies, filings, events, or topics.
    Returns matched document excerpts with relevance scores.

    Args:
        query: The search query to find relevant documents.
        top_k: Maximum number of results to return.
    """
    results = await search_text(query=query, top_k=top_k)
    if not results:
        return "No documents found matching the query."

    formatted = []
    for r in results:
        fields = r.get("fields", {})
        formatted.append(
            f"[Score: {r['score']:.3f}] {fields.get('document_title', 'Unknown')}\n"
            f"{fields.get('chunk_text', '')[:500]}"
        )
    return "\n---\n".join(formatted)


@tool
async def search_entities(entity_name: str) -> str:
    """Search for entities (companies, people, sectors, locations) in the knowledge graph.
    Use this to find specific entities and their metadata.

    Args:
        entity_name: Name of the entity to search for.
    """
    from sqlalchemy import select

    from app.database import async_session
    from app.models.entity import Entity

    async with async_session() as db:
        result = await db.execute(
            select(Entity).where(Entity.name.ilike(f"%{entity_name}%")).limit(10)
        )
        entities = result.scalars().all()

    if not entities:
        return f"No entities found matching '{entity_name}'."

    formatted = []
    for e in entities:
        desc = f" - {e.description}" if e.description else ""
        formatted.append(f"[{e.entity_type.value}] {e.name}{desc}")
    return "\n".join(formatted)


@tool
async def query_knowledge_graph(entity_name: str, hops: int = 1) -> str:
    """Explore the knowledge graph around an entity to find relationships.
    Returns connected entities and their relationships within N hops.
    Use this to understand how entities are related (acquisitions, subsidiaries, competitors, etc.).

    Args:
        entity_name: Name of the entity to explore from.
        hops: Number of relationship hops to traverse (1-3).
    """
    from sqlalchemy import select

    from app.database import async_session
    from app.models.entity import Entity
    from app.services.graph_service import get_neighborhood

    async with async_session() as db:
        result = await db.execute(
            select(Entity).where(Entity.name.ilike(f"%{entity_name}%")).limit(1)
        )
        entity = result.scalars().first()
        if not entity:
            return f"Entity '{entity_name}' not found in the knowledge graph."

        graph_data = await get_neighborhood(db, entity.id, hops=min(hops, 3))

    if not graph_data.nodes:
        return f"No relationships found for '{entity_name}'."

    node_names = {str(n.id): n.name for n in graph_data.nodes}
    formatted = [f"Knowledge graph around '{entity_name}' ({len(graph_data.nodes)} entities, {len(graph_data.edges)} relationships):"]
    for edge in graph_data.edges:
        source_name = node_names.get(str(edge.source), "?")
        target_name = node_names.get(str(edge.target), "?")
        formatted.append(f"  {source_name} --[{edge.relation_type}]--> {target_name} (confidence: {edge.confidence:.2f})")
    return "\n".join(formatted)


@tool
async def fetch_sec_filing(company_name: str, form_types: str = "10-K,10-Q") -> str:
    """Fetch recent SEC EDGAR filings for a company.
    Use this when the user asks about regulatory filings, financial statements, or SEC disclosures.

    Args:
        company_name: Name of the company to search SEC filings for.
        form_types: Comma-separated filing types (e.g. "10-K,10-Q,8-K").
    """
    source = SECEdgarSource()
    types_list = [t.strip() for t in form_types.split(",")]
    try:
        items = await source.fetch(query=company_name, form_types=types_list, limit=3)
    except Exception as e:
        logger.error(f"SEC filing fetch error: {e}")
        return f"Failed to fetch SEC filings: {e}"

    if not items:
        return f"No SEC filings found for '{company_name}'."

    formatted = []
    for item in items:
        meta = item.metadata or {}
        formatted.append(
            f"**{item.title}** (Filed: {meta.get('filing_date', 'N/A')})\n"
            f"{item.raw_text[:1500]}"
        )
    return "\n---\n".join(formatted)


@tool
async def summarize_text(text: str) -> str:
    """Summarize a long document or section of text.
    Use this when the user asks for a summary of specific content.

    Args:
        text: The text to summarize.
    """
    from app.services.synthesis import generate_summary

    result = await generate_summary(text)
    return result or "Could not generate summary."


ALL_TOOLS = [search_documents, search_entities, query_knowledge_graph, fetch_sec_filing, summarize_text]
