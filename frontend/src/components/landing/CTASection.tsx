import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useAuthStore } from "@/store/auth-store";

export function CTASection() {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);

  return (
    <section className="container pb-24">
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-primary to-secondary px-8 py-16 text-center text-white sm:px-16">
        <div className="pointer-events-none absolute -right-16 -top-16 h-64 w-64 rounded-full bg-white/10 blur-2xl" />
        <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">Ready to find your best deal?</h2>
        <p className="mx-auto mt-3 max-w-lg text-white/90">
          {isAuthenticated
            ? "Jump into your dashboard to pick up where you left off."
            : "Create a free account to save searches, track prices, and build your wishlist."}
        </p>
        <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
          <Button size="lg" variant="secondary" className="bg-white text-foreground hover:bg-white/90" asChild>
            <Link to="/search">
              Start searching <ArrowRight className="h-4 w-4" />
            </Link>
          </Button>
          {!isAuthenticated && (
            <Button size="lg" variant="outline" className="border-white/40 bg-transparent text-white hover:bg-white/10" asChild>
              <Link to="/signup">Create free account</Link>
            </Button>
          )}
        </div>
      </div>
    </section>
  );
}
