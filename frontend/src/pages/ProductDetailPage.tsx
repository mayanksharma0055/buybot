import { useEffect } from "react";
import { Link, useParams } from "react-router-dom";
import { ExternalLink, Heart, Scale, Star, Truck } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Badge, Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { PriceHistoryChart } from "@/components/product/PriceHistoryChart";
import { PriceAlertDialog } from "@/components/product/PriceAlertDialog";
import { useProduct, usePriceHistory } from "@/hooks/useProducts";
import { useAddToWishlist, useRemoveFromWishlist, useWishlist } from "@/hooks/useWishlist";
import { useCompareStore } from "@/store/compare-store";
import { useAuthStore } from "@/store/auth-store";
import { useToast } from "@/hooks/useToast";
import { historyApi } from "@/lib/api/user-features";
import { formatCurrency } from "@/lib/utils";
import { PLATFORM_LABELS } from "@/types/product";

export default function ProductDetailPage() {
  const { productId } = useParams<{ productId: string }>();
  const { data: product, isLoading } = useProduct(productId);
  const { data: priceHistory } = usePriceHistory(productId);
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  const { data: wishlist } = useWishlist();
  const addToWishlist = useAddToWishlist();
  const removeFromWishlist = useRemoveFromWishlist();
  const { addItem, removeItem, isInCompare, isFull } = useCompareStore();
  const { toast, success } = useToast();

  useEffect(() => {
    if (productId && isAuthenticated) {
      historyApi.recordView(productId).catch(() => {});
    }
  }, [productId, isAuthenticated]);

  if (isLoading) {
    return (
      <div className="container grid grid-cols-1 gap-10 py-10 lg:grid-cols-2">
        <Skeleton className="aspect-square w-full rounded-xl" />
        <div className="space-y-4">
          <Skeleton className="h-4 w-24" />
          <Skeleton className="h-8 w-3/4" />
          <Skeleton className="h-10 w-40" />
          <Skeleton className="h-24 w-full" />
        </div>
      </div>
    );
  }

  if (!product) {
    return (
      <div className="container flex flex-col items-center gap-3 py-24 text-center">
        <p className="font-display text-xl font-semibold">Product not found</p>
        <p className="text-sm text-muted-foreground">It may have been removed or the link is incorrect.</p>
        <Button asChild>
          <Link to="/search">Back to search</Link>
        </Button>
      </div>
    );
  }

  const inWishlist = Boolean(wishlist?.some((w) => w.product.id === product.id));
  const inCompare = isInCompare(product.id);

  function handleWishlistToggle() {
    if (!isAuthenticated) {
      toast("Log in required", "Create a free account to save items to your wishlist.");
      return;
    }
    if (inWishlist) {
      removeFromWishlist.mutate(product!.id);
    } else {
      addToWishlist.mutate(product!.id);
      success("Added to wishlist");
    }
  }

  function handleCompareToggle() {
    if (inCompare) {
      removeItem(product!.id);
      return;
    }
    if (isFull) {
      toast("Compare list full", "Remove an item before adding another (max 4).");
      return;
    }
    addItem(product!);
    success("Added to compare");
  }

  return (
    <div className="container py-10">
      <div className="grid grid-cols-1 gap-10 lg:grid-cols-2">
        <div className="aspect-square overflow-hidden rounded-xl border border-border bg-muted">
          <img
            src={product.image_url ?? "/placeholder-product.svg"}
            alt={product.title}
            className="h-full w-full object-cover"
            onError={(e) => {
              (e.currentTarget as HTMLImageElement).src = "/placeholder-product.svg";
            }}
          />
        </div>

        <div className="flex flex-col">
          <div className="flex items-center gap-2">
            <Badge variant="outline">{PLATFORM_LABELS[product.platform]}</Badge>
            {product.availability === "in_stock" && <Badge variant="success">In stock</Badge>}
            {product.availability === "out_of_stock" && <Badge variant="destructive">Out of stock</Badge>}
            {product.has_prime_or_plus && <Badge variant="secondary">Prime</Badge>}
          </div>

          <h1 className="mt-3 font-display text-2xl font-bold leading-tight sm:text-3xl">{product.title}</h1>

          {product.rating != null && (
            <div className="mt-2 flex items-center gap-2 text-sm">
              <span className="flex items-center gap-1 font-medium">
                <Star className="h-4 w-4 fill-primary text-primary" />
                {product.rating.toFixed(1)}
              </span>
              {product.review_count ? (
                <span className="text-muted-foreground">({product.review_count.toLocaleString("en-IN")} reviews)</span>
              ) : null}
              {product.seller && <span className="text-muted-foreground">· Sold by {product.seller}</span>}
            </div>
          )}

          <div className="mt-5 flex items-baseline gap-3">
            <span className="font-mono text-3xl font-bold">{formatCurrency(product.price, product.currency)}</span>
            {product.original_price && product.original_price > product.price && (
              <>
                <span className="font-mono text-lg text-muted-foreground line-through">
                  {formatCurrency(product.original_price, product.currency)}
                </span>
                <Badge variant="destructive">{Math.round(product.discount_percent ?? 0)}% OFF</Badge>
              </>
            )}
          </div>

          {(product.is_free_delivery || product.delivery_date) && (
            <div className="mt-3 flex items-center gap-1.5 text-sm text-secondary">
              <Truck className="h-4 w-4" />
              {product.is_free_delivery ? "Free delivery" : product.delivery_date}
            </div>
          )}

          {product.description && (
            <p className="mt-5 text-sm leading-relaxed text-muted-foreground">{product.description}</p>
          )}

          <div className="mt-6 flex flex-wrap gap-3">
            <Button size="lg" asChild>
              <a href={product.product_url} target="_blank" rel="noopener noreferrer" className="gap-2">
                View on {PLATFORM_LABELS[product.platform]} <ExternalLink className="h-4 w-4" />
              </a>
            </Button>
            <Button variant="outline" size="lg" onClick={handleWishlistToggle} className="gap-2">
              <Heart className={inWishlist ? "h-4 w-4 fill-destructive text-destructive" : "h-4 w-4"} />
              {inWishlist ? "Saved" : "Save"}
            </Button>
            <Button variant="outline" size="lg" onClick={handleCompareToggle} className="gap-2">
              <Scale className={inCompare ? "h-4 w-4 text-primary" : "h-4 w-4"} />
              {inCompare ? "In compare" : "Compare"}
            </Button>
            <PriceAlertDialog productId={product.id} currentPrice={product.price} />
          </div>
        </div>
      </div>

      <div className="mt-12 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Price history</CardTitle>
          </CardHeader>
          <CardContent>
            <PriceHistoryChart data={priceHistory ?? []} />
          </CardContent>
        </Card>

        {product.specifications && Object.keys(product.specifications).length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle>Specifications</CardTitle>
            </CardHeader>
            <CardContent>
              <dl className="divide-y divide-border text-sm">
                {Object.entries(product.specifications).map(([key, value]) => (
                  <div key={key} className="flex justify-between py-2">
                    <dt className="text-muted-foreground">{key}</dt>
                    <dd className="font-medium">{value}</dd>
                  </div>
                ))}
              </dl>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
