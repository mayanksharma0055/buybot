import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { adminApi } from "@/lib/api/admin";

export function useAdminDashboard() {
  return useQuery({ queryKey: ["admin-dashboard"], queryFn: adminApi.dashboard });
}

export function useAdminUsers(page = 1, pageSize = 20) {
  return useQuery({
    queryKey: ["admin-users", page, pageSize],
    queryFn: () => adminApi.listUsers(page, pageSize),
    placeholderData: (prev) => prev,
  });
}

export function useUpdateAdminUser() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ userId, data }: { userId: string; data: { is_active?: boolean; is_admin?: boolean } }) =>
      adminApi.updateUser(userId, data),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-users"] }),
  });
}

export function useAdminLogs(limit = 100, level?: string) {
  return useQuery({
    queryKey: ["admin-logs", limit, level],
    queryFn: () => adminApi.logs(limit, level),
  });
}
