import { PLATFORM_LABELS, type Platform } from "@/types/product";

const PLATFORMS = Object.keys(PLATFORM_LABELS) as Platform[];

// Duplicate the list so the CSS marquee (-50% translate) loops seamlessly.
const LOOPED = [...PLATFORMS, ...PLATFORMS];

export function PlatformTicker() {
  return (
    <div className="relative overflow-hidden border-y border-border/60 bg-surface py-4">
      <div className="pointer-events-none absolute inset-y-0 left-0 z-10 w-24 bg-gradient-to-r from-surface to-transparent" />
      <div className="pointer-events-none absolute inset-y-0 right-0 z-10 w-24 bg-gradient-to-l from-surface to-transparent" />

      <div className="flex w-max animate-ticker-scroll gap-3">
        {LOOPED.map((platform, i) => (
          <div
            key={`${platform}-${i}`}
            className="flex items-center gap-2 whitespace-nowrap rounded-full border border-border bg-card px-4 py-2 text-sm font-medium shadow-sm"
          >
            <span className="h-1.5 w-1.5 rounded-full bg-secondary" />
            {PLATFORM_LABELS[platform]}
            <span className="font-mono text-xs text-muted-foreground">live prices</span>
          </div>
        ))}
      </div>
    </div>
  );
}
