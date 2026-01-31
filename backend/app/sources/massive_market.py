import logging

from app.sources.base import DataSource, FetchedItem
from app.sources.massive_client import get_massive_client, run_sync

logger = logging.getLogger(__name__)


class MassiveMarketSource(DataSource):
    """Fetch market data, fundamentals, and related companies via Massive SDK.

    This source produces structured entity/relationship data rather than documents.
    It uses ingest_structured_entities() instead of ingest_from_source().
    """

    source_type = "massive_market"

    async def fetch(self, **params) -> list[FetchedItem]:
        """Not used for document ingestion. Use fetch_structured() instead."""
        return []

    async def fetch_by_entity(self, entity_name: str, **params) -> list[FetchedItem]:
        """Not used for document ingestion. Use fetch_structured() instead."""
        return []

    async def fetch_structured(self, ticker: str) -> dict:
        """Fetch structured market data for a ticker.

        Returns dict with 'entities' and 'relationships' lists
        suitable for ingest_structured_entities().
        """
        client = get_massive_client()
        entities = []
        relationships = []

        # Fetch related companies -> COMPETES_WITH
        try:
            related = await run_sync(lambda: client.get_related_companies(ticker))
            if related:
                # Ensure the main company entity exists
                entities.append({
                    "name": ticker,
                    "type": "company",
                    "metadata": {"ticker": ticker},
                })
                for item in related:
                    related_ticker = getattr(item, "ticker", str(item))
                    entities.append({
                        "name": related_ticker,
                        "type": "company",
                        "metadata": {"ticker": related_ticker},
                    })
                    relationships.append({
                        "source": ticker,
                        "target": related_ticker,
                        "type": "competes_with",
                        "confidence": 0.7,
                    })
        except Exception as e:
            logger.warning(f"Failed to fetch related companies for {ticker}: {e}")

        # Fetch financials -> enrich company metadata
        try:
            financials = await run_sync(
                lambda: list(_iter_financials(client, ticker, limit=1))
            )
            if financials:
                f = financials[0]
                fin_meta = {}
                income = getattr(getattr(f, "financials", None), "income_statement", None)
                if income:
                    revenues = getattr(income, "revenues", None)
                    if revenues:
                        fin_meta["revenues"] = getattr(revenues, "value", None)
                    eps = getattr(income, "diluted_earnings_per_share", None)
                    if eps:
                        fin_meta["diluted_eps"] = getattr(eps, "value", None)

                balance = getattr(getattr(f, "financials", None), "balance_sheet", None)
                if balance:
                    total_assets = getattr(balance, "assets", None)
                    if total_assets:
                        fin_meta["total_assets"] = getattr(total_assets, "value", None)

                if fin_meta:
                    # Update the main company entity metadata
                    for ent in entities:
                        if ent["name"] == ticker:
                            ent["metadata"]["financials"] = fin_meta
                            break
                    else:
                        entities.append({
                            "name": ticker,
                            "type": "company",
                            "metadata": {"ticker": ticker, "financials": fin_meta},
                        })
        except Exception as e:
            logger.warning(f"Failed to fetch financials for {ticker}: {e}")

        # Fetch last quote -> enrich company metadata
        try:
            quote = await run_sync(lambda: client.get_last_quote(ticker=ticker))
            if quote:
                quote_meta = {
                    "last_bid": getattr(quote, "bid_price", None) or getattr(quote, "p", None),
                    "last_ask": getattr(quote, "ask_price", None) or getattr(quote, "P", None),
                }
                for ent in entities:
                    if ent["name"] == ticker:
                        ent["metadata"]["quote"] = quote_meta
                        break
                else:
                    entities.append({
                        "name": ticker,
                        "type": "company",
                        "metadata": {"ticker": ticker, "quote": quote_meta},
                    })
        except Exception as e:
            logger.warning(f"Failed to fetch quote for {ticker}: {e}")

        return {"entities": entities, "relationships": relationships}


def _iter_financials(client, ticker: str, limit: int = 1):
    """Iterate over financials from the sync client."""
    count = 0
    for f in client.vx.list_stock_financials(ticker):
        yield f
        count += 1
        if count >= limit:
            break
