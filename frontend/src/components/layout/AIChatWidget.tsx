import { useEffect, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Bot, Send, Sparkles, X } from "lucide-react";
import { Link } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { useAssistantChat } from "@/hooks/useUserFeatures";
import { formatCurrency, cn } from "@/lib/utils";

const SUGGESTIONS = [
  "Best gaming laptop under ₹80,000",
  "Best protein powder under ₹2,500",
  "Best running shoes for gym",
  "Best phone under ₹30k",
];

export function AIChatWidget() {
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
  const { messages, sendMessage, isSending } = useAssistantChat();
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, isSending]);

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const trimmed = input.trim();
    if (!trimmed || isSending) return;
    sendMessage(trimmed);
    setInput("");
  }

  return (
    <>
      <div className="fixed bottom-5 right-5 z-50">
        <AnimatePresence>
          {open && (
            <motion.div
              initial={{ opacity: 0, y: 20, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 20, scale: 0.95 }}
              transition={{ duration: 0.2 }}
              className="glass mb-3 flex h-[32rem] w-[22rem] flex-col overflow-hidden rounded-2xl shadow-2xl sm:w-96"
            >
              <div className="flex items-center gap-2 border-b border-border/60 bg-gradient-to-r from-primary to-secondary px-4 py-3 text-white">
                <Sparkles className="h-4 w-4" />
                <div className="flex-1">
                  <p className="text-sm font-semibold">BuyBot Assistant</p>
                  <p className="text-xs text-white/80">Ask for a recommendation</p>
                </div>
                <button onClick={() => setOpen(false)} aria-label="Close chat">
                  <X className="h-4 w-4" />
                </button>
              </div>

              <div ref={scrollRef} className="flex-1 space-y-4 overflow-y-auto px-4 py-4">
                {messages.length === 0 && (
                  <div className="space-y-3">
                    <p className="text-sm text-muted-foreground">
                      Hi! Tell me what you're shopping for and your budget — I'll compare options across
                      every platform BuyBot tracks.
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {SUGGESTIONS.map((s) => (
                        <button
                          key={s}
                          onClick={() => sendMessage(s)}
                          className="rounded-full border border-border px-3 py-1.5 text-xs transition-colors hover:bg-accent"
                        >
                          {s}
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                {messages.map((m) => (
                  <div key={m.id} className={cn("flex", m.role === "user" ? "justify-end" : "justify-start")}>
                    <div
                      className={cn(
                        "max-w-[85%] rounded-2xl px-3.5 py-2.5 text-sm",
                        m.role === "user"
                          ? "rounded-br-sm bg-primary text-primary-foreground"
                          : "rounded-bl-sm bg-muted text-foreground"
                      )}
                    >
                      <p>{m.content}</p>
                      {m.products && m.products.length > 0 && (
                        <div className="mt-3 space-y-2">
                          {m.products.slice(0, 3).map((p) => (
                            <Link
                              key={p.id}
                              to={`/products/${p.id}`}
                              className="flex items-center gap-2 rounded-lg border border-border/60 bg-card p-2 transition-colors hover:border-primary"
                            >
                              <img
                                src={p.image_url ?? "/placeholder-product.svg"}
                                alt={p.title}
                                className="h-10 w-10 shrink-0 rounded object-cover"
                              />
                              <div className="min-w-0 flex-1">
                                <p className="truncate text-xs font-medium">{p.title}</p>
                                <p className="font-mono text-xs text-primary">{formatCurrency(p.price)}</p>
                              </div>
                            </Link>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                ))}

                {isSending && (
                  <div className="flex justify-start">
                    <div className="flex items-center gap-1 rounded-2xl rounded-bl-sm bg-muted px-4 py-3">
                      {[0, 1, 2].map((i) => (
                        <span
                          key={i}
                          className="h-1.5 w-1.5 animate-bounce rounded-full bg-muted-foreground"
                          style={{ animationDelay: `${i * 0.15}s` }}
                        />
                      ))}
                    </div>
                  </div>
                )}
              </div>

              <form onSubmit={handleSubmit} className="flex items-center gap-2 border-t border-border/60 p-3">
                <input
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder="Ask BuyBot anything…"
                  className="h-10 flex-1 rounded-full border border-input bg-surface-raised px-4 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                />
                <Button type="submit" size="icon" className="rounded-full" isLoading={isSending} disabled={!input.trim()}>
                  <Send className="h-4 w-4" />
                </Button>
              </form>
            </motion.div>
          )}
        </AnimatePresence>

        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => setOpen((v) => !v)}
          aria-label="Open AI shopping assistant"
          className="flex h-14 w-14 items-center justify-center rounded-full bg-gradient-to-br from-primary to-secondary text-white shadow-xl"
        >
          {open ? <X className="h-6 w-6" /> : <Bot className="h-6 w-6" />}
        </motion.button>
      </div>
    </>
  );
}
