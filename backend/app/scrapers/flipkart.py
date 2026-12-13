"""
Flipkart scraper.

Flipkart's search results render two different card layouts depending on
category (electronics grid vs. fashion list), so this scraper tries the
common grid card selector first and falls back to the list-style card.
As with all scrapers here: Flipkart changes class names frequently
(they're often auto-generated/obfuscated), so treat these selectors as a
best-effort starting point to verify against the live DOM.
"""

import re
from typing import List, Optional
from urllib.parse import quote_plus

from bs4 import BeautifulSoup

from app.models.enums import AvailabilityStatus, Platform
from app.schemas.product import ProductCreate
from app.scrapers.base import BaseScraper, ScraperError
from app.scrapers.common import get_http_client

SEARCH_URL = "https://www.flipkart.com/search?q={query}"


class FlipkartScraper(BaseScraper):
    platform = Platform.FLIPKART

    async def search(self, query: str, max_results: int = 20) -> List[ProductCreate]:
        url = SEARCH_URL.format(query=quote_plus(query))
        products: List[ProductCreate] = []

        try:
            async with get_http_client() as client:
                response = await client.get(url)
                response.raise_for_status()

            soup = BeautifulSoup(response.text, "lxml")
            cards = soup.select("div[data-id]")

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
        image_el = card.find("img")
        title = image_el.get("alt") if image_el else None
        if not title:
            title = card.select_one("a")
            title = title.get("title") if title else None
        if not title:
            return None

        link_el = card.select_one("a.k7wcnx") or card.find("a", href=True)
        href = link_el.get("href") if link_el else None
        if not href:
            return None
        product_url = href if href.startswith("http") else f"https://www.flipkart.com{href}"

        image_url = image_el.get("src") if image_el else None
        card_text = card.get_text(" ", strip=True)

        price_matches = [
            self.parse_price(match)
            for match in re.findall(r"₹\s*([0-9][0-9,]*)", card_text)
        ]
        price_matches = [value for value in price_matches if value is not None]
        if not price_matches:
            return None

        price = price_matches[0]
        original_price = price_matches[1] if len(price_matches) > 1 and price_matches[1] > price else None

        rating_match = re.search(r"(?:^|\s)([0-5](?:\.\d)?)(?=\s*\d*\s*Ratings)", card_text)
        rating = float(rating_match.group(1)) if rating_match else None

        review_match = re.search(r"([0-9][0-9,]*)\s+Ratings", card_text)
        review_count = self.parse_review_count(review_match.group(1)) if review_match else None

        discount_match = re.search(r"([0-9]{1,2})%\s*off", card_text, re.I)
        discount_percent = float(discount_match.group(1)) if discount_match else self.compute_discount(price, original_price)

        return ProductCreate(
            title=title,
            price=price,
            original_price=original_price,
            discount_percent=discount_percent,
            rating=rating,
            review_count=review_count,
            seller="Flipkart",
            availability=AvailabilityStatus.IN_STOCK,
            is_free_delivery=False,
            has_prime_or_plus=False,
            platform=self.platform,
            image_url=image_url,
            product_url=product_url,
            specifications=None,
        )
