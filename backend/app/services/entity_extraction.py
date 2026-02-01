import json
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


async def extract_entities_and_relationships(text: str) -> dict:
    """Extract entities and relationships from text using Gemini."""
    if not settings.gemini_api_key:
        return {"entities": [], "relationships": []}

    try:
        client = _get_client()

        # Truncate if too long (Gemini context limit)
        max_chars = 30000
        truncated = text[:max_chars] if len(text) > max_chars else text

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=EXTRACTION_PROMPT + truncated,
            config={
                "response_mime_type": "application/json",
            },
        )

        result = json.loads(response.text)
        return result

    except Exception as e:
        logger.error(f"Entity extraction error: {e}")
        return {"entities": [], "relationships": []}
