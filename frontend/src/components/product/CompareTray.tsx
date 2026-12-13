import { Link } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useCompareStore } from "@/store/compare-store";

export function CompareTray() {
  const { items, removeItem, clear } = useCompareStore();

  return (
    <AnimatePresence>
      {items.length > 0 && (
        <motion.div
          initial={{ y: 100, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          exit={{ y: 100, opacity: 0 }}
          className="fixed bottom-0 left-0 right-0 z-40 border-t border-border bg-card/95 backdrop-blur-lg"
        >
          <div className="container flex flex-wrap items-center gap-3 py-3">
            <span className="text-sm font-medium">Compare ({items.length}/4)</span>
            <div className="flex flex-1 flex-wrap gap-2">
              {items.map((item) => (
                <span
                  key={item.id}
                  className="flex items-center gap-1.5 rounded-full bg-muted px-3 py-1 text-xs"
                >
                  {item.title.length > 30 ? `${item.title.slice(0, 30)}…` : item.title}
                  <button onClick={() => removeItem(item.id)} aria-label="Remove from compare">
                    <X className="h-3 w-3" />
                  </button>
                </span>
              ))}
            </div>
            <Button variant="ghost" size="sm" onClick={clear}>
              Clear
            </Button>
            <Button size="sm" disabled={items.length < 2} asChild>
              <Link to="/compare">Compare now</Link>
            </Button>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
