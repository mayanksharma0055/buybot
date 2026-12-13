import { Link } from "react-router-dom";
import { Award, Star, Trash2, TrendingDown } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useComparison } from "@/hooks/useProducts";
import { useCompareStore } from "@/store/compare-store";
import { formatCurrency, cn } from "@/lib/utils";
import { PLATFORM_LABELS, type Product } from "@/types/product";

const ROWS: { key: string; label: string }[] = [
  { key: "price", label: "Price" },
  { key: "rating", label: "Rating" },
  { key: "discount_percent", label: "Discount" },
  { key: "platform", label: "Platform" },
  { key: "seller", label: "Seller" },
  { key: "availability", label: "Availability" },
  { key: "delivery", label: "Delivery" },
];

function renderCell(key: string, product: Product) {
  switch (key) {
    case "price":
      return formatCurrency(product.price, product.currency);
    case "rating":
      return product.rating ? `${product.rating.toFixed(1)} ★ (${product.review_count ?? 0})` : "—";
    case "discount_percent":
      return product.discount_percent ? `${Math.round(product.discount_percent)}%` : "—";
    case "platform":
      return PLATFORM_LABELS[product.platform];
    case "seller":
      return product.seller ?? "—";
    case "availability":
      return product.availability.replace("_", " ");
    case "delivery":
      return product.is_free_delivery ? "Free delivery" : product.delivery_date ?? "—";
    default:
      return "—";
  }
}

export default function ComparePage() {
  const { items, removeItem, clear } = useCompareStore();
  const productIds = items.map((p) => p.id);
  const { data, isLoading } = useComparison(productIds);

  if (items.length === 0) {
    return (
      <div className="container flex flex-col items-center gap-3 py-24 text-center">
        <p className="font-display text-xl font-semibold">Nothing to compare yet</p>
        <p className="max-w-sm text-sm text-muted-foreground">
          Add 2-4 products from search results using the compare icon, then come back here.
        </p>
        <Button asChild>
          <Link to="/search">Browse products</Link>
        </Button>
      </div>
    );
  }

  if (items.length < 2) {
    return (
      <div className="container flex flex-col items-center gap-3 py-24 text-center">
        <p className="font-display text-xl font-semibold">Add one more product</p>
        <p className="max-w-sm text-sm text-muted-foreground">You need at least 2 products to compare.</p>
        <Button asChild>
          <Link to="/search">Browse products</Link>
        </Button>
      </div>
    );
  }

  const products = data?.products ?? items;

  return (
    <div className="container py-8">
      <div className="mb-6 flex items-center justify-between">
        <h1 className="font-display text-2xl font-bold">Compare products</h1>
        <Button variant="ghost" size="sm" onClick={clear} className="gap-1.5 text-destructive">
          <Trash2 className="h-4 w-4" /> Clear all
        </Button>
      </div>

      <div className="overflow-x-auto rounded-xl border border-border">
        <table className="w-full border-collapse text-sm">
          <thead>
            <tr className="border-b border-border bg-surface">
              <th className="w-32 p-4 text-left font-medium text-muted-foreground"> </th>
              {products.map((p) => (
                <th key={p.id} className="min-w-[220px] p-4 text-left">
                  <div className="relative">
                    <button
                      onClick={() => removeItem(p.id)}
                      className="absolute -right-1 -top-1 flex h-6 w-6 items-center justify-center rounded-full bg-muted text-muted-foreground hover:text-foreground"
                      aria-label="Remove from comparison"
                    >
                      ×
                    </button>
                    <Link to={`/products/${p.id}`}>
                      <img
                        src={p.image_url ?? "/placeholder-product.svg"}
                        alt={p.title}
                        className="mb-2 h-28 w-28 rounded-lg border border-border object-cover"
                      />
                      <p className="line-clamp-2 text-sm font-medium">{p.title}</p>
                    </Link>
                    <div className="mt-1.5 flex flex-wrap gap-1">
                      {data?.best_value_id === p.id && (
                        <Badge className="gap-1" variant="default">
                          <Award className="h-3 w-3" /> Best value
                        </Badge>
                      )}
                      {data?.lowest_price_id === p.id && (
                        <Badge className="gap-1" variant="success">
                          <TrendingDown className="h-3 w-3" /> Lowest price
                        </Badge>
                      )}
                      {data?.highest_rating_id === p.id && (
                        <Badge className="gap-1" variant="secondary">
                          <Star className="h-3 w-3" /> Top rated
                        </Badge>
                      )}
                    </div>
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {isLoading &&
              Array.from({ length: 5 }).map((_, i) => (
                <tr key={i} className="border-b border-border">
                  <td className="p-4">
                    <Skeleton className="h-4 w-20" />
                  </td>
                  {products.map((p) => (
                    <td key={p.id} className="p-4">
                      <Skeleton className="h-4 w-24" />
                    </td>
                  ))}
                </tr>
              ))}

            {!isLoading &&
              ROWS.map((row) => (
                <tr key={row.key} className="border-b border-border last:border-0">
                  <td className="p-4 font-medium text-muted-foreground">{row.label}</td>
                  {products.map((p) => (
                    <td
                      key={p.id}
                      className={cn(
                        "p-4",
                        row.key === "price" && data?.lowest_price_id === p.id && "font-semibold text-success",
                        row.key === "rating" && data?.highest_rating_id === p.id && "font-semibold text-secondary"
                      )}
                    >
                      {renderCell(row.key, p)}
                    </td>
                  ))}
                </tr>
              ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
