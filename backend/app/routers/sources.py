import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.data_source import DataSourceConfig, IngestionJob, JobStatus, SourceType
from app.schemas.source import (
    DataSourceConfigCreate,
    DataSourceConfigListResponse,
    DataSourceConfigResponse,
    DataSourceConfigUpdate,
    FetchRequest,
    IngestionJobListResponse,
    IngestionJobResponse,
)

router = APIRouter()


# --- DataSourceConfig CRUD ---


@router.post("/configs", response_model=DataSourceConfigResponse)
async def create_source_config(
    body: DataSourceConfigCreate, db: AsyncSession = Depends(get_db)
):
    config = DataSourceConfig(
        source_type=body.source_type,
        name=body.name,
        enabled=body.enabled,
        schedule_cron=body.schedule_cron,
        config=body.config,
    )
    db.add(config)
    await db.commit()
    await db.refresh(config)
    return config


@router.get("/configs", response_model=DataSourceConfigListResponse)
async def list_source_configs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(DataSourceConfig).order_by(DataSourceConfig.created_at.desc()))
    configs = result.scalars().all()
    return DataSourceConfigListResponse(items=configs, total=len(configs))


@router.get("/configs/{config_id}", response_model=DataSourceConfigResponse)
async def get_source_config(config_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    config = await db.get(DataSourceConfig, config_id)
    if not config:
        raise HTTPException(status_code=404, detail="Source config not found")
    return config


@router.put("/configs/{config_id}", response_model=DataSourceConfigResponse)
async def update_source_config(
    config_id: uuid.UUID,
    body: DataSourceConfigUpdate,
    db: AsyncSession = Depends(get_db),
):
    config = await db.get(DataSourceConfig, config_id)
    if not config:
        raise HTTPException(status_code=404, detail="Source config not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(config, field, value)

    await db.commit()
    await db.refresh(config)
    return config


@router.delete("/configs/{config_id}")
async def delete_source_config(config_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    config = await db.get(DataSourceConfig, config_id)
    if not config:
        raise HTTPException(status_code=404, detail="Source config not found")
    await db.delete(config)
    await db.commit()
    return {"status": "deleted"}


# --- On-demand fetch ---


@router.post("/fetch", response_model=IngestionJobResponse)
async def fetch_from_source(body: FetchRequest, db: AsyncSession = Depends(get_db)):
    """Trigger an on-demand fetch from an external data source."""
    from app.services.source_runner import run_source_fetch

    job = IngestionJob(
        source_type=body.source_type,
        status=JobStatus.RUNNING,
        trigger="manual",
        params=body.params,
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)

    try:
        result = await run_source_fetch(body.source_type, body.params, db)
        job.items_fetched = result["items_fetched"]
        job.items_ingested = result["items_ingested"]
        job.items_skipped = result["items_skipped"]
        job.status = JobStatus.COMPLETED
    except Exception as e:
        job.status = JobStatus.FAILED
        job.error_message = str(e)

    job.completed_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(job)
    return job


# --- IngestionJob listing ---


@router.get("/jobs", response_model=IngestionJobListResponse)
async def list_ingestion_jobs(
    source_type: SourceType | None = None,
    status: JobStatus | None = None,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    query = select(IngestionJob).order_by(IngestionJob.started_at.desc())
    count_query = select(func.count()).select_from(IngestionJob)

    if source_type:
        query = query.where(IngestionJob.source_type == source_type)
        count_query = count_query.where(IngestionJob.source_type == source_type)
    if status:
        query = query.where(IngestionJob.status == status)
        count_query = count_query.where(IngestionJob.status == status)

    total = (await db.execute(count_query)).scalar() or 0
    result = await db.execute(query.offset(offset).limit(limit))
    jobs = result.scalars().all()

    return IngestionJobListResponse(items=jobs, total=total)


@router.get("/jobs/{job_id}", response_model=IngestionJobResponse)
async def get_ingestion_job(job_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    job = await db.get(IngestionJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Ingestion job not found")
    return job


# --- Stats ---


@router.get("/stats")
async def get_source_stats(db: AsyncSession = Depends(get_db)):
    """Aggregate stats across all data sources."""
    # Total configs
    configs_count = (
        await db.execute(select(func.count()).select_from(DataSourceConfig))
    ).scalar() or 0

    # Jobs by status
    jobs_by_status = {}
    for status_val in JobStatus:
        count = (
            await db.execute(
                select(func.count())
                .select_from(IngestionJob)
                .where(IngestionJob.status == status_val)
            )
        ).scalar() or 0
        jobs_by_status[status_val.value] = count

    # Total items ingested
    total_ingested = (
        await db.execute(select(func.sum(IngestionJob.items_ingested)))
    ).scalar() or 0

    # Jobs by source type
    jobs_by_source = {}
    for st in SourceType:
        count = (
            await db.execute(
                select(func.count())
                .select_from(IngestionJob)
                .where(IngestionJob.source_type == st)
            )
        ).scalar() or 0
        jobs_by_source[st.value] = count

    return {
        "total_configs": configs_count,
        "jobs_by_status": jobs_by_status,
        "jobs_by_source": jobs_by_source,
        "total_items_ingested": total_ingested,
    }
