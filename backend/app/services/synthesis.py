import logging

from google import genai

from app.config import settings

logger = logging.getLogger(__name__)

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.gemini_api_key)
    return _client


SYNTHESIS_PROMPT = """You are a research intelligence assistant for a hedge fund. Based on the provided context, answer the user's question with precision and clarity.

Rules:
- Cite sources using [1], [2], etc. matching the source numbers provided
- Be specific and quantitative where possible
- Flag any conflicting information between sources
- Indicate your confidence level
- If the context doesn't contain enough information, say so explicitly

Context sources:
{sources}

User question: {query}

Provide a clear, well-structured answer with source citations."""


async def synthesize_answer(query: str, sources: list[dict]) -> str:
    """Synthesize an answer from retrieved sources using Gemini."""
    if not settings.gemini_api_key:
        return "AI synthesis unavailable — no Gemini API key configured."

    try:
        client = _get_client()

        sources_text = ""
        for i, source in enumerate(sources, 1):
            sources_text += f"\n[{i}] {source.get('title', 'Unknown')}\n{source.get('content', '')}\n"

        prompt = SYNTHESIS_PROMPT.format(sources=sources_text, query=query)

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
        )

        return response.text

    except Exception as e:
        logger.error(f"Synthesis error: {e}")
        return f"Synthesis error: {e}"


async def generate_summary(text: str) -> str | None:
    """Generate a document summary using Gemini."""
    if not settings.gemini_api_key:
        return None

    try:
        client = _get_client()

        max_chars = 20000
        truncated = text[:max_chars] if len(text) > max_chars else text

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=f"Summarize the following document in 2-3 concise paragraphs, focusing on key entities, relationships, and findings:\n\n{truncated}",
        )

        return response.text

    except Exception as e:
        logger.error(f"Summary generation error: {e}")
        return f"Summary generation error: {e}"
