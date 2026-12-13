# BuyBot

An AI-powered shopping assistant that searches, compares, and recommends products across
Amazon, Flipkart, Myntra, Ajio, Croma, Reliance Digital, Nykaa, and Meesho.

## Stack

- **Frontend**: React 19, TypeScript, Vite, Tailwind CSS, Radix UI, Framer Motion, React Query, Zustand
- **Backend**: FastAPI, SQLAlchemy (async), PostgreSQL, Redis, Celery, Playwright/BeautifulSoup scrapers, JWT auth
- **AI**: OpenAI-compatible chat completion for the shopping assistant

## Quick start (Docker)

```bash
cp .env.example .env
# edit .env — at minimum set JWT_SECRET_KEY and AI_API_KEY

docker compose up --build
```

- Frontend: http://localhost:5173
- API: http://localhost:8000
- API docs (Swagger): http://localhost:8000/docs
- API docs (ReDoc): http://localhost:8000/redoc

Run the initial migration once the `postgres` container is healthy:

```bash
docker compose exec backend alembic upgrade head
```

## Local development (without Docker)

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt --break-system-packages
playwright install --with-deps chromium

# requires local Postgres + Redis running, and .env configured
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Project structure

```
backend/app/
  core/         # config, security, JWT, celery, redis
  database/     # async session + declarative base
  models/       # SQLAlchemy ORM models
  schemas/      # Pydantic request/response contracts
  repositories/ # raw DB queries, one per model
  services/     # business logic (auth, search, AI assistant, recommendations, admin...)
  scrapers/     # one module per e-commerce platform, all returning a common Product schema
  routers/      # FastAPI route handlers
  middleware/   # exception handling, rate limiting, request logging

frontend/src/
  components/   # UI primitives, layout, product, auth, landing, admin components
  pages/        # route-level pages
  hooks/        # React Query hooks per feature area
  store/        # Zustand stores (auth, theme, compare)
  lib/          # API client, per-feature API modules, utils
  types/        # TypeScript types mirroring backend schemas
```

## Notes on the scrapers

The scrapers in `backend/app/scrapers/` are structurally complete and follow each platform's
real page layout, but e-commerce sites change their DOM and anti-bot defenses frequently.
Treat the CSS selectors as a strong starting point — verify/adjust them against the live site
before relying on them in production, and consider rotating proxies/user agents at scale.

## Environment variables

See `.env.example` for the full list. Key ones to set before running:

- `JWT_SECRET_KEY` — long random string
- `DATABASE_URL` / `DATABASE_URL_SYNC` — Postgres connection strings
- `AI_API_KEY`, `AI_API_BASE_URL`, `AI_MODEL_NAME` — any OpenAI-compatible provider
- `SMTP_*` — for password reset and price alert emails
