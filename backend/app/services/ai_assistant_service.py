"""
AI Shopping Assistant.

Flow for a message like "best gaming laptop under 80000":
  1. Call the LLM once to extract structured shopping intent (search
     keywords, budget, category, min rating) as JSON.
  2. Use that intent to run a real product search against our aggregated
     catalog (scraping fresh results if needed).
  3. Rank candidates with the RecommendationEngine.
  4. Call the LLM a second time to turn the top picks into a natural,
     helpful reply — grounded in the actual product data, not invented.

Works against any OpenAI-compatible endpoint (OpenAI, Azure OpenAI,
OpenRouter, a local vLLM server, etc.) — just point AI_API_BASE_URL /
AI_API_KEY / AI_MODEL_NAME at whichever provider you want.
"""

import json
import uuid
from typing import Optional

from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.schemas.misc import ChatMessageResponse
from app.schemas.product import ProductFilterParams, ProductSummary
from app.services.recommendation_service import RecommendationEngine
from app.services.search_service import SearchService

INTENT_SYSTEM_PROMPT = """You are a shopping intent parser for an e-commerce assistant.
Given a user's message, extract their shopping intent as strict JSON with these fields:
{
  "search_query": "short keyword phrase suitable for a product search, or null if not a product request",
  "budget": number or null,
  "category": string or null,
  "min_rating": number (0-5) or null
}
Only output the JSON object, nothing else. If the message isn't about finding a product, set search_query to null.
"""

REPLY_SYSTEM_PROMPT = """You are BuyBot, a friendly and concise AI shopping assistant.
You will be given the user's question and a JSON list of real, currently available products
that matched their request (with title, price, rating, platform, discount).
Write a short, helpful reply (3-6 sentences) recommending from ONLY these products.
Mention specific product titles, prices, and why they're a good pick (rating, discount, value for budget).
Never invent products or specs that aren't in the provided list. If the list is empty, say so and suggest
the user try a broader search.
"""


class AIAssistantService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.client = AsyncOpenAI(api_key=settings.AI_API_KEY, base_url=settings.AI_API_BASE_URL)
        self.recommender = RecommendationEngine()

    async def chat(
        self, message: str, conversation_id: Optional[str], user_id: Optional[uuid.UUID]
    ) -> ChatMessageResponse:
        conversation_id = conversation_id or str(uuid.uuid4())
        intent = await self._extract_intent(message)

        products_pool = []
        if intent.get("search_query"):
            filters = ProductFilterParams(
                query=intent["search_query"],
                max_price=intent.get("budget"),
                category=intent.get("category"),
                min_rating=intent.get("min_rating"),
                page_size=30,
            )
            products_pool, _ = await SearchService(self.db).search(
                filters, user_id=user_id, refresh_from_web=True
            )

        top_picks = self.recommender.rank(products_pool, budget=intent.get("budget"), top_n=5)
        reply = await self._generate_reply(message, top_picks)

        return ChatMessageResponse(
            reply=reply,
            conversation_id=conversation_id,
            recommended_products=[ProductSummary.model_validate(p) for p in top_picks],
        )

    async def _extract_intent(self, message: str) -> dict:
        try:
            response = await self.client.chat.completions.create(
                model=settings.AI_MODEL_NAME,
                messages=[
                    {"role": "system", "content": INTENT_SYSTEM_PROMPT},
                    {"role": "user", "content": message},
                ],
                temperature=0.1,
                max_tokens=200,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or "{}"
            return json.loads(content)
        except Exception:
            # Fall back to treating the whole message as a search query so
            # the assistant still degrades gracefully if the AI call fails.
            return {"search_query": message, "budget": None, "category": None, "min_rating": None}

    async def _generate_reply(self, message: str, products) -> str:
        product_payload = [
            {
                "title": p.title,
                "price": p.price,
                "rating": p.rating,
                "platform": p.platform.value if hasattr(p.platform, "value") else p.platform,
                "discount_percent": p.discount_percent,
            }
            for p in products
        ]

        try:
            response = await self.client.chat.completions.create(
                model=settings.AI_MODEL_NAME,
                messages=[
                    {"role": "system", "content": REPLY_SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": f"User question: {message}\n\nMatching products: {json.dumps(product_payload)}",
                    },
                ],
                temperature=settings.AI_TEMPERATURE,
                max_tokens=settings.AI_MAX_TOKENS,
            )
            return response.choices[0].message.content or self._fallback_reply(product_payload)
        except Exception:
            return self._fallback_reply(product_payload)

    @staticmethod
    def _fallback_reply(product_payload: list) -> str:
        if not product_payload:
            return (
                "I couldn't find matching products for that right now — try rephrasing your "
                "search or widening your budget a bit."
            )
        top = product_payload[0]
        return (
            f"Based on what's available, {top['title']} at ₹{top['price']:,.0f} looks like a strong pick "
            f"(rated {top['rating'] or 'N/A'}/5 on {top['platform']}). I found "
            f"{len(product_payload)} good options in total — check the cards below for the full list."
        )
