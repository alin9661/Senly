import asyncio
from functools import partial

from massive import RESTClient

from app.config import settings
from app.sources.rate_limiter import AsyncRateLimiter

_client: RESTClient | None = None

# Massive free tier: 5 calls/min. Adjust if on a paid tier.
rate_limiter = AsyncRateLimiter(calls_per_minute=5)


def get_massive_client() -> RESTClient:
    """Get or create the singleton Massive RESTClient."""
    global _client
    if _client is None:
        _client = RESTClient(api_key=settings.massive_api_key)
    return _client


async def run_sync(func, *args, **kwargs):
    """Run a synchronous Massive client call in a thread, respecting rate limits."""
    await rate_limiter.acquire()
    return await asyncio.to_thread(partial(func, *args, **kwargs))
