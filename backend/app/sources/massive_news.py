import logging
from datetime import datetime

from app.sources.base import DataSource, FetchedItem
from app.sources.massive_client import get_massive_client, run_sync

logger = logging.getLogger(__name__)


class MassiveNewsSource(DataSource):
    """Fetch financial news via the Massive Python SDK."""

    source_type = "massive_news"

    async def fetch(self, **params) -> list[FetchedItem]:
        """Fetch news articles.

        Params:
            ticker: str - stock ticker (e.g. "AAPL")
            limit: int - max articles (default 20)
        """
        ticker = params.get("ticker")
        limit = params.get("limit", 20)

        if not ticker:
            raise ValueError("ticker is required for massive_news source")

        client = get_massive_client()

        # list_ticker_news returns a paginated iterator
        articles_raw = await run_sync(
            lambda: list(_iter_news(client, ticker, limit))
        )

        items = []
        for article in articles_raw:
            article_id = getattr(article, "id", None) or getattr(article, "article_url", str(hash(article)))
            title = getattr(article, "title", "Untitled")
            description = getattr(article, "description", "") or ""
            article_url = getattr(article, "article_url", "")
            published = getattr(article, "published_utc", None)

            # Use description as raw_text (Massive provides summary, not full articles)
            raw_text = f"{title}\n\n{description}" if description else title

            items.append(FetchedItem(
                external_id=f"massive_news:{article_id}",
                title=title,
                raw_text=raw_text,
                source_url=article_url,
                source_type=self.source_type,
                published_at=_parse_published(published),
                metadata={
                    "ticker": ticker,
                    "publisher": getattr(article, "publisher", {}).get("name", "")
                    if isinstance(getattr(article, "publisher", None), dict)
                    else "",
                },
            ))

        return items

    async def fetch_by_entity(self, entity_name: str, **params) -> list[FetchedItem]:
        """Fetch news by ticker symbol."""
        return await self.fetch(ticker=entity_name, **params)


def _iter_news(client, ticker: str, limit: int):
    """Iterate over news from the sync client, capped at limit."""
    count = 0
    for article in client.list_ticker_news(ticker, order="desc", limit=limit):
        yield article
        count += 1
        if count >= limit:
            break


def _parse_published(value) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(str(value))
    except (ValueError, TypeError):
        return None
