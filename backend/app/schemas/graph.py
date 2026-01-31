import uuid

from pydantic import BaseModel


class GraphNode(BaseModel):
    id: uuid.UUID
    name: str
    type: str
    description: str | None = None
    metadata: dict = {}


class GraphEdge(BaseModel):
    id: uuid.UUID
    source: uuid.UUID
    target: uuid.UUID
    relation_type: str
    confidence: float
    source_doc_id: uuid.UUID | None = None


class GraphData(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
