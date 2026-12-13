import { useQuery } from "@tanstack/react-query";
import { productApi } from "@/lib/api/products";
import type { ProductFilters } from "@/types/product";

export function useProductSearch(filters: ProductFilters) {
  return useQuery({
    queryKey: ["search", filters],
    queryFn: () => productApi.search(filters),
    enabled: Boolean(filters.q) || Boolean(filters.category) || Boolean(filters.platform?.length),
    placeholderData: (prev) => prev,
  });
}

export function useProduct(productId: string | undefined) {
  return useQuery({
    queryKey: ["product", productId],
    queryFn: () => productApi.getById(productId as string),
    enabled: Boolean(productId),
  });
}

export function usePriceHistory(productId: string | undefined) {
  return useQuery({
    queryKey: ["price-history", productId],
    queryFn: () => productApi.getPriceHistory(productId as string),
    enabled: Boolean(productId),
  });
}

export function useComparison(productIds: string[]) {
  return useQuery({
    queryKey: ["compare", productIds],
    queryFn: () => productApi.compare(productIds),
    enabled: productIds.length >= 2,
  });
}
