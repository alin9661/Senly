import uuid
from datetime import datetime

from pydantic import BaseModel

from app.schemas.entity import EntityBrief


class SearchRequest(BaseModel):
    query: str
    entity_types: list[str] | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    top_k: int = 10


class SourceCitation(BaseModel):
    index: int
    document_id: uuid.UUID
    document_title: str
    chunk_content: str
    relevance_score: float
    confidence: float


class ChunkResult(BaseModel):
    chunk_id: str
    document_id: str
    document_title: str
    content: str
    score: float


class SearchResponse(BaseModel):
    answer: str
    sources: list[SourceCitation]
    entities_found: list[EntityBrief]
    semantic_results: list[ChunkResult]
    latency_ms: int
