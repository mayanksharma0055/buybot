"""
Ajio scraper.

Similar structure to Myntra — a client-rendered React SPA, so Playwright
handles navigation + hydration wait before we read the product grid.
"""

from typing import List, Optional
from urllib.parse import quote_plus

from loguru import logger

from app.models.enums import AvailabilityStatus, Platform
from app.schemas.product import ProductCreate
from app.scrapers.base import BaseScraper, ScraperError
from app.scrapers.common import get_browser_page

SEARCH_URL = "https://www.ajio.com/search/?text={query}"


class AjioScraper(BaseScraper):
    platform = Platform.AJIO

    async def search(self, query: str, max_results: int = 20) -> List[ProductCreate]:
        url = SEARCH_URL.format(query=quote_plus(query))
        products: List[ProductCreate] = []

        try:
            async with get_browser_page() as page:
                await page.goto(url, wait_until="networkidle", timeout=self.timeout * 1000)
                await page.wait_for_selector("div.item", timeout=self.timeout * 1000)
                cards = await page.query_selector_all("div.item")

                for card in cards[:max_results]:
                    try:
                        product = await self._parse_card(card)
                        if product:
                            products.append(product)
                    except Exception as exc:  # noqa: BLE001
                        logger.warning(f"[ajio] failed to parse a result card: {exc}")
                        continue

        except Exception as exc:  # noqa: BLE001
            raise ScraperError(self.platform, f"search failed: {exc}") from exc

        return products

    async def _parse_card(self, card) -> Optional[ProductCreate]:
        brand_el = await card.query_selector("div.brand")
        brand = (await brand_el.inner_text()).strip() if brand_el else None

        name_el = await card.query_selector("div.nameCls")
        name = (await name_el.inner_text()).strip() if name_el else None
        title = f"{brand} {name}".strip() if brand or name else None
        if not title:
            return None

        link_el = await card.query_selector("a")
        href = await link_el.get_attribute("href") if link_el else None
        if not href:
            return None
        product_url = href if href.startswith("http") else f"https://www.ajio.com{href}"

        image_el = await card.query_selector("img")
        image_url = await image_el.get_attribute("src") if image_el else None

        price_el = await card.query_selector("span.price strong, div.price")
        price_text = await price_el.inner_text() if price_el else None
        price = self.parse_price(price_text)
        if price is None:
            return None

        original_price_el = await card.query_selector("span.orginal-price")
        original_price_text = await original_price_el.inner_text() if original_price_el else None
        original_price = self.parse_price(original_price_text)

        discount_el = await card.query_selector("span.discount")
        discount_text = await discount_el.inner_text() if discount_el else None
        discount_percent = self.parse_price(discount_text)

        rating_el = await card.query_selector("p.rating")
        rating_text = await rating_el.inner_text() if rating_el else None
        rating = self.parse_rating(rating_text)

        return ProductCreate(
            title=title,
            brand=brand,
            price=price,
            original_price=original_price,
            discount_percent=discount_percent or self.compute_discount(price, original_price),
            rating=rating,
            review_count=None,
            seller="Ajio",
            availability=AvailabilityStatus.IN_STOCK,
            delivery_date=None,
            is_free_delivery=False,
            has_prime_or_plus=False,
            platform=self.platform,
            image_url=image_url,
            product_url=product_url,
            specifications=None,
        )
