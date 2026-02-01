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
    from app.config import settings
    from app.models.data_source import SourceType as ST

    # Document-pipeline sources need AI + vector DB keys
    if body.source_type in (ST.SEC_EDGAR, ST.MASSIVE_NEWS):
        if not settings.gemini_api_key:
            raise HTTPException(400, "GEMINI_API_KEY not configured")
        if not settings.pinecone_api_key:
            raise HTTPException(400, "PINECONE_API_KEY not configured")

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


# --- Bulk fetch ---

# 50 companies by CIK for bulk population
TOP_COMPANIES = [
    # Tech (12)
    {"query": "Apple Inc", "cik": "320193"},
    {"query": "Microsoft Corp", "cik": "789019"},
    {"query": "Alphabet Inc", "cik": "1652044"},
    {"query": "Amazon.com Inc", "cik": "1018724"},
    {"query": "NVIDIA Corp", "cik": "1045810"},
    {"query": "Meta Platforms Inc", "cik": "1326801"},
    {"query": "Broadcom Inc", "cik": "1649338"},
    {"query": "Tesla Inc", "cik": "1318605"},
    {"query": "Adobe Inc", "cik": "796343"},
    {"query": "Salesforce Inc", "cik": "1108524"},
    {"query": "Advanced Micro Devices", "cik": "2488"},
    {"query": "Intel Corp", "cik": "50863"},
    # Financials (8)
    {"query": "JPMorgan Chase", "cik": "19617"},
    {"query": "Berkshire Hathaway", "cik": "1067983"},
    {"query": "Visa Inc", "cik": "1403161"},
    {"query": "Mastercard Inc", "cik": "1141391"},
    {"query": "Bank of America", "cik": "70858"},
    {"query": "Goldman Sachs", "cik": "886982"},
    {"query": "Morgan Stanley", "cik": "895421"},
    {"query": "Charles Schwab", "cik": "316709"},
    # Healthcare (8)
    {"query": "UnitedHealth Group", "cik": "731766"},
    {"query": "Johnson & Johnson", "cik": "200406"},
    {"query": "Eli Lilly", "cik": "59478"},
    {"query": "Pfizer Inc", "cik": "78003"},
    {"query": "AbbVie Inc", "cik": "1551152"},
    {"query": "Merck & Co", "cik": "310158"},
    {"query": "Thermo Fisher Scientific", "cik": "97745"},
    {"query": "Abbott Laboratories", "cik": "1800"},
    # Energy (5)
    {"query": "Exxon Mobil", "cik": "34088"},
    {"query": "Chevron Corp", "cik": "93410"},
    {"query": "ConocoPhillips", "cik": "1163165"},
    {"query": "Schlumberger", "cik": "87347"},
    {"query": "EOG Resources", "cik": "821189"},
    # Consumer (9)
    {"query": "Walmart Inc", "cik": "104169"},
    {"query": "Procter & Gamble", "cik": "80424"},
    {"query": "Costco Wholesale", "cik": "909832"},
    {"query": "Coca-Cola Co", "cik": "21344"},
    {"query": "PepsiCo Inc", "cik": "77476"},
    {"query": "McDonald's Corp", "cik": "63908"},
    {"query": "Nike Inc", "cik": "320187"},
    {"query": "Home Depot", "cik": "354950"},
    {"query": "Walt Disney Co", "cik": "1744489"},
    # Industrials (8)
    {"query": "Caterpillar Inc", "cik": "18230"},
    {"query": "Honeywell International", "cik": "773840"},
    {"query": "Union Pacific Corp", "cik": "100885"},
    {"query": "Lockheed Martin", "cik": "936468"},
    {"query": "Deere & Co", "cik": "315189"},
    {"query": "RTX Corp", "cik": "101829"},
    {"query": "General Electric", "cik": "40554"},
    {"query": "3M Co", "cik": "66740"},
]


@router.post("/fetch-bulk")
async def fetch_bulk_filings(
    form_types: list[str] | None = None,
    limit_per_company: int = 1,
    start_date: str | None = None,
    end_date: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    """Fetch SEC filings for top 50 companies and ingest into Pinecone.

    Defaults to 10-K filings from the last year.
    Processes companies sequentially to respect SEC rate limits.
    """
    from datetime import date, timedelta

    from app.config import settings
    from app.services.source_runner import run_source_fetch

    if not settings.gemini_api_key:
        raise HTTPException(400, "GEMINI_API_KEY not configured")
    if not settings.pinecone_api_key:
        raise HTTPException(400, "PINECONE_API_KEY not configured")

    forms = form_types or ["10-K"]
    today = date.today()
    start = start_date or (today - timedelta(days=365)).isoformat()
    end = end_date or today.isoformat()
    results = []

    for company in TOP_COMPANIES:
        fetch_params = {
            "query": company["query"],
            "form_types": forms,
            "limit": limit_per_company,
            "start_date": start,
            "end_date": end,
        }
        job = IngestionJob(
            source_type=SourceType.SEC_EDGAR,
            status=JobStatus.RUNNING,
            trigger="bulk",
            params=fetch_params,
        )
        db.add(job)
        await db.commit()
        await db.refresh(job)

        try:
            result = await run_source_fetch(
                SourceType.SEC_EDGAR,
                fetch_params,
                db,
            )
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

        results.append({
            "company": company["query"],
            "job_id": str(job.id),
            "status": job.status.value,
            "items_fetched": job.items_fetched,
            "items_ingested": job.items_ingested,
            "items_skipped": job.items_skipped,
            "error": job.error_message,
        })

    total_ingested = sum(r["items_ingested"] or 0 for r in results)
    return {
        "total_companies": len(results),
        "total_ingested": total_ingested,
        "results": results,
    }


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
