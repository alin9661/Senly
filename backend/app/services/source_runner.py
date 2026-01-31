from sqlalchemy.ext.asyncio import AsyncSession

from app.models.data_source import SourceType
from app.services.ingestion import ingest_from_source, ingest_structured_entities
from app.sources.base import DataSource


def get_source(source_type: SourceType) -> DataSource:
    """Factory to get the appropriate DataSource implementation."""
    if source_type == SourceType.SEC_EDGAR:
        from app.sources.sec_edgar import SECEdgarSource
        return SECEdgarSource()
    elif source_type == SourceType.MASSIVE_NEWS:
        from app.sources.massive_news import MassiveNewsSource
        return MassiveNewsSource()
    elif source_type == SourceType.MASSIVE_MARKET:
        from app.sources.massive_market import MassiveMarketSource
        return MassiveMarketSource()
    elif source_type == SourceType.COMPANY_DATA:
        from app.sources.company_data import CompanyDataSource
        return CompanyDataSource()
    else:
        raise ValueError(f"Unknown source type: {source_type}")


async def run_source_fetch(
    source_type: SourceType, params: dict, db: AsyncSession
) -> dict:
    """Run a fetch for a given source type and ingest the results."""
    source = get_source(source_type)

    # Structured entity sources (no document pipeline)
    if source_type == SourceType.MASSIVE_MARKET:
        from app.sources.massive_market import MassiveMarketSource
        assert isinstance(source, MassiveMarketSource)
        ticker = params.get("ticker", "")
        if not ticker:
            raise ValueError("ticker is required for massive_market source")
        data = await source.fetch_structured(ticker)
        result = await ingest_structured_entities(
            data["entities"], data["relationships"], source.source_type, db
        )
        return {
            "items_fetched": len(data["entities"]) + len(data["relationships"]),
            "items_ingested": result["entities_created"] + result["relationships_created"],
            "items_skipped": 0,
        }

    if source_type == SourceType.COMPANY_DATA:
        from app.sources.company_data import CompanyDataSource
        assert isinstance(source, CompanyDataSource)
        cik = params.get("cik", "")
        if not cik:
            raise ValueError("cik is required for company_data source")
        data = await source.fetch_structured(cik, company_name=params.get("company_name"))
        result = await ingest_structured_entities(
            data["entities"], data["relationships"], source.source_type, db
        )
        return {
            "items_fetched": len(data["entities"]) + len(data["relationships"]),
            "items_ingested": result["entities_created"] + result["relationships_created"],
            "items_skipped": 0,
        }

    # Standard document-based sources
    items = await source.fetch(**params)

    fetched = len(items)
    ingested = 0
    skipped = 0

    for item in items:
        result = await ingest_from_source(item, db)
        if result is None:
            skipped += 1
        else:
            ingested += 1

    return {
        "items_fetched": fetched,
        "items_ingested": ingested,
        "items_skipped": skipped,
    }
