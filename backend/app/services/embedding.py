from google import genai

from app.config import settings

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.gemini_api_key)
    return _client


async def generate_embedding(text: str) -> list[float] | None:
    """Generate embedding using Gemini text-embedding-004."""
    if not settings.gemini_api_key:
        return None

    try:
        client = _get_client()
        result = client.models.embed_content(
            model="text-embedding-004",
            contents=text,
        )
        return result.embeddings[0].values
    except Exception as e:
        print(f"Embedding error: {e}")
        return None
