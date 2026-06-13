"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { 
  Home, 
  BarChart2, 
  Star, 
  Compass, 
  Sliders, 
  TrendingUp, 
  ShieldAlert
} from "lucide-react";

export default function Sidebar() {
  const pathname = usePathname();

  const menuItems = [
    { name: "Home", href: "/", icon: Home },
    { name: "Stock Analysis", href: "/stock/RELIANCE", icon: BarChart2 },
    { name: "Watchlist", href: "/watchlist", icon: Star },
    { name: "Recommendations", href: "/recommendations", icon: Compass },
    { name: "Screener", href: "/screener", icon: Sliders },
  ];

  return (
    <aside className="w-64 bg-card border-r border-border flex flex-col min-h-screen sticky top-0 hidden md:flex">
      {/* Platform Logo */}
      <div className="h-16 flex items-center gap-3 px-6 border-b border-border">
        <TrendingUp className="h-7 w-7 text-primary animate-pulse" />
        <span className="font-bold text-xl tracking-tight bg-gradient-to-r from-primary to-blue-400 bg-clip-text text-transparent">
          Antigravity Stock
        </span>
      </div>

      {/* Navigation menu */}
      <nav className="flex-1 px-4 py-6 space-y-1">
        {menuItems.map((item) => {
          const isActive = pathname === item.href || (item.name === "Stock Analysis" && pathname.startsWith("/stock/"));
          const Icon = item.icon;
          return (
            <Link
              key={item.name}
              href={item.href}
              className={`flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium transition-all ${
                isActive
                  ? "bg-primary text-primary-foreground shadow-md shadow-primary/20 scale-[1.02]"
                  : "text-muted-foreground hover:bg-muted hover:text-foreground"
              }`}
            >
              <Icon className="h-5 w-5" />
              {item.name}
            </Link>
          );
        })}
      </nav>

      {/* Footer warning */}
      <div className="p-4 m-4 rounded-lg bg-red-500/10 border border-red-500/20 text-xs text-red-400 flex gap-2">
        <ShieldAlert className="h-5 w-5 shrink-0" />
        <span>For educational intelligence research purposes only. Not financial advice.</span>
      </div>
    </aside>
  );
}
