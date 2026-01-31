import uuid

from sqlalchemy import or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.entity import Entity
from app.models.relationship import Relationship
from app.schemas.graph import GraphData, GraphEdge, GraphNode


async def get_full_graph(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 200,
    entity_type: str | None = None,
) -> GraphData:
    """Get the full graph with pagination."""
    # Get entities
    query = select(Entity)
    if entity_type:
        query = query.where(Entity.entity_type == entity_type)
    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    entities = result.scalars().all()
    entity_ids = {e.id for e in entities}

    nodes = [
        GraphNode(
            id=e.id,
            name=e.name,
            type=e.entity_type.value,
            description=e.description,
            metadata=e.metadata_,
        )
        for e in entities
    ]

    # Get relationships between these entities
    if entity_ids:
        rel_result = await db.execute(
            select(Relationship).where(
                Relationship.source_id.in_(entity_ids),
                Relationship.target_id.in_(entity_ids),
            )
        )
        relationships = rel_result.scalars().all()
    else:
        relationships = []

    edges = [
        GraphEdge(
            id=r.id,
            source=r.source_id,
            target=r.target_id,
            relation_type=r.relation_type.value,
            confidence=r.confidence,
            source_doc_id=r.source_doc_id,
        )
        for r in relationships
    ]

    return GraphData(nodes=nodes, edges=edges)


async def get_neighborhood(
    db: AsyncSession,
    entity_id: uuid.UUID,
    hops: int = 1,
) -> GraphData:
    """Get N-hop neighborhood around an entity using recursive CTE."""
    # Use recursive CTE to find all entities within N hops
    cte_query = text("""
        WITH RECURSIVE neighborhood AS (
            -- Base case: the starting entity
            SELECT :entity_id::uuid AS id, 0 AS depth
            UNION
            -- Recursive case: entities connected via relationships
            SELECT CASE
                WHEN r.source_id = n.id THEN r.target_id
                ELSE r.source_id
            END AS id,
            n.depth + 1 AS depth
            FROM neighborhood n
            JOIN relationships r ON r.source_id = n.id OR r.target_id = n.id
            WHERE n.depth < :max_hops
        )
        SELECT DISTINCT id FROM neighborhood
    """)

    result = await db.execute(cte_query, {"entity_id": str(entity_id), "max_hops": hops})
    neighbor_ids = {row[0] for row in result.all()}

    if not neighbor_ids:
        neighbor_ids = {entity_id}

    # Fetch entities
    entity_result = await db.execute(
        select(Entity).where(Entity.id.in_(neighbor_ids))
    )
    entities = entity_result.scalars().all()

    nodes = [
        GraphNode(
            id=e.id,
            name=e.name,
            type=e.entity_type.value,
            description=e.description,
            metadata=e.metadata_,
        )
        for e in entities
    ]

    # Fetch relationships between these entities
    rel_result = await db.execute(
        select(Relationship).where(
            Relationship.source_id.in_(neighbor_ids),
            Relationship.target_id.in_(neighbor_ids),
        )
    )
    relationships = rel_result.scalars().all()

    edges = [
        GraphEdge(
            id=r.id,
            source=r.source_id,
            target=r.target_id,
            relation_type=r.relation_type.value,
            confidence=r.confidence,
            source_doc_id=r.source_doc_id,
        )
        for r in relationships
    ]

    return GraphData(nodes=nodes, edges=edges)


async def get_shortest_path(
    db: AsyncSession,
    source_id: uuid.UUID,
    target_id: uuid.UUID,
) -> GraphData:
    """Find shortest path between two entities using BFS via recursive CTE."""
    cte_query = text("""
        WITH RECURSIVE path_search AS (
            SELECT
                :source_id::uuid AS current_id,
                ARRAY[:source_id::uuid] AS path,
                0 AS depth
            UNION ALL
            SELECT
                CASE
                    WHEN r.source_id = ps.current_id THEN r.target_id
                    ELSE r.source_id
                END,
                ps.path || CASE
                    WHEN r.source_id = ps.current_id THEN r.target_id
                    ELSE r.source_id
                END,
                ps.depth + 1
            FROM path_search ps
            JOIN relationships r ON r.source_id = ps.current_id OR r.target_id = ps.current_id
            WHERE NOT (CASE
                WHEN r.source_id = ps.current_id THEN r.target_id
                ELSE r.source_id
            END = ANY(ps.path))
            AND ps.depth < 5
        )
        SELECT path FROM path_search
        WHERE current_id = :target_id
        ORDER BY depth
        LIMIT 1
    """)

    result = await db.execute(
        cte_query,
        {"source_id": str(source_id), "target_id": str(target_id)},
    )
    row = result.first()

    if not row:
        return GraphData(nodes=[], edges=[])

    path_ids = row[0]

    # Fetch entities on path
    entity_result = await db.execute(
        select(Entity).where(Entity.id.in_(path_ids))
    )
    entities = entity_result.scalars().all()

    nodes = [
        GraphNode(
            id=e.id,
            name=e.name,
            type=e.entity_type.value,
            description=e.description,
            metadata=e.metadata_,
        )
        for e in entities
    ]

    # Fetch relationships between consecutive path nodes
    path_id_set = set(path_ids)
    rel_result = await db.execute(
        select(Relationship).where(
            Relationship.source_id.in_(path_id_set),
            Relationship.target_id.in_(path_id_set),
        )
    )
    relationships = rel_result.scalars().all()

    edges = [
        GraphEdge(
            id=r.id,
            source=r.source_id,
            target=r.target_id,
            relation_type=r.relation_type.value,
            confidence=r.confidence,
            source_doc_id=r.source_doc_id,
        )
        for r in relationships
    ]

    return GraphData(nodes=nodes, edges=edges)
