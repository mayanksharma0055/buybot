import { Link } from "react-router-dom";
import { Heart } from "lucide-react";

import { Button } from "@/components/ui/button";
import { ProductCard, ProductCardSkeleton } from "@/components/product/ProductCard";
import { useWishlist } from "@/hooks/useWishlist";

export default function WishlistPage() {
  const { data, isLoading } = useWishlist();

  return (
    <div className="container py-8">
      <h1 className="font-display text-2xl font-bold">Your Wishlist</h1>
      <p className="mt-1 text-sm text-muted-foreground">Products you've saved for later.</p>

      {isLoading && (
        <div className="mt-8 grid grid-cols-2 gap-4 sm:grid-cols-3 xl:grid-cols-4">
          {Array.from({ length: 8 }).map((_, i) => (
            <ProductCardSkeleton key={i} />
          ))}
        </div>
      )}

      {!isLoading && (!data || data.length === 0) && (
        <div className="mt-16 flex flex-col items-center gap-3 text-center">
          <Heart className="h-10 w-10 text-muted-foreground" />
          <p className="font-medium">Your wishlist is empty</p>
          <p className="max-w-sm text-sm text-muted-foreground">
            Tap the heart icon on any product to save it here.
          </p>
          <Button asChild>
            <Link to="/search">Browse products</Link>
          </Button>
        </div>
      )}

      {!isLoading && data && data.length > 0 && (
        <div className="mt-8 grid grid-cols-2 gap-4 sm:grid-cols-3 xl:grid-cols-4">
          {data.map((item) => (
            <ProductCard key={item.id} product={item.product} />
          ))}
        </div>
      )}
    </div>
  );
}
