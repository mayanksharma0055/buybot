"""Meesho scraper (value/budget marketplace)."""

from typing import List, Optional
from urllib.parse import quote_plus

from loguru import logger

from app.models.enums import AvailabilityStatus, Platform
from app.schemas.product import ProductCreate
from app.scrapers.base import BaseScraper, ScraperError
from app.scrapers.common import get_browser_page

SEARCH_URL = "https://www.meesho.com/search?q={query}"


class MeeshoScraper(BaseScraper):
    platform = Platform.MEESHO

    async def search(self, query: str, max_results: int = 20) -> List[ProductCreate]:
        url = SEARCH_URL.format(query=quote_plus(query))
        products: List[ProductCreate] = []

        try:
            async with get_browser_page() as page:
                await page.goto(url, wait_until="networkidle", timeout=self.timeout * 1000)
                await page.wait_for_selector('div[class*="ProductList"] a', timeout=self.timeout * 1000)
                cards = await page.query_selector_all('div[class*="ProductList"] a')

                for card in cards[:max_results]:
                    try:
                        product = await self._parse_card(card)
                        if product:
                            products.append(product)
                    except Exception as exc:  # noqa: BLE001
                        logger.warning(f"[meesho] failed to parse a result card: {exc}")
                        continue

        except Exception as exc:  # noqa: BLE001
            raise ScraperError(self.platform, f"search failed: {exc}") from exc

        return products

    async def _parse_card(self, card) -> Optional[ProductCreate]:
        title_el = await card.query_selector('p[class*="Text"]')
        title = (await title_el.inner_text()).strip() if title_el else None
        if not title:
            return None

        href = await card.get_attribute("href")
        if not href:
            return None
        product_url = href if href.startswith("http") else f"https://www.meesho.com{href}"

        image_el = await card.query_selector("img")
        image_url = await image_el.get_attribute("src") if image_el else None

        price_el = await card.query_selector('h5[class*="Text"], span[class*="Price"]')
        price_text = await price_el.inner_text() if price_el else None
        price = self.parse_price(price_text)
        if price is None:
            return None

        rating_el = await card.query_selector('span[class*="Rating"]')
        rating_text = await rating_el.inner_text() if rating_el else None
        rating = self.parse_rating(rating_text)

        return ProductCreate(
            title=title,
            price=price,
            original_price=None,
            discount_percent=None,
            rating=rating,
            review_count=None,
            seller="Meesho",
            availability=AvailabilityStatus.IN_STOCK,
            delivery_date=None,
            is_free_delivery=True,
            has_prime_or_plus=False,
            platform=self.platform,
            image_url=image_url,
            product_url=product_url,
            specifications=None,
        )
