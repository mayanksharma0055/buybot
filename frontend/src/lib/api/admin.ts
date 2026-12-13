import { apiClient } from "@/lib/api-client";
import type { PaginatedResponse } from "@/types/product";

export interface AdminUser {
  id: string;
  full_name: string;
  email: string;
  is_active: boolean;
  is_admin: boolean;
  created_at: string;
  last_login_at: string | null;
}

export interface SearchAnalyticsPoint {
  date: string;
  search_count: number;
}

export interface PopularProductEntry {
  product_id: string;
  title: string;
  platform: string;
  view_count: number;
  wishlist_count: number;
}

export interface SystemStatus {
  database_status: string;
  redis_status: string;
  celery_status: string;
  active_scrapers: string[];
  total_products_cached: number;
  last_scrape_run_at: string | null;
}

export interface AdminDashboard {
  total_users: number;
  total_active_users: number;
  total_products: number;
  total_searches_today: number;
  searches_last_7_days: SearchAnalyticsPoint[];
  top_products: PopularProductEntry[];
  system_status: SystemStatus;
}

export interface LogEntry {
  id: string;
  level: string;
  message: string;
  source: string;
  created_at: string;
}

export const adminApi = {
  dashboard: () => apiClient.get<AdminDashboard>("/admin/dashboard").then((r) => r.data),
  systemStatus: () => apiClient.get<SystemStatus>("/admin/system-status").then((r) => r.data),
  listUsers: (page = 1, pageSize = 20) =>
    apiClient
      .get<PaginatedResponse<AdminUser>>(`/admin/users?page=${page}&page_size=${pageSize}`)
      .then((r) => r.data),
  updateUser: (userId: string, data: { is_active?: boolean; is_admin?: boolean }) =>
    apiClient.patch<AdminUser>(`/admin/users/${userId}`, data).then((r) => r.data),
  logs: (limit = 100, level?: string) =>
    apiClient
      .get<LogEntry[]>(`/admin/logs?limit=${limit}${level ? `&level=${level}` : ""}`)
      .then((r) => r.data),
};
