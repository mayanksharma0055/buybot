import { motion } from "framer-motion";
import { Bell, Bot, Scale, Search, Sparkles, TrendingDown } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";

const FEATURES = [
  {
    icon: Search,
    title: "Universal search",
    description: "One query fans out across Amazon, Flipkart, Myntra, Ajio, Croma, and more — instantly.",
  },
  {
    icon: Bot,
    title: "AI shopping assistant",
    description: "Ask in plain English — \"best gaming laptop under ₹80,000\" — and get grounded picks.",
  },
  {
    icon: Scale,
    title: "Side-by-side compare",
    description: "Stack up to 4 products and see the best value, lowest price, and top rating highlighted.",
  },
  {
    icon: TrendingDown,
    title: "Price history & tracking",
    description: "Watch price trends over time and get notified the moment your target price hits.",
  },
  {
    icon: Bell,
    title: "Smart alerts",
    description: "Subscribe to price drops, restocks, or bigger discounts — we'll email you the moment it happens.",
  },
  {
    icon: Sparkles,
    title: "Personalized recommendations",
    description: "Ranked by budget fit, rating, popularity, and delivery speed — not just the lowest price.",
  },
];

export function FeatureGrid() {
  return (
    <section className="container py-20">
      <div className="mx-auto max-w-2xl text-center">
        <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">Everything you need to shop smarter</h2>
        <p className="mt-3 text-muted-foreground">
          BuyBot does the comparison work so you can just decide.
        </p>
      </div>

      <div className="mt-12 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {FEATURES.map((feature, i) => (
          <motion.div
            key={feature.title}
            initial={{ opacity: 0, y: 16 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-60px" }}
            transition={{ delay: i * 0.05 }}
          >
            <Card className="h-full transition-shadow hover:shadow-md">
              <CardContent className="pt-6">
                <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-lg bg-primary/10 text-primary">
                  <feature.icon className="h-5 w-5" />
                </div>
                <h3 className="font-display text-lg font-semibold">{feature.title}</h3>
                <p className="mt-2 text-sm text-muted-foreground">{feature.description}</p>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </div>
    </section>
  );
}
