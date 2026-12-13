"""
Shared utilities used by every platform scraper: a configured httpx client,
a Playwright browser/page factory for JS-rendered sites, a retry decorator
with exponential backoff, and a thin caching wrapper so repeated identical
searches within a short window don't re-hit the target site.
"""

from contextlib import asynccontextmanager
from typing import AsyncIterator, Optional

import httpx
from fake_useragent import UserAgent
from playwright.async_api import Browser, BrowserContext, Page, async_playwright
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.core.redis_client import build_cache_key, cache_get, cache_set

_ua = UserAgent()


def random_headers() -> dict:
    return {
        "User-Agent": _ua.random,
        "Accept-Language": "en-IN,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Connection": "keep-alive",
    }


def get_http_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        headers=random_headers(),
        timeout=settings.SCRAPER_REQUEST_TIMEOUT,
        follow_redirects=True,
    )


retryable_http = retry(
    stop=stop_after_attempt(settings.SCRAPER_MAX_RETRIES),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    retry=retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError, httpx.ReadError)),
    reraise=True,
)


@asynccontextmanager
async def get_browser_page(headless: Optional[bool] = None) -> AsyncIterator[Page]:
    """
    Launches a Playwright Chromium page for scraping JS-heavy sites
    (e.g. sites that render product grids client-side). Always used as an
    async context manager so the browser is guaranteed to close.
    """
    async with async_playwright() as pw:
        browser: Browser = await pw.chromium.launch(
            headless=headless if headless is not None else settings.PLAYWRIGHT_HEADLESS
        )
        context: BrowserContext = await browser.new_context(
            user_agent=_ua.random,
            locale="en-IN",
            viewport={"width": 1366, "height": 900},
        )
        page = await context.new_page()
        try:
            yield page
        finally:
            await context.close()
            await browser.close()


async def cached_search(cache_namespace: str, query: str, fetch_fn):
    """
    Wraps a scraper's search coroutine with a Redis cache keyed on
    platform + query, so identical searches within SCRAPER_CACHE_TTL_SECONDS
    don't re-scrape the live site.
    """
    key = build_cache_key("scrape", cache_namespace, query.lower().strip())
    cached = await cache_get(key)
    if cached is not None:
        return cached

    results = await fetch_fn()
    serializable = [r.model_dump(mode="json") for r in results]
    await cache_set(key, serializable, ttl_seconds=settings.SCRAPER_CACHE_TTL_SECONDS)
    return serializable
