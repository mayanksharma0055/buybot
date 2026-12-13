"""
Scraper registry.

The search/aggregation service imports `SCRAPER_REGISTRY` to fan a query
out across every platform (or a filtered subset) without needing to know
about each scraper module individually. Adding a new platform is just:
write the scraper class, add it to Platform enum, register it here.
"""

from typing import Dict, Type

from app.models.enums import Platform
from app.scrapers.ajio import AjioScraper
from app.scrapers.amazon import AmazonScraper
from app.scrapers.base import BaseScraper
from app.scrapers.croma import CromaScraper
from app.scrapers.flipkart import FlipkartScraper
from app.scrapers.meesho import MeeshoScraper
from app.scrapers.myntra import MyntraScraper
from app.scrapers.nykaa import NykaaScraper
from app.scrapers.reliance_digital import RelianceDigitalScraper

SCRAPER_REGISTRY: Dict[Platform, Type[BaseScraper]] = {
    Platform.AMAZON: AmazonScraper,
    Platform.FLIPKART: FlipkartScraper,
    Platform.MYNTRA: MyntraScraper,
    Platform.AJIO: AjioScraper,
    Platform.CROMA: CromaScraper,
    Platform.RELIANCE_DIGITAL: RelianceDigitalScraper,
    Platform.NYKAA: NykaaScraper,
    Platform.MEESHO: MeeshoScraper,
}


def get_scraper(platform: Platform) -> BaseScraper:
    scraper_cls = SCRAPER_REGISTRY[platform]
    return scraper_cls()


def get_all_scrapers() -> list[BaseScraper]:
    return [cls() for cls in SCRAPER_REGISTRY.values()]
