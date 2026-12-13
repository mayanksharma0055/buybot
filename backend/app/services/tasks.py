"""
Celery background tasks.

`check_price_alerts` and `refresh_popular_products` run on the beat
schedule defined in app/core/celery_app.py. Both need a synchronous DB
session since Celery workers aren't natively async; we use the sync
engine/session for that reason (see database/session.py's async engine
vs. this task-only sync session below).
"""

import asyncio
from datetime import datetime, timezone

from loguru import logger
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.celery_app import celery_app
from app.core.config import settings
from app.models.enums import AlertType
from app.models.price_alert import PriceAlert
from app.models.product import Product
from app.utils.email import send_price_drop_email

_sync_engine = create_engine(settings.DATABASE_URL_SYNC, pool_pre_ping=True)
SyncSessionLocal = sessionmaker(bind=_sync_engine, autoflush=False, expire_on_commit=False)


@celery_app.task(name="app.services.tasks.check_price_alerts")
def check_price_alerts() -> str:
    """
    For every active price alert, compares the alert's target/condition
    against the product's current cached price/availability and sends a
    notification email if triggered.
    """
    session: Session = SyncSessionLocal()
    triggered_count = 0
    try:
        alerts = (
            session.query(PriceAlert)
            .filter(PriceAlert.is_active.is_(True))
            .join(Product, Product.id == PriceAlert.product_id)
            .all()
        )
        for alert in alerts:
            product = session.get(Product, alert.product_id)
            if product is None:
                continue

            should_trigger = False
            if alert.alert_type == AlertType.PRICE_DROP and alert.target_price is not None:
                should_trigger = product.price <= alert.target_price
            elif alert.alert_type == AlertType.BACK_IN_STOCK:
                should_trigger = product.availability.value == "in_stock"
            elif alert.alert_type == AlertType.DISCOUNT_INCREASE and alert.target_price is not None:
                should_trigger = (product.discount_percent or 0) >= alert.target_price

            if should_trigger:
                user = alert.user
                try:
                    asyncio.run(
                        send_price_drop_email(
                            to_email=user.email,
                            full_name=user.full_name,
                            product_title=product.title,
                            new_price=product.price,
                            product_url=product.product_url,
                        )
                    )
                except Exception as exc:  # noqa: BLE001
                    logger.error(f"failed to send price alert email: {exc}")

                alert.triggered_at = datetime.now(timezone.utc)
                alert.last_notified_at = datetime.now(timezone.utc)
                alert.is_active = False  # one-shot alert; user can re-subscribe
                triggered_count += 1

        session.commit()
    finally:
        session.close()

    return f"Checked price alerts, triggered {triggered_count}"


@celery_app.task(name="app.services.tasks.refresh_popular_products")
def refresh_popular_products() -> str:
    """
    Re-scrapes the top N most popular cached products' search terms so
    price/rating/availability data doesn't go stale for high-traffic items.
    """
    from app.scrapers import get_scraper

    session: Session = SyncSessionLocal()
    refreshed = 0
    try:
        top_products = (
            session.query(Product).order_by(Product.popularity_score.desc()).limit(20).all()
        )
        seen_queries = set()
        for product in top_products:
            query = product.title.split()[:5]
            query_str = " ".join(query)
            if query_str in seen_queries:
                continue
            seen_queries.add(query_str)
            try:
                scraper = get_scraper(product.platform)
                results = asyncio.run(scraper.search(query_str, max_results=5))
                refreshed += len(results)
                # Note: actual upsert into the DB happens through the async
                # repository path when users search again; this task's job
                # is primarily to keep the scrape cache warm.
            except Exception as exc:  # noqa: BLE001
                logger.warning(f"failed to refresh popular product {product.id}: {exc}")
                continue
    finally:
        session.close()

    return f"Refreshed {refreshed} popular product listings"
