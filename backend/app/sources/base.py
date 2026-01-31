import abc
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class FetchedItem:
    """Standard output from any data source fetch."""

    external_id: str  # Unique ID from source (e.g. "sec:0000320193-25-000003")
    title: str
    raw_text: str
    source_url: str
    source_type: str  # "sec_edgar", "massive_news", "massive_market", "company_data"
    published_at: datetime | None = None
    metadata: dict = field(default_factory=dict)


class DataSource(abc.ABC):
    """Base interface for all external data sources."""

    source_type: str

    @abc.abstractmethod
    async def fetch(self, **params) -> list[FetchedItem]:
        """Fetch items from the external source. Params vary by source type."""
        ...

    @abc.abstractmethod
    async def fetch_by_entity(self, entity_name: str, **params) -> list[FetchedItem]:
        """Fetch items related to a specific entity (company name, ticker, etc.)."""
        ...
