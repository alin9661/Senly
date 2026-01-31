import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.document import DocumentStatus


class DocumentBrief(BaseModel):
    id: uuid.UUID
    title: str
    filename: str | None
    file_type: str | None
    status: DocumentStatus
    word_count: int | None
    ingested_at: datetime

    model_config = {"from_attributes": True}


class DocumentDetail(BaseModel):
    id: uuid.UUID
    title: str
    filename: str | None
    file_type: str | None
    raw_text: str | None
    summary: str | None
    status: DocumentStatus
    page_count: int | None
    word_count: int | None
    ingested_at: datetime
    processed_at: datetime | None
    metadata: dict

    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    items: list[DocumentBrief]
    total: int
