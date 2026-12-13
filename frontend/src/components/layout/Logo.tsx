import { cn } from "@/lib/utils";

export function Logo({ className }: { className?: string }) {
  return (
    <div className={cn("flex items-center gap-2", className)}>
      <svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect width="28" height="28" rx="8" className="fill-primary" />
        <path
          d="M8 9.5C8 8.67 8.67 8 9.5 8H16C17.66 8 19 9.34 19 11C19 12.11 18.4 13.08 17.5 13.6C18.7 14.06 19.5 15.22 19.5 16.6C19.5 18.37 18.07 19.8 16.3 19.8H9.5C8.67 19.8 8 19.13 8 18.3V9.5Z"
          fill="white"
          fillOpacity="0.95"
        />
        <circle cx="20.5" cy="7.5" r="2.5" className="fill-secondary" />
      </svg>
      <span className="font-display text-lg font-bold tracking-tight">BuyBot</span>
    </div>
  );
}
