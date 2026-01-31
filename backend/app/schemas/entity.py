import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.entity import EntityType


class EntityCreate(BaseModel):
    name: str
    entity_type: EntityType
    description: str | None = None
    metadata: dict = {}


class EntityBrief(BaseModel):
    id: uuid.UUID
    name: str
    entity_type: EntityType

    model_config = {"from_attributes": True}


class EntityDetail(BaseModel):
    id: uuid.UUID
    name: str
    entity_type: EntityType
    description: str | None
    metadata: dict
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class EntityListResponse(BaseModel):
    items: list[EntityDetail]
    total: int
