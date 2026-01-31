import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.entity import Entity, EntityType
from app.models.relationship import Relationship
from app.models.entity_mention import EntityMention
from app.models.document import Document
from app.schemas.entity import EntityBrief, EntityCreate, EntityDetail, EntityListResponse
from app.schemas.relationship import RelationshipDetail
from app.schemas.document import DocumentBrief

router = APIRouter()


@router.get("", response_model=EntityListResponse)
async def list_entities(
    entity_type: EntityType | None = None,
    search: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List entities with optional type filter and name search."""
    query = select(Entity)
    count_query = select(func.count(Entity.id))

    if entity_type:
        query = query.where(Entity.entity_type == entity_type)
        count_query = count_query.where(Entity.entity_type == entity_type)

    if search:
        query = query.where(Entity.name.ilike(f"%{search}%"))
        count_query = count_query.where(Entity.name.ilike(f"%{search}%"))

    query = query.order_by(Entity.name).offset(skip).limit(limit)

    result = await db.execute(query)
    total_result = await db.execute(count_query)

    return EntityListResponse(
        items=[EntityDetail.model_validate(e) for e in result.scalars().all()],
        total=total_result.scalar_one(),
    )


@router.get("/{entity_id}", response_model=EntityDetail)
async def get_entity(
    entity_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get entity detail."""
    result = await db.execute(select(Entity).where(Entity.id == entity_id))
    entity = result.scalar_one_or_none()
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")

    return EntityDetail.model_validate(entity)


@router.post("", response_model=EntityDetail)
async def create_entity(
    data: EntityCreate,
    db: AsyncSession = Depends(get_db),
):
    """Manually create an entity."""
    entity = Entity(
        name=data.name,
        entity_type=data.entity_type,
        description=data.description,
        metadata_=data.metadata,
    )
    db.add(entity)
    await db.commit()
    await db.refresh(entity)
    return EntityDetail.model_validate(entity)


@router.get("/{entity_id}/relationships", response_model=list[RelationshipDetail])
async def get_entity_relationships(
    entity_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get all relationships for an entity (as source or target)."""
    result = await db.execute(
        select(Relationship)
        .where(or_(Relationship.source_id == entity_id, Relationship.target_id == entity_id))
        .order_by(Relationship.confidence.desc())
    )
    rels = result.scalars().all()

    details = []
    for rel in rels:
        # Fetch entity names
        src = await db.execute(select(Entity.name).where(Entity.id == rel.source_id))
        tgt = await db.execute(select(Entity.name).where(Entity.id == rel.target_id))
        detail = RelationshipDetail.model_validate(rel)
        detail.source_entity_name = src.scalar_one_or_none()
        detail.target_entity_name = tgt.scalar_one_or_none()
        details.append(detail)

    return details


@router.get("/{entity_id}/documents", response_model=list[DocumentBrief])
async def get_entity_documents(
    entity_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get all documents that mention an entity."""
    result = await db.execute(
        select(Document)
        .join(EntityMention, EntityMention.document_id == Document.id)
        .where(EntityMention.entity_id == entity_id)
        .distinct()
        .order_by(Document.ingested_at.desc())
    )
    return [DocumentBrief.model_validate(d) for d in result.scalars().all()]
