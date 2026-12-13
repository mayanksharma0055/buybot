import { useState } from "react";
import { Bell } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger, DialogClose } from "@/components/ui/dialog";
import { Input, Label } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/form-primitives";
import { useCreatePriceAlert } from "@/hooks/useUserFeatures";
import { useAuthStore } from "@/store/auth-store";
import { useToast } from "@/hooks/useToast";
import type { AlertType } from "@/types/misc";

const ALERT_LABELS: Record<AlertType, string> = {
  price_drop: "Notify when price drops below…",
  back_in_stock: "Notify when back in stock",
  discount_increase: "Notify when discount increases past…",
};

export function PriceAlertDialog({ productId, currentPrice }: { productId: string; currentPrice: number }) {
  const [open, setOpen] = useState(false);
  const [alertType, setAlertType] = useState<AlertType>("price_drop");
  const [targetPrice, setTargetPrice] = useState(String(Math.round(currentPrice * 0.9)));
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  const { success, toast } = useToast();
  const createAlert = useCreatePriceAlert();

  function handleSubmit() {
    if (!isAuthenticated) {
      toast("Log in required", "Create a free account to set up price alerts.");
      return;
    }
    createAlert.mutate(
      {
        productId,
        alertType,
        targetPrice: alertType === "back_in_stock" ? undefined : Number(targetPrice),
      },
      {
        onSuccess: () => {
          success("Price alert created", "We'll email you as soon as it triggers.");
          setOpen(false);
        },
      }
    );
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="outline" className="gap-2">
          <Bell className="h-4 w-4" /> Track price
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Set a price alert</DialogTitle>
          <DialogDescription>We'll email you the moment your condition is met.</DialogDescription>
        </DialogHeader>

        <div className="space-y-4">
          <div className="space-y-1.5">
            <Label>Alert type</Label>
            <Select value={alertType} onValueChange={(v) => setAlertType(v as AlertType)}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                {(Object.keys(ALERT_LABELS) as AlertType[]).map((type) => (
                  <SelectItem key={type} value={type}>
                    {ALERT_LABELS[type]}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          {alertType !== "back_in_stock" && (
            <div className="space-y-1.5">
              <Label>{alertType === "price_drop" ? "Target price (₹)" : "Target discount (%)"}</Label>
              <Input
                type="number"
                value={targetPrice}
                onChange={(e) => setTargetPrice(e.target.value)}
                min={0}
              />
            </div>
          )}

          <div className="flex justify-end gap-2 pt-2">
            <DialogClose asChild>
              <Button variant="ghost">Cancel</Button>
            </DialogClose>
            <Button onClick={handleSubmit} isLoading={createAlert.isPending}>
              Create alert
            </Button>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}
