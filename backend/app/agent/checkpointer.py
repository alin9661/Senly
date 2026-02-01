import logging

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from app.config import settings

logger = logging.getLogger(__name__)

_checkpointer: AsyncPostgresSaver | None = None


async def setup_checkpointer() -> None:
    global _checkpointer
    if not settings.checkpoint_db_url:
        logger.warning("No checkpoint_db_url configured, agent memory disabled")
        return
    _checkpointer = AsyncPostgresSaver.from_conn_string(settings.checkpoint_db_url)
    await _checkpointer.setup()
    logger.info("LangGraph checkpointer initialized")


async def cleanup_checkpointer() -> None:
    global _checkpointer
    _checkpointer = None
    logger.info("LangGraph checkpointer cleaned up")


def get_checkpointer() -> AsyncPostgresSaver | None:
    return _checkpointer
