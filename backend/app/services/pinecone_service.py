import logging

from pinecone import Pinecone

from app.config import settings

logger = logging.getLogger(__name__)

_index = None


def _get_index():
    global _index
    if _index is None and settings.pinecone_api_key:
        pc = Pinecone(api_key=settings.pinecone_api_key)
        if settings.pinecone_host:
            _index = pc.Index(host=settings.pinecone_host)
        else:
            _index = pc.Index(settings.pinecone_index)
    return _index


async def upsert_records(records: list[dict], namespace: str = "") -> None:
    """Upsert text records to Pinecone (integrated embeddings).

    Each record should have:
        _id: str - unique identifier
        chunk_text: str - text content (auto-embedded by Pinecone)
        + any additional metadata fields
    """
    index = _get_index()
    if not index:
        return

    batch_size = 100
    for i in range(0, len(records), batch_size):
        batch = records[i : i + batch_size]
        index.upsert_records(namespace, batch)


async def search_text(
    query: str,
    top_k: int = 10,
    namespace: str = "",
    fields: list[str] | None = None,
) -> list[dict]:
    """Search Pinecone with text query (integrated embeddings).

    Pinecone auto-embeds the query with input_type=query.
    Returns list of dicts with: id, score, fields.
    """
    index = _get_index()
    if not index:
        return []

    results = index.search(
        namespace=namespace,
        query={"inputs": {"text": query}, "top_k": top_k},
        fields=fields or ["chunk_text", "document_id", "document_title", "chunk_index", "file_type", "word_count"],
    )

    hits = results.get("result", {}).get("hits", [])
    return [
        {
            "id": hit["_id"],
            "score": hit["_score"],
            "fields": hit.get("fields", {}),
        }
        for hit in hits
    ]


async def delete_vectors(ids: list[str], namespace: str = "") -> None:
    """Delete vectors from Pinecone by ID."""
    index = _get_index()
    if not index:
        return
    index.delete(ids=ids, namespace=namespace)
