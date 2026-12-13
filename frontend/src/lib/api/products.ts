import { apiClient } from "@/lib/api-client";
import type { ComparisonResult, PaginatedResponse, Product, ProductFilters } from "@/types/product";

function toSearchParams(filters: ProductFilters): URLSearchParams {
  const params = new URLSearchParams();
  if (filters.q) params.set("q", filters.q);
  if (filters.min_price != null) params.set("min_price", String(filters.min_price));
  if (filters.max_price != null) params.set("max_price", String(filters.max_price));
  if (filters.brand?.length) filters.brand.forEach((b) => params.append("brand", b));
  if (filters.category) params.set("category", filters.category);
  if (filters.min_rating != null) params.set("min_rating", String(filters.min_rating));
  if (filters.min_discount != null) params.set("min_discount", String(filters.min_discount));
  if (filters.color) params.set("color", filters.color);
  if (filters.size) params.set("size", filters.size);
  if (filters.platform?.length) filters.platform.forEach((p) => params.append("platform", p));
  if (filters.in_stock_only) params.set("in_stock_only", "true");
  if (filters.free_delivery_only) params.set("free_delivery_only", "true");
  if (filters.sort_by) params.set("sort_by", filters.sort_by);
  params.set("page", String(filters.page ?? 1));
  params.set("page_size", String(filters.page_size ?? 20));
  return params;
}

export const productApi = {
  search: (filters: ProductFilters) =>
    apiClient
      .get<PaginatedResponse<Product>>(`/search?${toSearchParams(filters).toString()}`)
      .then((r) => r.data),

  getById: (id: string) => apiClient.get<Product>(`/products/${id}`).then((r) => r.data),

  getPriceHistory: (id: string) =>
    apiClient
      .get<{ price: number; recorded_at: string }[]>(`/products/${id}/price-history`)
      .then((r) => r.data),

  compare: (productIds: string[]) =>
    apiClient.post<ComparisonResult>("/compare", { product_ids: productIds }).then((r) => r.data),
};
