import { apiClient } from "@/lib/api-client";
import type { AlertType, ChatResponse, DashboardData, PriceAlert, SearchHistoryEntry, ViewedProduct, WishlistItem } from "@/types/misc";

export const wishlistApi = {
  list: () => apiClient.get<WishlistItem[]>("/wishlist").then((r) => r.data),
  add: (product_id: string) =>
    apiClient.post<WishlistItem>("/wishlist", { product_id }).then((r) => r.data),
  remove: (productId: string) =>
    apiClient.delete<{ message: string }>(`/wishlist/${productId}`).then((r) => r.data),
};

export const priceAlertApi = {
  list: () => apiClient.get<PriceAlert[]>("/price-alerts").then((r) => r.data),
  create: (product_id: string, alert_type: AlertType, target_price?: number) =>
    apiClient
      .post<PriceAlert>("/price-alerts", { product_id, alert_type, target_price })
      .then((r) => r.data),
  deactivate: (alertId: string) =>
    apiClient.delete<{ message: string }>(`/price-alerts/${alertId}`).then((r) => r.data),
};

export const historyApi = {
  searchHistory: (limit = 20) =>
    apiClient.get<SearchHistoryEntry[]>(`/history/search?limit=${limit}`).then((r) => r.data),
  clearSearchHistory: () =>
    apiClient.delete<{ message: string }>("/history/search").then((r) => r.data),
  viewedProducts: (limit = 20) =>
    apiClient.get<ViewedProduct[]>(`/history/viewed?limit=${limit}`).then((r) => r.data),
  recordView: (productId: string) =>
    apiClient.post<ViewedProduct>(`/history/viewed/${productId}`).then((r) => r.data),
};

export const dashboardApi = {
  get: () => apiClient.get<DashboardData>("/dashboard").then((r) => r.data),
};

export const assistantApi = {
  chat: (message: string, conversationId?: string) =>
    apiClient
      .post<ChatResponse>("/assistant/chat", { message, conversation_id: conversationId })
      .then((r) => r.data),
};
