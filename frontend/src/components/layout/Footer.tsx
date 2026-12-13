import { Link } from "react-router-dom";
import { Logo } from "./Logo";

const FOOTER_LINKS = {
  Product: [
    { label: "Search", to: "/search" },
    { label: "Compare", to: "/compare" },
    { label: "Wishlist", to: "/wishlist" },
  ],
  Company: [
    { label: "Dashboard", to: "/dashboard" },
    { label: "Price Alerts", to: "/price-alerts" },
  ],
  Legal: [
    { label: "Privacy Policy", to: "#" },
    { label: "Terms of Service", to: "#" },
  ],
};

export function Footer() {
  return (
    <footer className="border-t border-border bg-surface">
      <div className="container grid grid-cols-2 gap-8 py-12 md:grid-cols-5">
        <div className="col-span-2">
          <Logo />
          <p className="mt-3 max-w-xs text-sm text-muted-foreground">
            Your AI shopping assistant — comparing prices across Amazon, Flipkart, Myntra, Ajio and more
            so you don't have to.
          </p>
        </div>
        {Object.entries(FOOTER_LINKS).map(([section, links]) => (
          <div key={section}>
            <h4 className="mb-3 text-sm font-semibold">{section}</h4>
            <ul className="space-y-2">
              {links.map((link) => (
                <li key={link.label}>
                  <Link to={link.to} className="text-sm text-muted-foreground hover:text-foreground">
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
      <div className="border-t border-border py-6">
        <p className="container text-center text-xs text-muted-foreground">
          © {new Date().getFullYear()} BuyBot. All prices and availability are sourced from third-party
          retailers and may change without notice.
        </p>
      </div>
    </footer>
  );
}
