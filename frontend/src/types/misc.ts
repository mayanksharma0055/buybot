import type { Product } from "./product";

export interface WishlistItem {
  id: string;
  product: Product;
  added_at: string;
}

export type AlertType = "price_drop" | "back_in_stock" | "discount_increase";

export interface PriceAlert {
  id: string;
  product: Pick<Product, "id" | "title" | "price" | "image_url" | "platform" | "rating">;
  alert_type: AlertType;
  target_price?: number | null;
  is_active: boolean;
  triggered_at?: string | null;
  created_at: string;
}

export interface SearchHistoryEntry {
  id: string;
  query: string;
  result_count: number;
  searched_at: string;
}

export interface ViewedProduct {
  id: string;
  product: Product;
  viewed_at: string;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  products?: Product[];
  timestamp: string;
}

export interface ChatResponse {
  reply: string;
  conversation_id: string;
  recommended_products: Product[];
}

export interface DashboardData {
  total_searches: number;
  total_wishlist_items: number;
  total_price_alerts: number;
  recent_searches: SearchHistoryEntry[];
  recent_wishlist: WishlistItem[];
  favorite_brands: string[];
  active_price_alerts: PriceAlert[];
}
