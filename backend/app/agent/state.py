import operator
from typing import Annotated

from langgraph.graph import MessagesState


class ResearchState(MessagesState):
    """Extended state for the Senly research agent."""

    # Query analysis
    query: str = ""
    query_intent: str = ""  # factual, analytical, comparative, exploratory
    target_entities: list[str] = []

    # Tool results accumulation
    semantic_results: Annotated[list[dict], operator.add] = []
    entity_results: Annotated[list[dict], operator.add] = []
    graph_results: Annotated[list[dict], operator.add] = []
    filing_results: Annotated[list[dict], operator.add] = []

    # Grading
    context_sufficient: bool = False
    retrieval_attempts: int = 0

    # Synthesis
    draft_answer: str = ""
    source_citations: list[dict] = []
    confidence: float = 0.0

    # HITL
    human_approved: bool = False
    human_feedback: str = ""
    final_answer: str = ""

    # Metadata
    tools_called: Annotated[list[str], operator.add] = []
