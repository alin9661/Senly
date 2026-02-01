import logging

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import settings

logger = logging.getLogger(__name__)


def _get_model() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=settings.gemini_api_key,
    )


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
        model = _get_model()

        sources_text = ""
        for i, source in enumerate(sources, 1):
            sources_text += f"\n[{i}] {source.get('title', 'Unknown')}\n{source.get('content', '')}\n"

        prompt = SYNTHESIS_PROMPT.format(sources=sources_text, query=query)

        response = await model.ainvoke([
            SystemMessage(content="You are a research intelligence assistant for a hedge fund."),
            HumanMessage(content=prompt),
        ])

        return response.content

    except Exception as e:
        logger.error(f"Synthesis error: {e}")
        return f"Synthesis error: {e}"


async def generate_summary(text: str) -> str | None:
    """Generate a document summary using Gemini."""
    if not settings.gemini_api_key:
        return None

    try:
        model = _get_model()

        max_chars = 20000
        truncated = text[:max_chars] if len(text) > max_chars else text

        response = await model.ainvoke([
            HumanMessage(
                content=f"Summarize the following document in 2-3 concise paragraphs, "
                f"focusing on key entities, relationships, and findings:\n\n{truncated}"
            ),
        ])

        return response.content

    except Exception as e:
        logger.error(f"Summary generation error: {e}")
        return f"Summary generation error: {e}"
