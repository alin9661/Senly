import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import Enum, Index, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class EntityType(str, enum.Enum):
    COMPANY = "company"
    PERSON = "person"
    SECTOR = "sector"
    EVENT = "event"
    LOCATION = "location"
    PRODUCT = "product"
    FILING = "filing"
    FINANCIAL_METRIC = "financial_metric"


class Entity(Base):
    __tablename__ = "entities"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    entity_type: Mapped[EntityType] = mapped_column(
        Enum(EntityType, name="entity_type"), nullable=False
    )
    description: Mapped[str | None] = mapped_column(Text)
    metadata_: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    source_relationships = relationship(
        "Relationship", foreign_keys="Relationship.source_id", back_populates="source_entity"
    )
    target_relationships = relationship(
        "Relationship", foreign_keys="Relationship.target_id", back_populates="target_entity"
    )
    mentions = relationship("EntityMention", back_populates="entity")

    __table_args__ = (
        Index("idx_entities_type", "entity_type"),
        Index("idx_entities_name", "name"),
    )
