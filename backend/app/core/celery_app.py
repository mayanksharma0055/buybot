"""
Celery application instance.

Background jobs live in app/services/tasks.py (imported below to register
them) and cover: periodic price-drop checks, scheduled re-scraping of
tracked products, and async email sending.
"""

from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "buybot",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.services.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=600,
    worker_prefetch_multiplier=1,
)

celery_app.conf.beat_schedule = {
    "check-price-alerts-every-30-minutes": {
        "task": "app.services.tasks.check_price_alerts",
        "schedule": crontab(minute="*/30"),
    },
    "refresh-popular-products-hourly": {
        "task": "app.services.tasks.refresh_popular_products",
        "schedule": crontab(minute=0),
    },
}
