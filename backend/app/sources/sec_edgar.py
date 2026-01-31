import asyncio
import logging
from datetime import datetime

import httpx

from app.config import settings
from app.sources.base import DataSource, FetchedItem

logger = logging.getLogger(__name__)

# SEC EDGAR rate limit: 10 requests/second
_semaphore = asyncio.Semaphore(10)


class SECEdgarSource(DataSource):
    """SEC EDGAR full-text search and filing download."""

    source_type = "sec_edgar"

    SEARCH_URL = "https://efts.sec.gov/LATEST/search-index"
    SUBMISSIONS_URL = "https://data.sec.gov/submissions"
    ARCHIVES_URL = "https://www.sec.gov/Archives/edgar/data"

    def _headers(self) -> dict:
        return {"User-Agent": settings.sec_edgar_user_agent}

    async def fetch(self, **params) -> list[FetchedItem]:
        """Fetch SEC filings matching search criteria.

        Params:
            query: str - search query (company name, topic, etc.)
            form_types: list[str] - e.g. ["10-K", "10-Q", "8-K"]
            start_date: str - YYYY-MM-DD
            end_date: str - YYYY-MM-DD
            limit: int - max results (default 10)
        """
        query = params.get("query", "")
        form_types = params.get("form_types", ["10-K", "10-Q", "8-K"])
        start_date = params.get("start_date")
        end_date = params.get("end_date")
        limit = params.get("limit", 10)

        search_params = {
            "q": query,
            "forms": ",".join(form_types),
        }
        if start_date and end_date:
            search_params["dateRange"] = "custom"
            search_params["startdt"] = start_date
            search_params["enddt"] = end_date

        async with httpx.AsyncClient(headers=self._headers(), timeout=30) as client:
            async with _semaphore:
                resp = await client.get(self.SEARCH_URL, params=search_params)
                resp.raise_for_status()

            data = resp.json()
            hits = data.get("hits", {}).get("hits", [])

            items = []
            for hit in hits[:limit]:
                source = hit.get("_source", {})
                accession = source.get("file_num", hit.get("_id", ""))
                filing_url = source.get("file_url", "")

                # Download the filing text
                text = await self._download_filing(client, filing_url)
                if not text:
                    continue

                display_names = source.get("display_names", ["Unknown"])
                form_type = source.get("form_type", "")
                title = f"{display_names[0]} - {form_type}" if display_names else form_type

                items.append(FetchedItem(
                    external_id=f"sec:{accession}",
                    title=title,
                    raw_text=text,
                    source_url=filing_url,
                    source_type=self.source_type,
                    published_at=_parse_date(source.get("period_of_report")),
                    metadata={
                        "form_type": form_type,
                        "cik": source.get("cik"),
                        "company_name": display_names[0] if display_names else None,
                        "filing_date": source.get("file_date"),
                    },
                ))

            return items

    async def fetch_by_entity(self, entity_name: str, **params) -> list[FetchedItem]:
        """Fetch filings related to a specific company."""
        return await self.fetch(query=entity_name, **params)

    async def _download_filing(self, client: httpx.AsyncClient, url: str) -> str | None:
        """Download the text content of a filing."""
        if not url:
            return None
        try:
            async with _semaphore:
                resp = await client.get(url)
                resp.raise_for_status()
            # SEC filings can be HTML — take the raw text
            return resp.text[:100_000]  # Cap at 100k chars to avoid huge filings
        except Exception as e:
            logger.warning(f"Failed to download filing {url}: {e}")
            return None

    async def fetch_company_info(self, cik: str) -> dict | None:
        """Fetch company submission data from EDGAR (officers, SIC, etc.)."""
        padded_cik = cik.zfill(10)
        url = f"{self.SUBMISSIONS_URL}/CIK{padded_cik}.json"

        async with httpx.AsyncClient(headers=self._headers(), timeout=30) as client:
            async with _semaphore:
                resp = await client.get(url)
            if resp.status_code != 200:
                return None
            return resp.json()


def _parse_date(date_str: str | None) -> datetime | None:
    if not date_str:
        return None
    try:
        return datetime.fromisoformat(date_str)
    except (ValueError, TypeError):
        return None
