import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.document import Document, DocumentStatus
from app.models.entity_mention import EntityMention
from app.models.entity import Entity
from app.schemas.document import DocumentBrief, DocumentDetail, DocumentListResponse
from app.schemas.entity import EntityBrief

router = APIRouter()


@router.post("/upload", response_model=DocumentBrief)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload a document and start the ingestion pipeline."""
    from app.services.ingestion import ingest_document

    doc = await ingest_document(file, db)
    return DocumentBrief.model_validate(doc)


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    status: DocumentStatus | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List documents with optional status filter."""
    query = select(Document)
    count_query = select(func.count(Document.id))

    if status:
        query = query.where(Document.status == status)
        count_query = count_query.where(Document.status == status)

    query = query.order_by(Document.ingested_at.desc()).offset(skip).limit(limit)

    result = await db.execute(query)
    total_result = await db.execute(count_query)

    return DocumentListResponse(
        items=[DocumentBrief.model_validate(d) for d in result.scalars().all()],
        total=total_result.scalar_one(),
    )


@router.get("/{document_id}", response_model=DocumentDetail)
async def get_document(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get document detail with chunks and entity mentions."""
    result = await db.execute(
        select(Document)
        .where(Document.id == document_id)
        .options(selectinload(Document.chunks))
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    return DocumentDetail.model_validate(doc)


@router.delete("/{document_id}")
async def delete_document(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Delete a document and its associated data."""
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    await db.delete(doc)
    await db.commit()
    return {"status": "deleted"}


@router.get("/{document_id}/entities", response_model=list[EntityBrief])
async def get_document_entities(
    document_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get all entities extracted from a document."""
    result = await db.execute(
        select(Entity)
        .join(EntityMention, EntityMention.entity_id == Entity.id)
        .where(EntityMention.document_id == document_id)
        .distinct()
    )
    return [EntityBrief.model_validate(e) for e in result.scalars().all()]
