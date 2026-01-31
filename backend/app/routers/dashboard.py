from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.document import Document, DocumentStatus
from app.models.entity import Entity
from app.models.relationship import Relationship

router = APIRouter()


class DashboardStats(BaseModel):
    total_documents: int
    processed_documents: int
    failed_documents: int
    total_entities: int
    total_relationships: int


class FreshnessEntry(BaseModel):
    source: str
    total: int
    oldest_days: float | None
    newest_days: float | None


@router.get("/stats", response_model=DashboardStats)
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Get aggregate counts."""
    docs = await db.execute(select(func.count(Document.id)))
    processed = await db.execute(
        select(func.count(Document.id)).where(Document.status == DocumentStatus.COMPLETED)
    )
    failed = await db.execute(
        select(func.count(Document.id)).where(Document.status == DocumentStatus.FAILED)
    )
    entities = await db.execute(select(func.count(Entity.id)))
    rels = await db.execute(select(func.count(Relationship.id)))

    return DashboardStats(
        total_documents=docs.scalar_one(),
        processed_documents=processed.scalar_one(),
        failed_documents=failed.scalar_one(),
        total_entities=entities.scalar_one(),
        total_relationships=rels.scalar_one(),
    )


@router.get("/freshness")
async def get_freshness(db: AsyncSession = Depends(get_db)):
    """Get data freshness statistics by file type."""
    result = await db.execute(
        select(
            Document.file_type,
            func.count(Document.id).label("total"),
            func.extract("epoch", func.now() - func.min(Document.ingested_at)).label("oldest_seconds"),
            func.extract("epoch", func.now() - func.max(Document.ingested_at)).label("newest_seconds"),
        )
        .where(Document.status == DocumentStatus.COMPLETED)
        .group_by(Document.file_type)
    )

    entries = []
    for row in result.all():
        entries.append(FreshnessEntry(
            source=row.file_type or "unknown",
            total=row.total,
            oldest_days=round(row.oldest_seconds / 86400, 1) if row.oldest_seconds else None,
            newest_days=round(row.newest_seconds / 86400, 1) if row.newest_seconds else None,
        ))
    return entries


@router.get("/quality")
async def get_quality(db: AsyncSession = Depends(get_db)):
    """Get data quality metrics."""
    avg_confidence = await db.execute(
        select(func.avg(Relationship.confidence))
    )
    entities_with_desc = await db.execute(
        select(func.count(Entity.id)).where(Entity.description.isnot(None))
    )
    total_entities = await db.execute(select(func.count(Entity.id)))

    total = total_entities.scalar_one()
    with_desc = entities_with_desc.scalar_one()

    return {
        "avg_relationship_confidence": round(avg_confidence.scalar_one() or 0, 3),
        "entity_description_coverage": round(with_desc / total, 3) if total > 0 else 0,
        "total_entities": total,
        "entities_with_description": with_desc,
    }
