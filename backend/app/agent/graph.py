import logging
from typing import Literal

from langgraph.graph import END, START, StateGraph

from app.agent.checkpointer import get_checkpointer
from app.agent.nodes import (
    deliver_answer,
    fetch_sec_filing_node,
    grade_results,
    human_review,
    query_graph_node,
    route_query,
    search_documents_node,
    search_entities_node,
    synthesize_answer,
)
from app.agent.state import ResearchState

logger = logging.getLogger(__name__)

_compiled_agent = None


def _route_decision(state: ResearchState) -> list[str]:
    """Decide which tool nodes to fan out to based on routing decision."""
    tools = state.get("tools_called", [])
    destinations = []

    tool_to_node = {
        "search_documents": "search_documents_node",
        "search_entities": "search_entities_node",
        "query_knowledge_graph": "query_graph_node",
        "fetch_sec_filing": "fetch_sec_filing_node",
    }

    for tool_name in tools:
        node = tool_to_node.get(tool_name)
        if node:
            destinations.append(node)

    if not destinations:
        destinations.append("search_documents_node")

    return destinations


def _grade_decision(state: ResearchState) -> Literal["retry", "synthesize"]:
    """After grading, decide to retry or synthesize."""
    if not state.get("context_sufficient", False):
        return "retry"
    return "synthesize"


def _hitl_decision(state: ResearchState) -> Literal["deliver", "end"]:
    """After HITL review, decide to deliver or end."""
    if state.get("human_approved", False):
        return "deliver"
    return "end"


def build_graph() -> StateGraph:
    """Build the research agent graph."""
    workflow = StateGraph(ResearchState)

    # Add all nodes
    workflow.add_node("route_query", route_query)
    workflow.add_node("search_documents_node", search_documents_node)
    workflow.add_node("search_entities_node", search_entities_node)
    workflow.add_node("query_graph_node", query_graph_node)
    workflow.add_node("fetch_sec_filing_node", fetch_sec_filing_node)
    workflow.add_node("grade_results", grade_results)
    workflow.add_node("synthesize_answer", synthesize_answer)
    workflow.add_node("human_review", human_review)
    workflow.add_node("deliver_answer", deliver_answer)

    # Entry point
    workflow.add_edge(START, "route_query")

    # Route query fans out to tool nodes
    workflow.add_conditional_edges(
        "route_query",
        _route_decision,
        [
            "search_documents_node",
            "search_entities_node",
            "query_graph_node",
            "fetch_sec_filing_node",
        ],
    )

    # All tool nodes converge to grade_results
    workflow.add_edge("search_documents_node", "grade_results")
    workflow.add_edge("search_entities_node", "grade_results")
    workflow.add_edge("query_graph_node", "grade_results")
    workflow.add_edge("fetch_sec_filing_node", "grade_results")

    # Grade results: retry or synthesize
    workflow.add_conditional_edges(
        "grade_results",
        _grade_decision,
        {
            "retry": "route_query",
            "synthesize": "synthesize_answer",
        },
    )

    # Synthesis -> HITL review
    workflow.add_edge("synthesize_answer", "human_review")

    # HITL outputs are handled by Command in human_review node
    # deliver_answer -> END
    workflow.add_edge("deliver_answer", END)

    return workflow


def get_compiled_agent():
    """Get or create the compiled agent singleton."""
    global _compiled_agent
    if _compiled_agent is None:
        workflow = build_graph()
        checkpointer = get_checkpointer()
        _compiled_agent = workflow.compile(checkpointer=checkpointer)
        logger.info("Research agent graph compiled")
    return _compiled_agent


def reset_compiled_agent():
    """Reset the compiled agent (used when checkpointer changes)."""
    global _compiled_agent
    _compiled_agent = None
