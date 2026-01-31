import uuid

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entity import Entity
from app.models.document import DocumentChunk
from app.schemas.entity import EntityBrief
from app.schemas.search import ChunkResult, SearchRequest, SearchResponse, SourceCitation
from app.services.embedding import generate_embedding
from app.services.entity_extraction import extract_entities_and_relationships
from app.services.pinecone_service import query_vectors
from app.services.synthesis import synthesize_answer


async def execute_search(request: SearchRequest, db: AsyncSession) -> SearchResponse:
    """Execute hybrid search: semantic + structured + AI synthesis."""

    # 1. Extract entities from query (lightweight extraction)
    query_entities = await _extract_query_entities(request.query)

    # 2. Generate query embedding
    query_embedding = await generate_embedding(request.query)

    # 3. Parallel retrieval
    # 3a. Semantic search via Pinecone
    semantic_results = []
    if query_embedding:
        pinecone_results = await query_vectors(
            embedding=query_embedding,
            top_k=request.top_k,
        )
        for match in pinecone_results:
            semantic_results.append(ChunkResult(
                chunk_id=match["id"],
                document_id=match["metadata"].get("document_id", ""),
                document_title=match["metadata"].get("document_title", "Unknown"),
                content="",  # Will be filled from DB
                score=match["score"],
            ))

    # 3b. Structured search via PostgreSQL
    entities_found = []
    for ent_name in query_entities:
        result = await db.execute(
            select(Entity).where(Entity.name.ilike(f"%{ent_name}%"))
        )
        for entity in result.scalars().all():
            entities_found.append(EntityBrief.model_validate(entity))

    # 4. Fetch chunk content from DB for semantic results
    sources_for_synthesis = []
    source_citations = []

    for i, sr in enumerate(semantic_results[:5]):
        # Fetch chunk content
        try:
            chunk_result = await db.execute(
                select(DocumentChunk).where(DocumentChunk.pinecone_id == sr.chunk_id)
            )
            chunk = chunk_result.scalar_one_or_none()
            if chunk:
                sr.content = chunk.content
                sources_for_synthesis.append({
                    "title": sr.document_title,
                    "content": chunk.content,
                })
                source_citations.append(SourceCitation(
                    index=i + 1,
                    document_id=uuid.UUID(sr.document_id) if sr.document_id else uuid.uuid4(),
                    document_title=sr.document_title,
                    chunk_content=chunk.content[:500],
                    relevance_score=sr.score,
                    confidence=sr.score,
                ))
        except Exception:
            continue

    # 5. Synthesize answer
    answer = await synthesize_answer(request.query, sources_for_synthesis)

    return SearchResponse(
        answer=answer,
        sources=source_citations,
        entities_found=entities_found,
        semantic_results=semantic_results,
        latency_ms=0,  # Will be set by router
    )


async def _extract_query_entities(query: str) -> list[str]:
    """Extract entity names from a search query."""
    try:
        result = await extract_entities_and_relationships(query)
        return [e["name"] for e in result.get("entities", [])]
    except Exception:
        return []
