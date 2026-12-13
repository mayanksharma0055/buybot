import { Link } from "react-router-dom";
import { formatDistanceToNow } from "date-fns";
import { Bell, Heart, Search as SearchIcon, Tag } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle, Badge } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Button } from "@/components/ui/button";
import { useDashboard } from "@/hooks/useUserFeatures";
import { useAuthStore } from "@/store/auth-store";
import { formatCurrency } from "@/lib/utils";

const STAT_CARDS = [
  { key: "total_searches" as const, label: "Searches", icon: SearchIcon },
  { key: "total_wishlist_items" as const, label: "Wishlist items", icon: Heart },
  { key: "total_price_alerts" as const, label: "Active alerts", icon: Bell },
];

export default function DashboardPage() {
  const user = useAuthStore((s) => s.user);
  const { data, isLoading } = useDashboard();

  return (
    <div className="container py-8">
      <h1 className="font-display text-2xl font-bold">Welcome back{user?.full_name ? `, ${user.full_name.split(" ")[0]}` : ""}</h1>
      <p className="mt-1 text-sm text-muted-foreground">Here's what's happening with your shopping.</p>

      <div className="mt-6 grid grid-cols-1 gap-4 sm:grid-cols-3">
        {STAT_CARDS.map((stat) => (
          <Card key={stat.key}>
            <CardContent className="flex items-center gap-4 pt-6">
              <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-primary/10 text-primary">
                <stat.icon className="h-5 w-5" />
              </div>
              <div>
                {isLoading ? (
                  <Skeleton className="h-7 w-10" />
                ) : (
                  <p className="font-display text-2xl font-bold">{data?.[stat.key] ?? 0}</p>
                )}
                <p className="text-xs text-muted-foreground">{stat.label}</p>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader className="flex-row items-center justify-between">
            <CardTitle>Recent searches</CardTitle>
            <Button variant="ghost" size="sm" asChild>
              <Link to="/search">New search</Link>
            </Button>
          </CardHeader>
          <CardContent>
            {isLoading && (
              <div className="space-y-3">
                {Array.from({ length: 4 }).map((_, i) => (
                  <Skeleton key={i} className="h-5 w-full" />
                ))}
              </div>
            )}
            {!isLoading && (!data?.recent_searches || data.recent_searches.length === 0) && (
              <p className="text-sm text-muted-foreground">No searches yet — try the search bar above.</p>
            )}
            <ul className="divide-y divide-border">
              {data?.recent_searches.map((s) => (
                <li key={s.id} className="flex items-center justify-between py-2.5 text-sm">
                  <Link to={`/search?q=${encodeURIComponent(s.query)}`} className="font-medium hover:text-primary">
                    {s.query}
                  </Link>
                  <span className="text-xs text-muted-foreground">
                    {s.result_count} results · {formatDistanceToNow(new Date(s.searched_at), { addSuffix: true })}
                  </span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Tag className="h-4 w-4" /> Favorite brands
            </CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading && <Skeleton className="h-16 w-full" />}
            {!isLoading && (!data?.favorite_brands || data.favorite_brands.length === 0) && (
              <p className="text-sm text-muted-foreground">Browse a few products and we'll learn your taste.</p>
            )}
            <div className="flex flex-wrap gap-2">
              {data?.favorite_brands.map((brand) => (
                <Badge key={brand} variant="outline">
                  {brand}
                </Badge>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader className="flex-row items-center justify-between">
            <CardTitle>Wishlist preview</CardTitle>
            <Button variant="ghost" size="sm" asChild>
              <Link to="/wishlist">View all</Link>
            </Button>
          </CardHeader>
          <CardContent className="space-y-3">
            {isLoading && <Skeleton className="h-20 w-full" />}
            {!isLoading && (!data?.recent_wishlist || data.recent_wishlist.length === 0) && (
              <p className="text-sm text-muted-foreground">Nothing saved yet.</p>
            )}
            {data?.recent_wishlist.slice(0, 4).map((item) => (
              <Link
                key={item.id}
                to={`/products/${item.product.id}`}
                className="flex items-center gap-3 rounded-lg border border-border p-2 transition-colors hover:border-primary"
              >
                <img
                  src={item.product.image_url ?? "/placeholder-product.svg"}
                  alt={item.product.title}
                  className="h-12 w-12 rounded object-cover"
                />
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-medium">{item.product.title}</p>
                  <p className="font-mono text-xs text-primary">{formatCurrency(item.product.price)}</p>
                </div>
              </Link>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex-row items-center justify-between">
            <CardTitle>Active price alerts</CardTitle>
            <Button variant="ghost" size="sm" asChild>
              <Link to="/price-alerts">Manage</Link>
            </Button>
          </CardHeader>
          <CardContent className="space-y-3">
            {isLoading && <Skeleton className="h-20 w-full" />}
            {!isLoading && (!data?.active_price_alerts || data.active_price_alerts.length === 0) && (
              <p className="text-sm text-muted-foreground">No active alerts. Track a product's price from its page.</p>
            )}
            {data?.active_price_alerts.slice(0, 4).map((alert) => (
              <Link
                key={alert.id}
                to={`/products/${alert.product.id}`}
                className="flex items-center gap-3 rounded-lg border border-border p-2 transition-colors hover:border-primary"
              >
                <img
                  src={alert.product.image_url ?? "/placeholder-product.svg"}
                  alt={alert.product.title}
                  className="h-12 w-12 rounded object-cover"
                />
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-medium">{alert.product.title}</p>
                  <p className="text-xs text-muted-foreground">
                    {alert.alert_type.replace("_", " ")}
                    {alert.target_price ? ` · ${formatCurrency(alert.target_price)}` : ""}
                  </p>
                </div>
              </Link>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
