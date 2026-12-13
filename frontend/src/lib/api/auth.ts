import { apiClient } from "@/lib/api-client";
import type { LoginPayload, SignupPayload, TokenResponse, User } from "@/types/user";

export interface UpdateProfilePayload {
  full_name?: string;
  phone_number?: string;
  avatar_url?: string;
  default_budget?: number;
}

export const authApi = {
  signup: (payload: SignupPayload) =>
    apiClient.post<TokenResponse>("/auth/signup", payload).then((r) => r.data),

  login: (payload: LoginPayload) =>
    apiClient.post<TokenResponse>("/auth/login", payload).then((r) => r.data),

  me: () => apiClient.get<User>("/auth/me").then((r) => r.data),

  updateProfile: (payload: UpdateProfilePayload) =>
    apiClient.patch<User>("/auth/me", payload).then((r) => r.data),

  forgotPassword: (email: string) =>
    apiClient.post<{ message: string }>("/auth/forgot-password", { email }).then((r) => r.data),

  resetPassword: (token: string, new_password: string) =>
    apiClient.post<{ message: string }>("/auth/reset-password", { token, new_password }).then((r) => r.data),

  changePassword: (current_password: string, new_password: string) =>
    apiClient
      .post<{ message: string }>("/auth/change-password", { current_password, new_password })
      .then((r) => r.data),
};
