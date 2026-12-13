import { type ReactNode } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { ShieldCheck, Sparkles, TrendingDown } from "lucide-react";
import { Logo } from "@/components/layout/Logo";

const PERKS = [
  { icon: Sparkles, text: "AI-picked recommendations tailored to your budget" },
  { icon: TrendingDown, text: "Track prices and get notified the moment they drop" },
  { icon: ShieldCheck, text: "One account, every platform — no repeated sign-ups" },
];

export function AuthLayout({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  return (
    <div className="grid min-h-[calc(100vh-4rem)] grid-cols-1 lg:grid-cols-2">
      <div className="flex flex-col justify-center px-6 py-12 sm:px-12 lg:px-20">
        <div className="mx-auto w-full max-w-sm">
          <Link to="/" className="mb-8 inline-block lg:hidden">
            <Logo />
          </Link>
          <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}>
            <h1 className="font-display text-2xl font-bold tracking-tight">{title}</h1>
            <p className="mt-1.5 text-sm text-muted-foreground">{subtitle}</p>
            <div className="mt-8">{children}</div>
          </motion.div>
        </div>
      </div>

      <div className="relative hidden overflow-hidden bg-gradient-to-br from-primary to-secondary p-12 text-white lg:flex lg:flex-col lg:justify-between">
        <div className="pointer-events-none absolute -right-20 -top-20 h-80 w-80 rounded-full bg-white/10 blur-3xl" />
        <Logo className="text-white [&_span]:text-white" />
        <div className="space-y-6">
          {PERKS.map((perk) => (
            <div key={perk.text} className="flex items-start gap-3">
              <div className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-white/15">
                <perk.icon className="h-4 w-4" />
              </div>
              <p className="text-sm text-white/90">{perk.text}</p>
            </div>
          ))}
        </div>
        <p className="text-xs text-white/70">
          "BuyBot saved me 40 minutes of tab-switching for one laptop purchase." — an actual shopper, probably.
        </p>
      </div>
    </div>
  );
}
