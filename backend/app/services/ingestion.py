import os
import uuid
from datetime import datetime, timezone

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.document import Document, DocumentChunk, DocumentStatus
from app.models.entity import Entity, EntityType
from app.models.entity_mention import EntityMention
from app.models.relationship import Relationship
from app.services.entity_extraction import extract_entities_and_relationships
from app.services.embedding import generate_embedding
from app.services.pinecone_service import upsert_vectors
from app.sources.base import FetchedItem
from app.utils.pdf_parser import extract_text_from_pdf
from app.utils.text_chunker import chunk_text


async def ingest_document(file: UploadFile, db: AsyncSession) -> Document:
    """Ingest a document from a file upload."""
    file_ext = os.path.splitext(file.filename or "")[1].lower().lstrip(".")
    doc = Document(
        title=file.filename or "Untitled",
        filename=file.filename,
        file_type=file_ext,
        source_type="upload",
        status=DocumentStatus.PROCESSING,
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    try:
        # Save file to disk
        upload_path = os.path.join(settings.upload_dir, f"{doc.id}.{file_ext}")
        content = await file.read()
        os.makedirs(settings.upload_dir, exist_ok=True)
        with open(upload_path, "wb") as f:
            f.write(content)

        # Extract text
        if file_ext == "pdf":
            raw_text, page_count = extract_text_from_pdf(upload_path)
            doc.page_count = page_count
        else:
            raw_text = content.decode("utf-8", errors="replace")

        return await _process_document_text(doc, raw_text, file_ext, db)

    except Exception as e:
        doc.status = DocumentStatus.FAILED
        doc.metadata_ = {"error": str(e)}
        await db.commit()
        await db.refresh(doc)
        raise


async def ingest_from_source(item: FetchedItem, db: AsyncSession) -> Document | None:
    """Ingest a document from an external data source. Returns None if duplicate."""
    existing = await db.execute(
        select(Document).where(Document.external_id == item.external_id)
    )
    if existing.scalar_one_or_none():
        return None

    doc = Document(
        title=item.title,
        source_url=item.source_url,
        source_type=item.source_type,
        external_id=item.external_id,
        file_type="text",
        status=DocumentStatus.PROCESSING,
        metadata_=item.metadata,
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    try:
        return await _process_document_text(doc, item.raw_text, "text", db)
    except Exception as e:
        doc.status = DocumentStatus.FAILED
        doc.metadata_ = {**doc.metadata_, "error": str(e)}
        await db.commit()
        await db.refresh(doc)
        raise


async def ingest_structured_entities(
    entities_data: list[dict],
    relationships_data: list[dict],
    source_type: str,
    db: AsyncSession,
) -> dict:
    """Ingest structured entity/relationship data directly (no document pipeline).

    Used by sources that produce structured data (market data, corporate structure)
    rather than prose text.

    Returns dict with counts of created/updated entities and relationships.
    """
    entity_map: dict[str, Entity] = {}
    created_entities = 0
    created_relationships = 0

    for ent_data in entities_data:
        existing = await db.execute(
            select(Entity).where(
                Entity.name == ent_data["name"],
                Entity.entity_type == ent_data["type"],
            )
        )
        entity = existing.scalar_one_or_none()
        if not entity:
            entity = Entity(
                name=ent_data["name"],
                entity_type=EntityType(ent_data["type"]),
                description=ent_data.get("description"),
                metadata_=ent_data.get("metadata", {}),
            )
            db.add(entity)
            await db.flush()
            created_entities += 1
        else:
            # Update metadata if provided
            if ent_data.get("metadata"):
                entity.metadata_ = {**entity.metadata_, **ent_data["metadata"]}
        entity_map[ent_data["name"]] = entity

    for rel_data in relationships_data:
        source_entity = entity_map.get(rel_data["source"])
        target_entity = entity_map.get(rel_data["target"])
        if source_entity and target_entity:
            rel = Relationship(
                source_id=source_entity.id,
                target_id=target_entity.id,
                relation_type=rel_data["type"],
                confidence=rel_data.get("confidence", 0.8),
            )
            db.add(rel)
            created_relationships += 1

    await db.commit()
    return {
        "entities_created": created_entities,
        "relationships_created": created_relationships,
    }


async def _process_document_text(
    doc: Document, raw_text: str, file_type: str, db: AsyncSession
) -> Document:
    """Shared core: chunking -> embedding -> Pinecone -> entity extraction -> summary."""
    doc.raw_text = raw_text
    doc.word_count = len(raw_text.split())

    # Chunk text
    chunks = chunk_text(raw_text, chunk_size=500, overlap=50)

    # Process chunks: embed and store
    chunk_records = []
    vectors_to_upsert = []

    for i, (chunk_content, start_char, end_char) in enumerate(chunks):
        chunk_id = str(uuid.uuid4())

        chunk_record = DocumentChunk(
            document_id=doc.id,
            chunk_index=i,
            content=chunk_content,
            start_char=start_char,
            end_char=end_char,
            pinecone_id=chunk_id,
        )
        db.add(chunk_record)
        chunk_records.append(chunk_record)

        embedding = await generate_embedding(chunk_content)
        if embedding:
            vectors_to_upsert.append({
                "id": chunk_id,
                "values": embedding,
                "metadata": {
                    "document_id": str(doc.id),
                    "chunk_id": chunk_id,
                    "chunk_index": i,
                    "document_title": doc.title,
                    "file_type": file_type,
                    "word_count": len(chunk_content.split()),
                },
            })

    # Upsert to Pinecone
    if vectors_to_upsert:
        await upsert_vectors(vectors_to_upsert)

    # Extract entities and relationships
    extraction = await extract_entities_and_relationships(raw_text)

    entity_map: dict[str, Entity] = {}
    for ent_data in extraction.get("entities", []):
        existing = await db.execute(
            select(Entity).where(
                Entity.name == ent_data["name"],
                Entity.entity_type == ent_data["type"],
            )
        )
        entity = existing.scalar_one_or_none()
        if not entity:
            entity = Entity(
                name=ent_data["name"],
                entity_type=EntityType(ent_data["type"]),
                description=ent_data.get("description"),
            )
            db.add(entity)
            await db.flush()

        entity_map[ent_data["name"]] = entity

        mention = EntityMention(
            entity_id=entity.id,
            document_id=doc.id,
            mention_text=ent_data["name"],
            confidence=ent_data.get("confidence", 0.9),
        )
        db.add(mention)

    for rel_data in extraction.get("relationships", []):
        source_entity = entity_map.get(rel_data["source"])
        target_entity = entity_map.get(rel_data["target"])
        if source_entity and target_entity:
            rel = Relationship(
                source_id=source_entity.id,
                target_id=target_entity.id,
                relation_type=rel_data["type"],
                confidence=rel_data.get("confidence", 0.8),
                source_doc_id=doc.id,
            )
            db.add(rel)

    # Generate summary
    from app.services.synthesis import generate_summary
    doc.summary = await generate_summary(raw_text)

    # Mark complete
    doc.status = DocumentStatus.COMPLETED
    doc.processed_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(doc)

    return doc
