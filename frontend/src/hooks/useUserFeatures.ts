import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { assistantApi, dashboardApi, historyApi, priceAlertApi } from "@/lib/api/user-features";
import { useAuthStore } from "@/store/auth-store";
import type { AlertType, ChatMessage } from "@/types/misc";

export function usePriceAlerts() {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  return useQuery({
    queryKey: ["price-alerts"],
    queryFn: priceAlertApi.list,
    enabled: isAuthenticated,
  });
}

export function useCreatePriceAlert() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ productId, alertType, targetPrice }: { productId: string; alertType: AlertType; targetPrice?: number }) =>
      priceAlertApi.create(productId, alertType, targetPrice),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["price-alerts"] }),
  });
}

export function useDeactivatePriceAlert() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (alertId: string) => priceAlertApi.deactivate(alertId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["price-alerts"] }),
  });
}

export function useSearchHistory(limit = 20) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  return useQuery({
    queryKey: ["search-history", limit],
    queryFn: () => historyApi.searchHistory(limit),
    enabled: isAuthenticated,
  });
}

export function useViewedProducts(limit = 20) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  return useQuery({
    queryKey: ["viewed-products", limit],
    queryFn: () => historyApi.viewedProducts(limit),
    enabled: isAuthenticated,
  });
}

export function useDashboard() {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  return useQuery({
    queryKey: ["dashboard"],
    queryFn: dashboardApi.get,
    enabled: isAuthenticated,
  });
}

/** Drives the AI shopping assistant chat widget's local conversation state. */
export function useAssistantChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [conversationId, setConversationId] = useState<string | undefined>(undefined);

  const mutation = useMutation({
    mutationFn: (message: string) => assistantApi.chat(message, conversationId),
    onMutate: (message: string) => {
      setMessages((prev) => [
        ...prev,
        { id: crypto.randomUUID(), role: "user", content: message, timestamp: new Date().toISOString() },
      ]);
    },
    onSuccess: (response) => {
      setConversationId(response.conversation_id);
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: response.reply,
          products: response.recommended_products,
          timestamp: new Date().toISOString(),
        },
      ]);
    },
    onError: () => {
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: "Sorry, I hit a snag finding recommendations. Please try asking again in a moment.",
          timestamp: new Date().toISOString(),
        },
      ]);
    },
  });

  return {
    messages,
    sendMessage: (message: string) => mutation.mutate(message),
    isSending: mutation.isPending,
  };
}
