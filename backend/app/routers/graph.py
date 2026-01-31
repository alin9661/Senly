import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.graph import GraphData

router = APIRouter()


@router.get("", response_model=GraphData)
async def get_graph(
    skip: int = Query(0, ge=0),
    limit: int = Query(200, ge=1, le=1000),
    entity_type: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    """Get full graph data (nodes + edges) with pagination."""
    from app.services.graph_service import get_full_graph

    return await get_full_graph(db, skip=skip, limit=limit, entity_type=entity_type)


@router.get("/neighborhood/{entity_id}", response_model=GraphData)
async def get_neighborhood(
    entity_id: uuid.UUID,
    hops: int = Query(1, ge=1, le=3),
    db: AsyncSession = Depends(get_db),
):
    """Get N-hop neighborhood around an entity."""
    from app.services.graph_service import get_neighborhood

    return await get_neighborhood(db, entity_id=entity_id, hops=hops)


@router.get("/path/{source_id}/{target_id}", response_model=GraphData)
async def get_shortest_path(
    source_id: uuid.UUID,
    target_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Find shortest path between two entities."""
    from app.services.graph_service import get_shortest_path

    return await get_shortest_path(db, source_id=source_id, target_id=target_id)
