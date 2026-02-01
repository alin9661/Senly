from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str
    thread_id: str | None = None


class ChatResponse(BaseModel):
    thread_id: str
    status: str  # "completed" | "awaiting_review" | "error"
    answer: str | None = None
    draft_answer: str | None = None
    sources: list[dict] = []
    entities_found: list[dict] = []
    tools_used: list[str] = []
    confidence: float | None = None


class ReviewRequest(BaseModel):
    approved: bool
    edited_answer: str | None = None
    feedback: str | None = None


class ReviewResponse(BaseModel):
    thread_id: str
    status: str  # "completed" | "rejected"
    final_answer: str | None = None
    sources: list[dict] = []


class ChatHistoryMessage(BaseModel):
    role: str
    content: str
    metadata: dict = {}


class ChatHistoryResponse(BaseModel):
    thread_id: str
    messages: list[ChatHistoryMessage]
