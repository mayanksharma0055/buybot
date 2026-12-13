import { Link } from "react-router-dom";
import { Bell, BellOff, CheckCircle2 } from "lucide-react";

import { Card, CardContent, Badge } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { usePriceAlerts, useDeactivatePriceAlert } from "@/hooks/useUserFeatures";
import { formatCurrency } from "@/lib/utils";

const ALERT_TYPE_LABELS: Record<string, string> = {
  price_drop: "Price drop",
  back_in_stock: "Back in stock",
  discount_increase: "Discount increase",
};

export default function PriceAlertsPage() {
  const { data, isLoading } = usePriceAlerts();
  const deactivate = useDeactivatePriceAlert();

  return (
    <div className="container max-w-3xl py-8">
      <h1 className="font-display text-2xl font-bold">Price Alerts</h1>
      <p className="mt-1 text-sm text-muted-foreground">
        Manage your price-drop, restock, and discount notifications.
      </p>

      <div className="mt-6 space-y-3">
        {isLoading &&
          Array.from({ length: 3 }).map((_, i) => <Skeleton key={i} className="h-20 w-full rounded-xl" />)}

        {!isLoading && (!data || data.length === 0) && (
          <div className="flex flex-col items-center gap-3 rounded-xl border border-dashed border-border py-16 text-center">
            <Bell className="h-8 w-8 text-muted-foreground" />
            <p className="font-medium">No price alerts yet</p>
            <p className="max-w-sm text-sm text-muted-foreground">
              Open any product page and click "Track price" to get notified about drops or restocks.
            </p>
            <Button asChild>
              <Link to="/search">Browse products</Link>
            </Button>
          </div>
        )}

        {data?.map((alert) => (
          <Card key={alert.id}>
            <CardContent className="flex items-center gap-4 pt-6">
              <img
                src={alert.product.image_url ?? "/placeholder-product.svg"}
                alt={alert.product.title}
                className="h-14 w-14 rounded-lg border border-border object-cover"
              />
              <div className="min-w-0 flex-1">
                <Link to={`/products/${alert.product.id}`} className="line-clamp-1 text-sm font-medium hover:text-primary">
                  {alert.product.title}
                </Link>
                <div className="mt-1 flex items-center gap-2 text-xs text-muted-foreground">
                  <Badge variant="outline">{ALERT_TYPE_LABELS[alert.alert_type]}</Badge>
                  {alert.target_price != null && <span>Target: {formatCurrency(alert.target_price)}</span>}
                  <span>Current: {formatCurrency(alert.product.price)}</span>
                </div>
              </div>

              {alert.triggered_at ? (
                <Badge variant="success" className="gap-1">
                  <CheckCircle2 className="h-3 w-3" /> Triggered
                </Badge>
              ) : (
                <Button
                  variant="ghost"
                  size="sm"
                  className="gap-1.5 text-muted-foreground hover:text-destructive"
                  onClick={() => deactivate.mutate(alert.id)}
                  isLoading={deactivate.isPending}
                >
                  <BellOff className="h-4 w-4" /> Remove
                </Button>
              )}
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
