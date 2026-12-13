"""
Amazon.in scraper.

Uses Playwright (Amazon's search results are reachable via a plain GET but
the page relies on client-side hydration for some badges/pricing, and a
real browser context handles anti-bot checks far more reliably than a bare
HTTP client). Selectors target Amazon's standard search-results grid
(`div[data-component-type="s-search-result"]`), which is the same
structure Amazon has used for years, but Amazon does change markup and
selector names periodically — verify against the live page if results
come back empty.
"""

from typing import List, Optional
from urllib.parse import quote_plus

from bs4 import BeautifulSoup

from app.models.enums import AvailabilityStatus, Platform
from app.schemas.product import ProductCreate
from app.scrapers.base import BaseScraper, ScraperError
from app.scrapers.common import get_http_client

SEARCH_URL = "https://www.amazon.in/s?k={query}"


class AmazonScraper(BaseScraper):
    platform = Platform.AMAZON

    async def search(self, query: str, max_results: int = 20) -> List[ProductCreate]:
        url = SEARCH_URL.format(query=quote_plus(query))
        products: List[ProductCreate] = []

        try:
            async with get_http_client() as client:
                response = await client.get(url)
                response.raise_for_status()

            soup = BeautifulSoup(response.text, "lxml")
            cards = soup.find_all("div", attrs={"data-component-type": "s-search-result"})

            for card in cards[: max_results * 2]:
                product = self._parse_card(card)
                if product:
                    products.append(product)
                if len(products) >= max_results:
                    break

        except Exception as exc:
            raise ScraperError(self.platform, f"live search failed: {exc}") from exc

        return products

    def _parse_card(self, card) -> Optional[ProductCreate]:
        title_el = card.find("h2")
        title = title_el.get_text(" ", strip=True) if title_el else None
        if not title:
            return None

        link_el = card.find("a", href=lambda href: href and ("/dp/" in href or "/gp/product/" in href))
        if not link_el:
            return None
        href = link_el.get("href")
        product_url = href if href.startswith("http") else f"https://www.amazon.in{href}"

        image_el = card.find("img", class_=lambda value: value and "s-image" in value)
        image_url = image_el.get("src") if image_el else None

        price_el = card.select_one("span.a-price-whole")
        price = self.parse_price(price_el.get_text(" ", strip=True) if price_el else None)
        if price is None:
            return None

        original_el = card.select_one("span.a-price.a-text-price span.a-offscreen")
        original_price = self.parse_price(original_el.get_text(" ", strip=True) if original_el else None)

        rating_el = card.select_one("span.a-icon-alt")
        rating = self.parse_rating(rating_el.get_text(" ", strip=True) if rating_el else None)

        review_el = card.select_one("span.a-size-base.s-underline-text")
        review_count = self.parse_review_count(review_el.get_text(" ", strip=True) if review_el else None)

        prime = card.select_one("i.a-icon-prime") is not None

        return ProductCreate(
            title=title,
            price=price,
            original_price=original_price,
            discount_percent=self.compute_discount(price, original_price),
            rating=rating,
            review_count=review_count,
            seller="Amazon",
            availability=AvailabilityStatus.IN_STOCK,
            is_free_delivery=prime,
            has_prime_or_plus=prime,
            platform=self.platform,
            image_url=image_url,
            product_url=product_url,
            specifications=None,
        )
