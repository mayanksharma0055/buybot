"""
Smart recommendation engine.

Takes a pool of candidate products (typically the result of a search) and
ranks them using a weighted composite score across the signals BuyBot
cares about: fit-to-budget, rating, popularity, discount size, and
delivery speed. Used by both the AI assistant (to pick what to recommend
in chat) and could be reused for a "recommended for you" dashboard widget.
"""

from typing import List, Optional

from app.models.product import Product


class RecommendationEngine:
    # Tunable weights — must sum to 1.0
    WEIGHT_BUDGET_FIT = 0.30
    WEIGHT_RATING = 0.30
    WEIGHT_POPULARITY = 0.15
    WEIGHT_DISCOUNT = 0.15
    WEIGHT_DELIVERY = 0.10

    def rank(
        self,
        products: List[Product],
        budget: Optional[float] = None,
        top_n: int = 5,
    ) -> List[Product]:
        if not products:
            return []

        max_popularity = max((p.popularity_score for p in products), default=0) or 1
        max_discount = max((p.discount_percent or 0 for p in products), default=0) or 1

        scored = [(p, self._score(p, budget, max_popularity, max_discount)) for p in products]
        scored.sort(key=lambda pair: pair[1], reverse=True)
        return [p for p, _ in scored[:top_n]]

    def _score(
        self, product: Product, budget: Optional[float], max_popularity: float, max_discount: float
    ) -> float:
        budget_score = self._budget_fit_score(product.price, budget)
        rating_score = (product.rating or 2.5) / 5.0
        popularity_score = (product.popularity_score / max_popularity) if max_popularity else 0.0
        discount_score = ((product.discount_percent or 0) / max_discount) if max_discount else 0.0
        delivery_score = 1.0 if (product.is_free_delivery or product.has_prime_or_plus) else 0.5

        return (
            self.WEIGHT_BUDGET_FIT * budget_score
            + self.WEIGHT_RATING * rating_score
            + self.WEIGHT_POPULARITY * popularity_score
            + self.WEIGHT_DISCOUNT * discount_score
            + self.WEIGHT_DELIVERY * delivery_score
        )

    @staticmethod
    def _budget_fit_score(price: float, budget: Optional[float]) -> float:
        """
        1.0 if well within budget, tapering toward 0 as price approaches or
        exceeds budget. Products with no budget constraint just get a
        neutral score so other signals decide the ranking.
        """
        if budget is None or budget <= 0:
            return 0.7
        if price > budget:
            # Penalize but don't zero out — a product slightly over budget
            # may still be worth surfacing if it's excellent on every other axis.
            overage_ratio = (price - budget) / budget
            return max(0.0, 0.5 - overage_ratio)
        # Reward using more of the budget on a better product, but cap the
        # reward so a product at 20% of budget doesn't look "bad".
        usage_ratio = price / budget
        return 0.6 + 0.4 * min(usage_ratio, 1.0)
