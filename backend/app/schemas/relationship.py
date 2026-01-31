import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.relationship import RelationshipType


class RelationshipCreate(BaseModel):
    source_id: uuid.UUID
    target_id: uuid.UUID
    relation_type: RelationshipType
    confidence: float = 1.0
    properties: dict = {}
    source_doc_id: uuid.UUID | None = None


class RelationshipDetail(BaseModel):
    id: uuid.UUID
    source_id: uuid.UUID
    target_id: uuid.UUID
    relation_type: RelationshipType
    confidence: float
    properties: dict
    source_doc_id: uuid.UUID | None
    extracted_at: datetime
    source_entity_name: str | None = None
    target_entity_name: str | None = None

    model_config = {"from_attributes": True}
