import asyncio
import logging
import re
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
                hit_id = hit.get("_id", "")

                # Extract accession number and CIK from EFTS response
                accession = source.get("adsh", "")
                ciks = source.get("ciks", [])
                cik = ciks[0] if ciks else ""

                if not accession or not cik:
                    logger.warning(f"Missing accession or CIK in EFTS hit: {hit_id}")
                    continue

                # Extract filename from _id (format: "accession:filename")
                filename = ""
                if ":" in hit_id:
                    filename = hit_id.split(":", 1)[1]

                # Build the filing document URL
                accession_no_dashes = accession.replace("-", "")
                if filename:
                    filing_url = f"{self.ARCHIVES_URL}/{cik}/{accession_no_dashes}/{filename}"
                else:
                    # Fallback: fetch the filing index to find the primary document
                    filing_url = await self._resolve_primary_doc_url(
                        client, cik, accession, accession_no_dashes
                    )

                if not filing_url:
                    logger.warning(f"Could not resolve filing URL for {accession}")
                    continue

                # Download the filing text
                text = await self._download_filing(client, filing_url)
                if not text:
                    continue

                display_names = source.get("display_names", ["Unknown"])
                form_type = source.get("root_form", source.get("file_type", ""))
                company_name = display_names[0] if display_names else "Unknown"
                # Strip CIK suffix from display name (e.g. "Apple Inc (CIK 0000320193)")
                company_name = re.sub(r"\s*\(CIK\s+\d+\)", "", company_name).strip()
                title = f"{company_name} - {form_type}" if company_name else form_type

                items.append(FetchedItem(
                    external_id=f"sec:{accession}",
                    title=title,
                    raw_text=text,
                    source_url=filing_url,
                    source_type=self.source_type,
                    published_at=_parse_date(source.get("file_date")),
                    metadata={
                        "form_type": form_type,
                        "cik": cik,
                        "company_name": company_name,
                        "filing_date": source.get("file_date"),
                        "accession": accession,
                    },
                ))

            return items

    async def fetch_by_entity(self, entity_name: str, **params) -> list[FetchedItem]:
        """Fetch filings related to a specific company."""
        return await self.fetch(query=entity_name, **params)

    async def _resolve_primary_doc_url(
        self, client: httpx.AsyncClient, cik: str, accession: str, accession_no_dashes: str
    ) -> str | None:
        """Fetch the filing index and find the primary document URL."""
        index_url = f"{self.ARCHIVES_URL}/{cik}/{accession_no_dashes}/{accession}-index.json"
        try:
            async with _semaphore:
                resp = await client.get(index_url)
            if resp.status_code != 200:
                return None
            index_data = resp.json()
            directory = index_data.get("directory", {})
            items = directory.get("item", [])

            # Find the primary document (largest .htm file, or first .htm)
            htm_items = [
                i for i in items
                if i.get("name", "").lower().endswith((".htm", ".html"))
                and "index" not in i.get("name", "").lower()
            ]
            if not htm_items:
                return None

            # Sort by size descending, pick largest
            htm_items.sort(key=lambda x: int(x.get("size", 0)), reverse=True)
            primary_name = htm_items[0]["name"]
            return f"{self.ARCHIVES_URL}/{cik}/{accession_no_dashes}/{primary_name}"
        except Exception as e:
            logger.warning(f"Failed to resolve primary doc for {accession}: {e}")
            return None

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
