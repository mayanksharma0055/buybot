import { PLATFORM_LABELS, type Platform, type ProductFilters, type SortOption } from "@/types/product";
import { Checkbox } from "@/components/ui/form-primitives";
import { Slider } from "@/components/ui/form-primitives";
import { Label } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/form-primitives";
import { formatCurrency } from "@/lib/utils";
import { RotateCcw } from "lucide-react";

const SORT_OPTIONS: { value: SortOption; label: string }[] = [
  { value: "relevance", label: "Relevance" },
  { value: "price_low_to_high", label: "Price: Low to High" },
  { value: "price_high_to_low", label: "Price: High to Low" },
  { value: "rating", label: "Highest Rated" },
  { value: "popularity", label: "Most Popular" },
  { value: "newest", label: "Newest" },
];

const RATING_OPTIONS = [4, 3, 2];
const DISCOUNT_OPTIONS = [50, 30, 10];
const MAX_BUDGET = 200000;

interface FilterSidebarProps {
  filters: ProductFilters;
  onChange: (filters: ProductFilters) => void;
}

export function FilterSidebar({ filters, onChange }: FilterSidebarProps) {
  function update<K extends keyof ProductFilters>(key: K, value: ProductFilters[K]) {
    onChange({ ...filters, [key]: value, page: 1 });
  }

  function togglePlatform(platform: Platform) {
    const current = filters.platform ?? [];
    const next = current.includes(platform) ? current.filter((p) => p !== platform) : [...current, platform];
    update("platform", next.length ? next : undefined);
  }

  function resetFilters() {
    onChange({ q: filters.q, page: 1, page_size: filters.page_size, sort_by: "relevance" });
  }

  return (
    <aside className="w-full shrink-0 space-y-6 lg:w-64">
      <div className="flex items-center justify-between">
        <h2 className="font-display text-base font-semibold">Filters</h2>
        <Button variant="ghost" size="sm" onClick={resetFilters} className="h-7 gap-1 px-2 text-xs">
          <RotateCcw className="h-3 w-3" /> Reset
        </Button>
      </div>

      <div className="space-y-2">
        <Label>Sort by</Label>
        <Select value={filters.sort_by ?? "relevance"} onValueChange={(v) => update("sort_by", v as SortOption)}>
          <SelectTrigger>
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {SORT_OPTIONS.map((opt) => (
              <SelectItem key={opt.value} value={opt.value}>
                {opt.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div className="space-y-3 border-t border-border pt-5">
        <div className="flex items-center justify-between">
          <Label>Budget</Label>
          <span className="font-mono text-xs text-muted-foreground">
            {formatCurrency(filters.max_price ?? MAX_BUDGET)}
          </span>
        </div>
        <Slider
          min={0}
          max={MAX_BUDGET}
          step={1000}
          value={[filters.max_price ?? MAX_BUDGET]}
          onValueChange={([value]) => update("max_price", value === MAX_BUDGET ? undefined : value)}
        />
      </div>

      <div className="space-y-2 border-t border-border pt-5">
        <Label>Minimum rating</Label>
        <div className="space-y-1.5">
          {RATING_OPTIONS.map((rating) => (
            <label key={rating} className="flex cursor-pointer items-center gap-2 text-sm">
              <Checkbox
                checked={filters.min_rating === rating}
                onCheckedChange={(checked) => update("min_rating", checked ? rating : undefined)}
              />
              {rating}★ &amp; up
            </label>
          ))}
        </div>
      </div>

      <div className="space-y-2 border-t border-border pt-5">
        <Label>Minimum discount</Label>
        <div className="space-y-1.5">
          {DISCOUNT_OPTIONS.map((discount) => (
            <label key={discount} className="flex cursor-pointer items-center gap-2 text-sm">
              <Checkbox
                checked={filters.min_discount === discount}
                onCheckedChange={(checked) => update("min_discount", checked ? discount : undefined)}
              />
              {discount}% or more
            </label>
          ))}
        </div>
      </div>

      <div className="space-y-2 border-t border-border pt-5">
        <Label>Platform</Label>
        <div className="space-y-1.5">
          {(Object.keys(PLATFORM_LABELS) as Platform[]).map((platform) => (
            <label key={platform} className="flex cursor-pointer items-center gap-2 text-sm">
              <Checkbox
                checked={(filters.platform ?? []).includes(platform)}
                onCheckedChange={() => togglePlatform(platform)}
              />
              {PLATFORM_LABELS[platform]}
            </label>
          ))}
        </div>
      </div>

      <div className="space-y-2 border-t border-border pt-5">
        <label className="flex cursor-pointer items-center gap-2 text-sm">
          <Checkbox
            checked={Boolean(filters.in_stock_only)}
            onCheckedChange={(checked) => update("in_stock_only", Boolean(checked))}
          />
          In stock only
        </label>
        <label className="flex cursor-pointer items-center gap-2 text-sm">
          <Checkbox
            checked={Boolean(filters.free_delivery_only)}
            onCheckedChange={(checked) => update("free_delivery_only", Boolean(checked))}
          />
          Free delivery only
        </label>
      </div>
    </aside>
  );
}
