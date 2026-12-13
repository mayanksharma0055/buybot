"""
Myntra scraper.

Myntra's search UI is a React SPA served from myntra.com/search-results —
results only exist in the DOM after client-side rendering, so Playwright
is required (a plain httpx GET would just return an empty shell).
"""

from typing import List, Optional
from urllib.parse import quote_plus

from loguru import logger

from app.models.enums import AvailabilityStatus, Platform
from app.schemas.product import ProductCreate
from app.scrapers.base import BaseScraper, ScraperError
from app.scrapers.common import get_browser_page

SEARCH_URL = "https://www.myntra.com/{query}"


class MyntraScraper(BaseScraper):
    platform = Platform.MYNTRA

    async def search(self, query: str, max_results: int = 20) -> List[ProductCreate]:
        url = SEARCH_URL.format(query=quote_plus(query.replace(" ", "-")))
        products: List[ProductCreate] = []

        try:
            async with get_browser_page() as page:
                await page.goto(url, wait_until="networkidle", timeout=self.timeout * 1000)
                await page.wait_for_selector("li.product-base", timeout=self.timeout * 1000)
                cards = await page.query_selector_all("li.product-base")

                for card in cards[:max_results]:
                    try:
                        product = await self._parse_card(card)
                        if product:
                            products.append(product)
                    except Exception as exc:  # noqa: BLE001
                        logger.warning(f"[myntra] failed to parse a result card: {exc}")
                        continue

        except Exception as exc:  # noqa: BLE001
            raise ScraperError(self.platform, f"search failed: {exc}") from exc

        return products

    async def _parse_card(self, card) -> Optional[ProductCreate]:
        brand_el = await card.query_selector("h3.product-brand")
        brand = (await brand_el.inner_text()).strip() if brand_el else None

        name_el = await card.query_selector("h4.product-product")
        name = (await name_el.inner_text()).strip() if name_el else None
        title = f"{brand} {name}".strip() if brand or name else None
        if not title:
            return None

        link_el = await card.query_selector("a")
        href = await link_el.get_attribute("href") if link_el else None
        if not href:
            return None
        product_url = href if href.startswith("http") else f"https://www.myntra.com/{href}"

        image_el = await card.query_selector("img.img-responsive, picture img")
        image_url = await image_el.get_attribute("src") if image_el else None

        price_el = await card.query_selector("span.product-discountedPrice, div.product-price span")
        price_text = await price_el.inner_text() if price_el else None
        price = self.parse_price(price_text)
        if price is None:
            return None

        original_price_el = await card.query_selector("span.product-strike")
        original_price_text = await original_price_el.inner_text() if original_price_el else None
        original_price = self.parse_price(original_price_text)

        discount_el = await card.query_selector("span.product-discountPercentage")
        discount_text = await discount_el.inner_text() if discount_el else None
        discount_percent = self.parse_price(discount_text)

        rating_el = await card.query_selector("div.product-ratingsContainer span")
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
            seller="Myntra",
            availability=AvailabilityStatus.IN_STOCK,
            delivery_date=None,
            is_free_delivery=False,
            has_prime_or_plus=False,
            platform=self.platform,
            image_url=image_url,
            product_url=product_url,
            specifications=None,
        )
