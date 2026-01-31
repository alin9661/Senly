import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import Enum, Float, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RelationshipType(str, enum.Enum):
    EMPLOYS = "employs"
    INVESTED_IN = "invested_in"
    ACQUIRED = "acquired"
    PARTNERS_WITH = "partners_with"
    COMPETES_WITH = "competes_with"
    OPERATES_IN = "operates_in"
    SUBSIDIARY_OF = "subsidiary_of"
    BOARD_MEMBER = "board_member"
    MENTIONED_WITH = "mentioned_with"
    SUPPLIES_TO = "supplies_to"
    FILED_BY = "filed_by"
    REPORTED_IN = "reported_in"
    OFFICER_OF = "officer_of"


class Relationship(Base):
    __tablename__ = "relationships"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    source_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("entities.id", ondelete="CASCADE"), nullable=False
    )
    target_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("entities.id", ondelete="CASCADE"), nullable=False
    )
    relation_type: Mapped[RelationshipType] = mapped_column(
        Enum(RelationshipType, name="relationship_type"), nullable=False
    )
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    properties: Mapped[dict] = mapped_column(JSONB, default=dict)
    source_doc_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("documents.id"), nullable=True
    )
    extracted_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    source_entity = relationship(
        "Entity", foreign_keys=[source_id], back_populates="source_relationships"
    )
    target_entity = relationship(
        "Entity", foreign_keys=[target_id], back_populates="target_relationships"
    )
    source_document = relationship("Document")

    __table_args__ = (
        Index("idx_rel_source", "source_id"),
        Index("idx_rel_target", "target_id"),
        Index("idx_rel_type", "relation_type"),
    )
