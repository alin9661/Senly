import json
import logging
import uuid

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.types import Command, interrupt

from app.agent.prompts import GRADING_PROMPT, ROUTING_PROMPT, SYNTHESIS_PROMPT
from app.agent.state import ResearchState
from app.agent.tools import (
    fetch_sec_filing,
    query_knowledge_graph,
    search_documents,
    search_entities,
)
from app.config import settings

logger = logging.getLogger(__name__)


def _get_model() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=settings.gemini_api_key,
    )


async def route_query(state: ResearchState) -> dict:
    """Analyze the query and decide which tools to call."""
    model = _get_model()
    query = state["query"] or (state["messages"][-1].content if state["messages"] else "")

    response = await model.ainvoke([
        SystemMessage(content=ROUTING_PROMPT),
        HumanMessage(content=f"User query: {query}"),
    ])

    try:
        # Parse JSON from model response
        text = response.content
        # Handle markdown code blocks
        if "```" in text:
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        decision = json.loads(text.strip())
    except (json.JSONDecodeError, IndexError):
        # Default: search documents and entities
        decision = {
            "intent": "factual",
            "tools": ["search_documents", "search_entities"],
            "entities": [],
        }

    return {
        "query": query,
        "query_intent": decision.get("intent", "factual"),
        "target_entities": decision.get("entities", []),
        "tools_called": decision.get("tools", ["search_documents"]),
    }


async def search_documents_node(state: ResearchState) -> dict:
    """Execute semantic search via Pinecone."""
    query = state["query"]
    result = await search_documents.ainvoke({"query": query, "top_k": 10})

    # Parse results into structured format for citations
    results = []
    if result and result != "No documents found matching the query.":
        for i, block in enumerate(result.split("\n---\n")):
            lines = block.strip().split("\n", 1)
            title = lines[0] if lines else ""
            content = lines[1] if len(lines) > 1 else ""
            # Extract score from title
            score = 0.0
            if "[Score:" in title:
                try:
                    score = float(title.split("[Score:")[1].split("]")[0].strip())
                    title = title.split("]", 1)[1].strip()
                except (ValueError, IndexError):
                    pass
            results.append({
                "index": i + 1,
                "title": title,
                "content": content[:500],
                "score": score,
                "source": "pinecone",
            })

    return {"semantic_results": results}


async def search_entities_node(state: ResearchState) -> dict:
    """Search for entities in the PostgreSQL database."""
    entities_found = []
    search_terms = state["target_entities"] or [state["query"]]

    for term in search_terms[:5]:
        result = await search_entities.ainvoke({"entity_name": term})
        if result and "No entities found" not in result:
            for line in result.split("\n"):
                if line.startswith("["):
                    entities_found.append({"name": line, "search_term": term})

    return {"entity_results": entities_found}


async def query_graph_node(state: ResearchState) -> dict:
    """Query the knowledge graph for relationships."""
    graph_results = []
    entities = state["target_entities"]

    for entity_name in entities[:3]:
        result = await query_knowledge_graph.ainvoke({"entity_name": entity_name, "hops": 1})
        if result and "not found" not in result:
            graph_results.append({"entity": entity_name, "graph": result})

    return {"graph_results": graph_results}


async def fetch_sec_filing_node(state: ResearchState) -> dict:
    """Fetch SEC filings for mentioned companies."""
    filing_results = []
    entities = state["target_entities"]

    for entity_name in entities[:2]:
        result = await fetch_sec_filing.ainvoke({"company_name": entity_name, "form_types": "10-K,10-Q"})
        if result and "No SEC filings found" not in result and "Failed" not in result:
            filing_results.append({"entity": entity_name, "filings": result[:2000]})

    return {"filing_results": filing_results}


async def grade_results(state: ResearchState) -> dict:
    """Evaluate whether retrieved context is sufficient."""
    total = (
        len(state.get("semantic_results", []))
        + len(state.get("entity_results", []))
        + len(state.get("graph_results", []))
        + len(state.get("filing_results", []))
    )
    attempts = state.get("retrieval_attempts", 0)

    if total == 0 and attempts < settings.agent_max_retrieval_attempts:
        return {
            "context_sufficient": False,
            "retrieval_attempts": attempts + 1,
        }

    # If we have some results or exhausted retries, proceed to synthesis
    return {
        "context_sufficient": True,
        "retrieval_attempts": attempts + 1,
    }


async def synthesize_answer(state: ResearchState) -> dict:
    """Generate a draft answer with source citations."""
    model = _get_model()
    query = state["query"]

    # Build context from all accumulated results
    sources_text = ""
    citation_list = []
    idx = 1

    for sr in state.get("semantic_results", [])[:5]:
        sources_text += f"\n[{idx}] {sr.get('title', 'Unknown')}\n{sr.get('content', '')}\n"
        citation_list.append({
            "index": idx,
            "title": sr.get("title", "Unknown"),
            "content": sr.get("content", "")[:300],
            "score": sr.get("score", 0),
        })
        idx += 1

    for gr in state.get("graph_results", [])[:3]:
        sources_text += f"\n[{idx}] Knowledge Graph: {gr.get('entity', '')}\n{gr.get('graph', '')}\n"
        citation_list.append({
            "index": idx,
            "title": f"Knowledge Graph: {gr.get('entity', '')}",
            "content": gr.get("graph", "")[:300],
            "score": 0.8,
        })
        idx += 1

    for fr in state.get("filing_results", [])[:2]:
        sources_text += f"\n[{idx}] SEC Filing: {fr.get('entity', '')}\n{fr.get('filings', '')[:1000]}\n"
        citation_list.append({
            "index": idx,
            "title": f"SEC Filing: {fr.get('entity', '')}",
            "content": fr.get("filings", "")[:300],
            "score": 0.9,
        })
        idx += 1

    if not sources_text.strip():
        draft = "I couldn't find sufficient information in the available documents and data sources to answer this question. Try uploading relevant documents or refining your query."
        return {
            "draft_answer": draft,
            "source_citations": [],
            "confidence": 0.0,
            "messages": [AIMessage(content=draft)],
        }

    prompt = SYNTHESIS_PROMPT.format(sources=sources_text, query=query)
    response = await model.ainvoke([
        SystemMessage(content="You are a research intelligence assistant for a hedge fund."),
        HumanMessage(content=prompt),
    ])

    # Estimate confidence based on result quality
    total_results = len(citation_list)
    avg_score = sum(c.get("score", 0) for c in citation_list) / max(total_results, 1)
    confidence = min(avg_score + 0.1 * total_results, 1.0)

    return {
        "draft_answer": response.content,
        "source_citations": citation_list,
        "confidence": round(confidence, 2),
    }


async def human_review(state: ResearchState) -> Command:
    """Pause for human review of the draft answer."""
    if not settings.agent_hitl_enabled:
        return Command(
            update={
                "human_approved": True,
                "final_answer": state["draft_answer"],
                "messages": [AIMessage(content=state["draft_answer"])],
            },
            goto="deliver_answer",
        )

    decision = interrupt({
        "draft_answer": state["draft_answer"],
        "sources": state["source_citations"],
        "confidence": state["confidence"],
        "tools_used": state.get("tools_called", []),
    })

    if decision.get("approved"):
        final = decision.get("edited_answer") or state["draft_answer"]
        return Command(
            update={
                "human_approved": True,
                "final_answer": final,
                "human_feedback": decision.get("feedback", ""),
                "messages": [AIMessage(content=final)],
            },
            goto="deliver_answer",
        )
    else:
        return Command(
            update={
                "human_approved": False,
                "human_feedback": decision.get("feedback", "Rejected by user"),
            },
            goto="__end__",
        )


async def deliver_answer(state: ResearchState) -> dict:
    """Finalize and deliver the answer."""
    return {
        "final_answer": state.get("final_answer", state.get("draft_answer", "")),
    }
