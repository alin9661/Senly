from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.relationship import Relationship, RelationshipType
from app.schemas.relationship import RelationshipCreate, RelationshipDetail

router = APIRouter()


@router.get("", response_model=list[RelationshipDetail])
async def list_relationships(
    relation_type: RelationshipType | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    """List relationships with optional type filter."""
    query = select(Relationship)
    if relation_type:
        query = query.where(Relationship.relation_type == relation_type)
    query = query.order_by(Relationship.confidence.desc()).offset(skip).limit(limit)

    result = await db.execute(query)
    return [RelationshipDetail.model_validate(r) for r in result.scalars().all()]


@router.post("", response_model=RelationshipDetail)
async def create_relationship(
    data: RelationshipCreate,
    db: AsyncSession = Depends(get_db),
):
    """Manually create a relationship."""
    rel = Relationship(
        source_id=data.source_id,
        target_id=data.target_id,
        relation_type=data.relation_type,
        confidence=data.confidence,
        properties=data.properties,
        source_doc_id=data.source_doc_id,
    )
    db.add(rel)
    await db.commit()
    await db.refresh(rel)
    return RelationshipDetail.model_validate(rel)
