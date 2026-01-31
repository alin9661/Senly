import logging

import httpx

from app.config import settings
from app.sources.base import DataSource, FetchedItem

logger = logging.getLogger(__name__)


class CompanyDataSource(DataSource):
    """Fetch corporate structure data from SEC EDGAR submissions + Wikidata.

    This source produces structured entities/relationships (officers, subsidiaries,
    SIC codes) rather than documents. Use with ingest_structured_entities().
    """

    source_type = "company_data"

    SUBMISSIONS_URL = "https://data.sec.gov/submissions"
    WIKIDATA_URL = "https://query.wikidata.org/sparql"

    async def fetch(self, **params) -> list[FetchedItem]:
        """Not used for document ingestion. Use fetch_structured() instead."""
        return []

    async def fetch_by_entity(self, entity_name: str, **params) -> list[FetchedItem]:
        """Not used for document ingestion. Use fetch_structured() instead."""
        return []

    async def fetch_structured(self, cik: str, company_name: str | None = None) -> dict:
        """Fetch structured company data.

        Params:
            cik: str - SEC CIK number
            company_name: str - company name (used for Wikidata queries)

        Returns dict with 'entities' and 'relationships' lists.
        """
        entities = []
        relationships = []

        # 1. SEC EDGAR company submissions
        edgar_data = await self._fetch_edgar_company(cik)
        if edgar_data:
            name = edgar_data.get("name", company_name or cik)
            sic = edgar_data.get("sic", "")
            sic_desc = edgar_data.get("sicDescription", "")
            state = edgar_data.get("stateOfIncorporation", "")

            entities.append({
                "name": name,
                "type": "company",
                "metadata": {
                    "cik": cik,
                    "sic": sic,
                    "sic_description": sic_desc,
                    "state_of_incorporation": state,
                    "fiscal_year_end": edgar_data.get("fiscalYearEnd"),
                    "ein": edgar_data.get("ein"),
                },
            })

            # SIC sector
            if sic_desc:
                entities.append({
                    "name": sic_desc,
                    "type": "sector",
                    "metadata": {"sic_code": sic},
                })
                relationships.append({
                    "source": name,
                    "target": sic_desc,
                    "type": "operates_in",
                    "confidence": 1.0,
                })

            # State of incorporation as location
            if state:
                entities.append({
                    "name": state,
                    "type": "location",
                })
                relationships.append({
                    "source": name,
                    "target": state,
                    "type": "operates_in",
                    "confidence": 0.9,
                })

        # 2. Wikidata subsidiaries
        if company_name:
            subs = await self._fetch_wikidata_subsidiaries(company_name)
            parent_name = edgar_data.get("name", company_name) if edgar_data else company_name
            for sub_name in subs:
                entities.append({
                    "name": sub_name,
                    "type": "company",
                })
                relationships.append({
                    "source": sub_name,
                    "target": parent_name,
                    "type": "subsidiary_of",
                    "confidence": 0.8,
                })

        return {"entities": entities, "relationships": relationships}

    async def _fetch_edgar_company(self, cik: str) -> dict | None:
        """Fetch company info from SEC EDGAR submissions endpoint."""
        padded_cik = cik.zfill(10)
        url = f"{self.SUBMISSIONS_URL}/CIK{padded_cik}.json"
        headers = {"User-Agent": settings.sec_edgar_user_agent}

        try:
            async with httpx.AsyncClient(headers=headers, timeout=30) as client:
                resp = await client.get(url)
                if resp.status_code != 200:
                    logger.warning(f"EDGAR company fetch failed for CIK {cik}: {resp.status_code}")
                    return None
                return resp.json()
        except Exception as e:
            logger.warning(f"EDGAR company fetch error for CIK {cik}: {e}")
            return None

    async def _fetch_wikidata_subsidiaries(self, company_name: str) -> list[str]:
        """Query Wikidata for subsidiaries of a company."""
        query = f"""
        SELECT ?subsidiaryLabel WHERE {{
          ?company rdfs:label "{company_name}"@en .
          ?subsidiary wdt:P749 ?company .
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en" . }}
        }}
        LIMIT 50
        """
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.get(
                    self.WIKIDATA_URL,
                    params={"query": query, "format": "json"},
                    headers={"Accept": "application/json"},
                )
                if resp.status_code != 200:
                    return []
                data = resp.json()
                results = data.get("results", {}).get("bindings", [])
                return [r["subsidiaryLabel"]["value"] for r in results if "subsidiaryLabel" in r]
        except Exception as e:
            logger.warning(f"Wikidata subsidiary query failed for {company_name}: {e}")
            return []
