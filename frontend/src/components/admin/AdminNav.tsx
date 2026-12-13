import { NavLink } from "react-router-dom";
import { cn } from "@/lib/utils";

const LINKS = [
  { to: "/admin", label: "Dashboard", end: true },
  { to: "/admin/users", label: "Users" },
  { to: "/admin/logs", label: "Logs" },
];

export function AdminNav() {
  return (
    <div className="border-b border-border">
      <div className="container flex gap-1 py-2">
        {LINKS.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            end={link.end}
            className={({ isActive }) =>
              cn(
                "rounded-md px-3 py-1.5 text-sm font-medium transition-colors",
                isActive ? "bg-primary/10 text-primary" : "text-muted-foreground hover:bg-accent"
              )
            }
          >
            {link.label}
          </NavLink>
        ))}
      </div>
    </div>
  );
}
