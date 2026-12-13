export type Platform =
  | "amazon"
  | "flipkart"
  | "myntra"
  | "ajio"
  | "croma"
  | "reliance_digital"
  | "nykaa"
  | "meesho";

export type AvailabilityStatus =
  | "in_stock"
  | "out_of_stock"
  | "limited_stock"
  | "preorder"
  | "unknown";

export type SortOption =
  | "price_low_to_high"
  | "price_high_to_low"
  | "rating"
  | "popularity"
  | "newest"
  | "relevance";

export interface Product {
  id: string;
  title: string;
  description?: string | null;
  brand?: string | null;
  category?: string | null;
  subcategory?: string | null;
  price: number;
  original_price?: number | null;
  discount_percent?: number | null;
  currency: string;
  rating?: number | null;
  review_count?: number | null;
  seller?: string | null;
  availability: AvailabilityStatus;
  delivery_date?: string | null;
  is_free_delivery: boolean;
  has_prime_or_plus: boolean;
  platform: Platform;
  image_url?: string | null;
  product_url: string;
  specifications?: Record<string, string> | null;
  color?: string | null;
  size?: string | null;
  popularity_score: number;
  created_at: string;
}

export interface ProductFilters {
  q?: string;
  min_price?: number;
  max_price?: number;
  brand?: string[];
  category?: string;
  min_rating?: number;
  min_discount?: number;
  color?: string;
  size?: string;
  platform?: Platform[];
  in_stock_only?: boolean;
  free_delivery_only?: boolean;
  sort_by?: SortOption;
  page?: number;
  page_size?: number;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ComparisonResult {
  products: Product[];
  best_value_id: string | null;
  lowest_price_id: string | null;
  highest_rating_id: string | null;
}

export const PLATFORM_LABELS: Record<Platform, string> = {
  amazon: "Amazon",
  flipkart: "Flipkart",
  myntra: "Myntra",
  ajio: "Ajio",
  croma: "Croma",
  reliance_digital: "Reliance Digital",
  nykaa: "Nykaa",
  meesho: "Meesho",
};
