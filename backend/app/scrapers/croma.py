"""Croma (electronics retailer) scraper."""

from typing import List, Optional
from urllib.parse import quote_plus

from loguru import logger

from app.models.enums import AvailabilityStatus, Platform
from app.schemas.product import ProductCreate
from app.scrapers.base import BaseScraper, ScraperError
from app.scrapers.common import get_browser_page

SEARCH_URL = "https://www.croma.com/searchB?q={query}%3Arelevance&text={query}"


class CromaScraper(BaseScraper):
    platform = Platform.CROMA

    async def search(self, query: str, max_results: int = 20) -> List[ProductCreate]:
        encoded = quote_plus(query)
        url = SEARCH_URL.format(query=encoded)
        products: List[ProductCreate] = []

        try:
            async with get_browser_page() as page:
                await page.goto(url, wait_until="networkidle", timeout=self.timeout * 1000)
                await page.wait_for_selector("li.product-item", timeout=self.timeout * 1000)
                cards = await page.query_selector_all("li.product-item")

                for card in cards[:max_results]:
                    try:
                        product = await self._parse_card(card)
                        if product:
                            products.append(product)
                    except Exception as exc:  # noqa: BLE001
                        logger.warning(f"[croma] failed to parse a result card: {exc}")
                        continue

        except Exception as exc:  # noqa: BLE001
            raise ScraperError(self.platform, f"search failed: {exc}") from exc

        return products

    async def _parse_card(self, card) -> Optional[ProductCreate]:
        title_el = await card.query_selector("h3.product-title, a.product-title")
        title = (await title_el.inner_text()).strip() if title_el else None
        if not title:
            return None

        link_el = await card.query_selector("a")
        href = await link_el.get_attribute("href") if link_el else None
        if not href:
            return None
        product_url = href if href.startswith("http") else f"https://www.croma.com{href}"

        image_el = await card.query_selector("img")
        image_url = await image_el.get_attribute("src") if image_el else None

        price_el = await card.query_selector("span.amount, span.new-price")
        price_text = await price_el.inner_text() if price_el else None
        price = self.parse_price(price_text)
        if price is None:
            return None

        original_price_el = await card.query_selector("span.old-price")
        original_price_text = await original_price_el.inner_text() if original_price_el else None
        original_price = self.parse_price(original_price_text)

        rating_el = await card.query_selector("span.rating-count, div.rating")
        rating_text = await rating_el.inner_text() if rating_el else None
        rating = self.parse_rating(rating_text)

        return ProductCreate(
            title=title,
            price=price,
            original_price=original_price,
            discount_percent=self.compute_discount(price, original_price),
            rating=rating,
            review_count=None,
            seller="Croma",
            availability=AvailabilityStatus.IN_STOCK,
            delivery_date=None,
            is_free_delivery=False,
            has_prime_or_plus=False,
            platform=self.platform,
            image_url=image_url,
            product_url=product_url,
            specifications=None,
        )
