import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { Product } from "@/types/product";

const MAX_COMPARE_ITEMS = 4;

interface CompareState {
  items: Product[];
  addItem: (product: Product) => void;
  removeItem: (productId: string) => void;
  clear: () => void;
  isInCompare: (productId: string) => boolean;
  isFull: boolean;
}

export const useCompareStore = create<CompareState>()(
  persist(
    (set, get) => ({
      items: [],
      isFull: false,
      addItem: (product) => {
        const { items } = get();
        if (items.length >= MAX_COMPARE_ITEMS) return;
        if (items.some((p) => p.id === product.id)) return;
        const nextItems = [...items, product];
        set({ items: nextItems, isFull: nextItems.length >= MAX_COMPARE_ITEMS });
      },
      removeItem: (productId) => {
        const nextItems = get().items.filter((p) => p.id !== productId);
        set({ items: nextItems, isFull: nextItems.length >= MAX_COMPARE_ITEMS });
      },
      clear: () => set({ items: [], isFull: false }),
      isInCompare: (productId) => get().items.some((p) => p.id === productId),
    }),
    { name: "buybot-compare" }
  )
);
