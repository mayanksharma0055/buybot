import { Link } from "react-router-dom";
import { Heart, Scale, Star, Truck } from "lucide-react";

import { Badge } from "@/components/ui/card";
import { useAddToWishlist, useRemoveFromWishlist, useWishlist } from "@/hooks/useWishlist";
import { useCompareStore } from "@/store/compare-store";
import { useAuthStore } from "@/store/auth-store";
import { useToast } from "@/hooks/useToast";
import { formatCurrency, cn } from "@/lib/utils";
import { PLATFORM_LABELS, type Product } from "@/types/product";

export function ProductCard({ product }: { product: Product }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  const { data: wishlist } = useWishlist();
  const addToWishlist = useAddToWishlist();
  const removeFromWishlist = useRemoveFromWishlist();
  const { addItem, removeItem, isInCompare, isFull } = useCompareStore();
  const { toast, success } = useToast();

  const inWishlist = Boolean(wishlist?.some((w) => w.product.id === product.id));
  const inCompare = isInCompare(product.id);

  function handleWishlistToggle(e: React.MouseEvent) {
    e.preventDefault();
    if (!isAuthenticated) {
      toast("Log in required", "Create a free account to save items to your wishlist.");
      return;
    }
    if (inWishlist) {
      removeFromWishlist.mutate(product.id);
    } else {
      addToWishlist.mutate(product.id);
      success("Added to wishlist");
    }
  }

  function handleCompareToggle(e: React.MouseEvent) {
    e.preventDefault();
    if (inCompare) {
      removeItem(product.id);
      return;
    }
    if (isFull) {
      toast("Compare list full", "Remove an item before adding another (max 4).");
      return;
    }
    addItem(product);
    success("Added to compare");
  }

  return (
    <Link
      to={`/products/${product.id}`}
      className="group flex flex-col overflow-hidden rounded-xl border border-border bg-card transition-shadow hover:shadow-lg"
    >
      <div className="relative aspect-square overflow-hidden bg-muted">
        <img
          src={product.image_url ?? "/placeholder-product.svg"}
          alt={product.title}
          loading="lazy"
          className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
          onError={(e) => {
            (e.currentTarget as HTMLImageElement).src = "/placeholder-product.svg";
          }}
        />
        {product.discount_percent != null && product.discount_percent > 0 && (
          <Badge variant="destructive" className="absolute left-2 top-2">
            {Math.round(product.discount_percent)}% OFF
          </Badge>
        )}
        {product.has_prime_or_plus && (
          <Badge variant="secondary" className="absolute right-2 top-2">
            Prime
          </Badge>
        )}

        <div className="absolute bottom-2 right-2 flex gap-1.5 opacity-0 transition-opacity group-hover:opacity-100">
          <button
            onClick={handleWishlistToggle}
            aria-label={inWishlist ? "Remove from wishlist" : "Add to wishlist"}
            className={cn(
              "flex h-8 w-8 items-center justify-center rounded-full bg-card/95 shadow-md backdrop-blur",
              inWishlist && "text-destructive"
            )}
          >
            <Heart className={cn("h-4 w-4", inWishlist && "fill-current")} />
          </button>
          <button
            onClick={handleCompareToggle}
            aria-label={inCompare ? "Remove from compare" : "Add to compare"}
            className={cn(
              "flex h-8 w-8 items-center justify-center rounded-full bg-card/95 shadow-md backdrop-blur",
              inCompare && "text-primary"
            )}
          >
            <Scale className="h-4 w-4" />
          </button>
        </div>
      </div>

      <div className="flex flex-1 flex-col gap-1.5 p-3.5">
        <div className="flex items-center justify-between">
          <span className="text-[11px] font-medium uppercase tracking-wide text-muted-foreground">
            {PLATFORM_LABELS[product.platform]}
          </span>
          {product.rating != null && (
            <span className="flex items-center gap-0.5 text-xs font-medium">
              <Star className="h-3 w-3 fill-primary text-primary" />
              {product.rating.toFixed(1)}
              {product.review_count ? (
                <span className="text-muted-foreground">({product.review_count})</span>
              ) : null}
            </span>
          )}
        </div>

        <h3 className="line-clamp-2 min-h-[2.5rem] text-sm font-medium leading-snug">{product.title}</h3>

        <div className="mt-auto flex items-baseline gap-2 pt-1">
          <span className="font-mono text-base font-bold">{formatCurrency(product.price, product.currency)}</span>
          {product.original_price && product.original_price > product.price && (
            <span className="font-mono text-xs text-muted-foreground line-through">
              {formatCurrency(product.original_price, product.currency)}
            </span>
          )}
        </div>

        {(product.is_free_delivery || product.delivery_date) && (
          <div className="flex items-center gap-1 text-xs text-secondary">
            <Truck className="h-3 w-3" />
            {product.is_free_delivery ? "Free delivery" : product.delivery_date}
          </div>
        )}
      </div>
    </Link>
  );
}

export function ProductCardSkeleton() {
  return (
    <div className="overflow-hidden rounded-xl border border-border bg-card">
      <div className="skeleton aspect-square w-full" />
      <div className="space-y-2 p-3.5">
        <div className="skeleton h-3 w-16" />
        <div className="skeleton h-4 w-full" />
        <div className="skeleton h-4 w-3/4" />
        <div className="skeleton h-5 w-20" />
      </div>
    </div>
  );
}
