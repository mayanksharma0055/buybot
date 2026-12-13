"""Enumerations shared across models, schemas, and scrapers."""

import enum


class Platform(str, enum.Enum):
    AMAZON = "amazon"
    FLIPKART = "flipkart"
    MYNTRA = "myntra"
    AJIO = "ajio"
    CROMA = "croma"
    RELIANCE_DIGITAL = "reliance_digital"
    NYKAA = "nykaa"
    MEESHO = "meesho"


class AvailabilityStatus(str, enum.Enum):
    IN_STOCK = "in_stock"
    OUT_OF_STOCK = "out_of_stock"
    LIMITED_STOCK = "limited_stock"
    PREORDER = "preorder"
    UNKNOWN = "unknown"


class SortOption(str, enum.Enum):
    PRICE_LOW_TO_HIGH = "price_low_to_high"
    PRICE_HIGH_TO_LOW = "price_high_to_low"
    RATING = "rating"
    POPULARITY = "popularity"
    NEWEST = "newest"
    RELEVANCE = "relevance"


class AlertType(str, enum.Enum):
    PRICE_DROP = "price_drop"
    BACK_IN_STOCK = "back_in_stock"
    DISCOUNT_INCREASE = "discount_increase"
