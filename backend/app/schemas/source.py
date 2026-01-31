import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.data_source import JobStatus, SourceType


# --- DataSourceConfig schemas ---


class DataSourceConfigCreate(BaseModel):
    source_type: SourceType
    name: str
    enabled: bool = True
    schedule_cron: str | None = None
    config: dict = {}


class DataSourceConfigUpdate(BaseModel):
    name: str | None = None
    enabled: bool | None = None
    schedule_cron: str | None = None
    config: dict | None = None


class DataSourceConfigResponse(BaseModel):
    id: uuid.UUID
    source_type: SourceType
    name: str
    enabled: bool
    schedule_cron: str | None
    config: dict
    last_run_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class DataSourceConfigListResponse(BaseModel):
    items: list[DataSourceConfigResponse]
    total: int


# --- IngestionJob schemas ---


class IngestionJobResponse(BaseModel):
    id: uuid.UUID
    source_config_id: uuid.UUID | None
    source_type: SourceType
    status: JobStatus
    trigger: str
    items_fetched: int
    items_ingested: int
    items_skipped: int
    error_message: str | None
    params: dict
    started_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class IngestionJobListResponse(BaseModel):
    items: list[IngestionJobResponse]
    total: int


# --- Fetch request schema ---


class FetchRequest(BaseModel):
    source_type: SourceType
    params: dict = {}
