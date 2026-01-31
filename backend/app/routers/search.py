import time

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.search import SearchRequest, SearchResponse

router = APIRouter()


@router.post("", response_model=SearchResponse)
async def hybrid_search(
    request: SearchRequest,
    db: AsyncSession = Depends(get_db),
):
    """Hybrid search: semantic + structured + AI synthesis."""
    from app.services.search_service import execute_search

    start = time.perf_counter()
    response = await execute_search(request, db)
    response.latency_ms = int((time.perf_counter() - start) * 1000)
    return response
