"""
BuyBot API — application entrypoint.

Wires together all routers, CORS, rate limiting, request logging, and
global exception handling. Run with:
    uvicorn app.main:app --reload
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi
from loguru import logger

from app.core.config import settings
from app.middleware.exception_handlers import register_exception_handlers
from app.middleware.logging_middleware import register_request_logging
from app.middleware.rate_limit import register_rate_limiting
from app.routers import admin, assistant, auth, compare, dashboard, history, price_tracking, search, wishlist


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME} in {settings.APP_ENV} mode")
    try:
        from app.database.session import engine, init_db
        await init_db()
        logger.info("Database initialized")
    except Exception as exc:
        logger.error(f"Database initialization failed: {exc}")
    yield
    try:
        await engine.dispose()
    except Exception:
        pass
    logger.info(f"Shutting down {settings.APP_NAME}")


app = FastAPI(
    title="BuyBot API",
    description=(
        "AI-powered shopping assistant that searches, compares, and recommends "
        "products across Amazon, Flipkart, Myntra, Ajio, Croma, Reliance Digital, "
        "Nykaa, and Meesho."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ---------- CORS ----------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Rate limiting ----------
register_rate_limiting(app)

# ---------- Request logging ----------
register_request_logging(app)

# ---------- Global exception handling ----------
register_exception_handlers(app)

# ---------- Routers ----------
API_PREFIX = settings.API_V1_PREFIX

app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(search.router, prefix=API_PREFIX)
app.include_router(compare.router, prefix=API_PREFIX)
app.include_router(wishlist.router, prefix=API_PREFIX)
app.include_router(history.router, prefix=API_PREFIX)
app.include_router(price_tracking.router, prefix=API_PREFIX)
app.include_router(dashboard.router, prefix=API_PREFIX)
app.include_router(assistant.router, prefix=API_PREFIX)
app.include_router(admin.router, prefix=API_PREFIX)


@app.get("/health", tags=["System"])
async def health_check() -> dict:
    return {"status": "ok", "app": settings.APP_NAME, "env": settings.APP_ENV}


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    schema["components"]["securitySchemes"] = {
        "BearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
    }
    for path in schema["paths"].values():
        for method in path.values():
            method.setdefault("security", [{"BearerAuth": []}])
    app.openapi_schema = schema
    return app.openapi_schema


app.openapi = custom_openapi
