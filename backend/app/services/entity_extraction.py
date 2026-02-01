import json
import logging

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config import settings

logger = logging.getLogger(__name__)


EXTRACTION_PROMPT = """Analyze the following document and extract all entities and relationships.

Return a JSON object with this exact structure:
{
  "entities": [
    {
      "name": "Entity Name",
      "type": "company|person|sector|event|location|product",
      "description": "Brief description of the entity"
    }
  ],
  "relationships": [
    {
      "source": "Source Entity Name",
      "target": "Target Entity Name",
      "type": "employs|invested_in|acquired|partners_with|competes_with|operates_in|subsidiary_of|board_member|mentioned_with|supplies_to",
      "confidence": 0.9
    }
  ]
}

Rules:
- Extract all companies, people, sectors, events, locations, and products mentioned
- Only create relationships where there is clear evidence in the text
- Confidence should reflect how explicitly the relationship is stated (1.0 = directly stated, 0.5 = implied)
- Use the exact relationship types listed above
- Entity names should be normalized (full company names, not abbreviations)

Document text:
"""


def _get_model() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=settings.gemini_api_key,
    )


async def extract_entities_and_relationships(text: str) -> dict:
    """Extract entities and relationships from text using Gemini."""
    if not settings.gemini_api_key:
        return {"entities": [], "relationships": []}

    try:
        model = _get_model()

        # Truncate if too long (Gemini context limit)
        max_chars = 30000
        truncated = text[:max_chars] if len(text) > max_chars else text

        response = await model.ainvoke(
            [
                SystemMessage(content="You are an entity and relationship extraction system. Always respond with valid JSON."),
                HumanMessage(content=EXTRACTION_PROMPT + truncated),
            ],
            generation_config={"response_mime_type": "application/json"},
        )

        result = json.loads(response.content)
        return result

    except Exception as e:
        logger.error(f"Entity extraction error: {e}")
        return {"entities": [], "relationships": []}
