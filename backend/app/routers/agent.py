import logging
import uuid

from fastapi import APIRouter, HTTPException
from langgraph.types import Command

from app.agent.graph import get_compiled_agent
from app.schemas.agent import (
    ChatHistoryMessage,
    ChatHistoryResponse,
    ChatRequest,
    ChatResponse,
    ReviewRequest,
    ReviewResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a message to the research agent."""
    thread_id = request.thread_id or str(uuid.uuid4())
    agent = get_compiled_agent()

    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    config = {"configurable": {"thread_id": thread_id}}

    try:
        result = await agent.ainvoke(
            {
                "messages": [("user", request.message)],
                "query": request.message,
            },
            config=config,
        )

        # Check if the agent is paused at human_review (interrupt)
        state = await agent.aget_state(config)

        if state.next and "human_review" in state.next:
            return ChatResponse(
                thread_id=thread_id,
                status="awaiting_review",
                draft_answer=result.get("draft_answer", ""),
                sources=result.get("source_citations", []),
                entities_found=result.get("entity_results", []),
                tools_used=result.get("tools_called", []),
                confidence=result.get("confidence"),
            )
        else:
            return ChatResponse(
                thread_id=thread_id,
                status="completed",
                answer=result.get("final_answer", result.get("draft_answer", "")),
                sources=result.get("source_citations", []),
                entities_found=result.get("entity_results", []),
                tools_used=result.get("tools_called", []),
                confidence=result.get("confidence"),
            )

    except Exception as e:
        logger.error(f"Agent chat error: {e}", exc_info=True)
        return ChatResponse(
            thread_id=thread_id,
            status="error",
            answer=f"An error occurred: {str(e)}",
        )


@router.post("/chat/{thread_id}/resume", response_model=ReviewResponse)
async def resume_after_review(thread_id: str, review: ReviewRequest):
    """Resume agent after human reviews the draft answer."""
    agent = get_compiled_agent()

    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    config = {"configurable": {"thread_id": thread_id}}

    # Verify thread exists
    state = await agent.aget_state(config)
    if not state.values:
        raise HTTPException(status_code=404, detail="Thread not found")

    try:
        result = await agent.ainvoke(
            Command(resume={
                "approved": review.approved,
                "edited_answer": review.edited_answer,
                "feedback": review.feedback,
            }),
            config=config,
        )

        return ReviewResponse(
            thread_id=thread_id,
            status="completed" if review.approved else "rejected",
            final_answer=result.get("final_answer"),
            sources=result.get("source_citations", []),
        )

    except Exception as e:
        logger.error(f"Agent resume error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/chat/{thread_id}/history", response_model=ChatHistoryResponse)
async def get_history(thread_id: str):
    """Get conversation history for a thread."""
    agent = get_compiled_agent()

    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")

    config = {"configurable": {"thread_id": thread_id}}

    state = await agent.aget_state(config)
    if not state.values:
        raise HTTPException(status_code=404, detail="Thread not found")

    messages = []
    for msg in state.values.get("messages", []):
        role = getattr(msg, "type", "unknown")
        content = msg.content if hasattr(msg, "content") else str(msg)
        messages.append(ChatHistoryMessage(
            role=role,
            content=content,
        ))

    return ChatHistoryResponse(thread_id=thread_id, messages=messages)
