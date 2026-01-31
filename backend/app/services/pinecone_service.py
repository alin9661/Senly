from pinecone import Pinecone

from app.config import settings

_index = None


def _get_index():
    global _index
    if _index is None and settings.pinecone_api_key:
        pc = Pinecone(api_key=settings.pinecone_api_key)
        _index = pc.Index(settings.pinecone_index)
    return _index


async def upsert_vectors(vectors: list[dict]) -> None:
    """Upsert vectors to Pinecone index."""
    index = _get_index()
    if not index:
        return

    # Pinecone accepts batches of up to 100
    batch_size = 100
    for i in range(0, len(vectors), batch_size):
        batch = vectors[i : i + batch_size]
        index.upsert(vectors=batch)


async def query_vectors(
    embedding: list[float],
    top_k: int = 10,
    filter: dict | None = None,
) -> list[dict]:
    """Query Pinecone for similar vectors."""
    index = _get_index()
    if not index:
        return []

    results = index.query(
        vector=embedding,
        top_k=top_k,
        include_metadata=True,
        filter=filter,
    )

    return [
        {
            "id": match.id,
            "score": match.score,
            "metadata": match.metadata,
        }
        for match in results.matches
    ]


async def delete_vectors(ids: list[str]) -> None:
    """Delete vectors from Pinecone by ID."""
    index = _get_index()
    if not index:
        return
    index.delete(ids=ids)
