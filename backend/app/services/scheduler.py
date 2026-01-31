import logging
import uuid
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import select

from app.config import settings
from app.database import async_session
from app.models.data_source import DataSourceConfig, IngestionJob, JobStatus

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def start_scheduler():
    """Load enabled configs from DB and start the scheduler."""
    if not settings.scheduler_enabled:
        logger.info("Scheduler disabled via SCHEDULER_ENABLED=false")
        return

    async with async_session() as db:
        result = await db.execute(
            select(DataSourceConfig).where(DataSourceConfig.enabled.is_(True))
        )
        for config in result.scalars().all():
            if config.schedule_cron:
                register_job(config)

    scheduler.start()
    logger.info("Scheduler started")


async def shutdown_scheduler():
    """Gracefully shut down the scheduler."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler shut down")


def register_job(config: DataSourceConfig):
    """Register or update a scheduled job for a data source config."""
    try:
        trigger = CronTrigger.from_crontab(config.schedule_cron)
    except ValueError:
        logger.error(f"Invalid cron expression for config {config.id}: {config.schedule_cron}")
        return

    scheduler.add_job(
        _run_scheduled_source,
        trigger=trigger,
        args=[config.id],
        id=str(config.id),
        replace_existing=True,
    )
    logger.info(f"Registered job for {config.name} ({config.source_type.value}): {config.schedule_cron}")


def unregister_job(config_id: uuid.UUID):
    """Remove a scheduled job."""
    job_id = str(config_id)
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)


async def _run_scheduled_source(config_id: uuid.UUID):
    """Execute a scheduled data source fetch."""
    from app.services.source_runner import run_source_fetch

    async with async_session() as db:
        config = await db.get(DataSourceConfig, config_id)
        if not config or not config.enabled:
            return

        job = IngestionJob(
            source_config_id=config.id,
            source_type=config.source_type,
            trigger="scheduled",
            status=JobStatus.RUNNING,
            params=config.config,
        )
        db.add(job)
        await db.commit()
        await db.refresh(job)

        try:
            result = await run_source_fetch(config.source_type, config.config, db)
            job.items_fetched = result["items_fetched"]
            job.items_ingested = result["items_ingested"]
            job.items_skipped = result["items_skipped"]
            job.status = JobStatus.COMPLETED
        except Exception as e:
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            logger.exception(f"Scheduled fetch failed for {config.name}: {e}")

        job.completed_at = datetime.now(timezone.utc)
        config.last_run_at = datetime.now(timezone.utc)
        await db.commit()
