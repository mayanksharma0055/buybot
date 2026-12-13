import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { SlidersHorizontal, Search as SearchIcon } from "lucide-react";

import { FilterSidebar } from "@/components/product/FilterSidebar";
import { ProductCard, ProductCardSkeleton } from "@/components/product/ProductCard";
import { CompareTray } from "@/components/product/CompareTray";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogTitle } from "@/components/ui/dialog";
import { useProductSearch } from "@/hooks/useProducts";
import { useDebounce } from "@/hooks/useDebounce";
import type { ProductFilters } from "@/types/product";

export default function SearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [filters, setFilters] = useState<ProductFilters>({
    q: searchParams.get("q") ?? undefined,
    page: 1,
    page_size: 20,
    sort_by: "relevance",
  });
  const [mobileFiltersOpen, setMobileFiltersOpen] = useState(false);

  const debouncedFilters = useDebounce(filters, 300);
  const { data, isLoading, isFetching, isError } = useProductSearch(debouncedFilters);

  useEffect(() => {
    const q = searchParams.get("q");
    if (q && q !== filters.q) {
      setFilters((f) => ({ ...f, q, page: 1 }));
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchParams]);

  function handleFiltersChange(next: ProductFilters) {
    setFilters(next);
    if (next.q) setSearchParams({ q: next.q });
  }

  const totalPages = data?.total_pages ?? 1;
  const showSkeletons = isLoading || (isFetching && !data);

  return (
    <div className="container py-8">
      <div className="mb-6 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="font-display text-2xl font-bold">
            {filters.q ? `Results for "${filters.q}"` : "Browse products"}
          </h1>
          {data && <p className="text-sm text-muted-foreground">{data.total} products found across every platform</p>}
        </div>
        <Button variant="outline" className="gap-2 lg:hidden" onClick={() => setMobileFiltersOpen(true)}>
          <SlidersHorizontal className="h-4 w-4" /> Filters
        </Button>
      </div>

      <div className="flex flex-col gap-8 lg:flex-row">
        <div className="hidden lg:block">
          <FilterSidebar filters={filters} onChange={handleFiltersChange} />
        </div>

        <Dialog open={mobileFiltersOpen} onOpenChange={setMobileFiltersOpen}>
          <DialogContent className="max-h-[85vh] max-w-sm overflow-y-auto">
            <DialogTitle className="mb-4">Filters</DialogTitle>
            <FilterSidebar filters={filters} onChange={handleFiltersChange} />
          </DialogContent>
        </Dialog>

        <div className="flex-1">
          {isError && (
            <div className="rounded-lg border border-destructive/40 bg-destructive/5 p-6 text-center text-sm text-destructive">
              Something went wrong loading results. Please try again.
            </div>
          )}

          {!isError && !filters.q && !filters.category && !filters.platform?.length && !showSkeletons && (
            <div className="flex flex-col items-center gap-3 rounded-lg border border-dashed border-border py-20 text-center">
              <SearchIcon className="h-8 w-8 text-muted-foreground" />
              <p className="font-medium">Search for something to get started</p>
              <p className="max-w-sm text-sm text-muted-foreground">
                Try "wireless earbuds", "running shoes", or ask the BuyBot assistant in the corner.
              </p>
            </div>
          )}

          {showSkeletons && (
            <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 xl:grid-cols-4">
              {Array.from({ length: 12 }).map((_, i) => (
                <ProductCardSkeleton key={i} />
              ))}
            </div>
          )}

          {!showSkeletons && data && data.items.length === 0 && (
            <div className="flex flex-col items-center gap-2 rounded-lg border border-dashed border-border py-20 text-center">
              <p className="font-medium">No products matched your filters</p>
              <p className="text-sm text-muted-foreground">Try widening your budget or clearing a filter.</p>
            </div>
          )}

          {!showSkeletons && data && data.items.length > 0 && (
            <>
              <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 xl:grid-cols-4">
                {data.items.map((product) => (
                  <ProductCard key={product.id} product={product} />
                ))}
              </div>

              {totalPages > 1 && (
                <div className="mt-8 flex items-center justify-center gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={(filters.page ?? 1) <= 1}
                    onClick={() => setFilters((f) => ({ ...f, page: (f.page ?? 1) - 1 }))}
                  >
                    Previous
                  </Button>
                  <span className="text-sm text-muted-foreground">
                    Page {filters.page ?? 1} of {totalPages}
                  </span>
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={(filters.page ?? 1) >= totalPages}
                    onClick={() => setFilters((f) => ({ ...f, page: (f.page ?? 1) + 1 }))}
                  >
                    Next
                  </Button>
                </div>
              )}
            </>
          )}
        </div>
      </div>

      <CompareTray />
    </div>
  );
}
