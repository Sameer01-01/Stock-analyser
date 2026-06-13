"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useTheme } from "next-themes";
import { Search, Sun, Moon, LogOut, User as UserIcon } from "lucide-react";
import { useAuthStore } from "@/store/useAuthStore";

const SUGGESTIONS = [
  "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK", "BHARTIARTL", "SBI", "LICI", "ITC", "HINDUNILVR"
];

export default function Navbar() {
  const router = useRouter();
  const { theme, setTheme } = useTheme();
  const [search, setSearch] = useState("");
  const [showDropdown, setShowDropdown] = useState(false);
  const { isAuthenticated, user, logout } = useAuthStore();

  const handleSearch = (symbol: string) => {
    if (!symbol) return;
    const cleanSym = symbol.toUpperCase().trim();
    setSearch("");
    setShowDropdown(false);
    router.push(`/stock/${cleanSym}`);
  };

  const filteredSuggestions = SUGGESTIONS.filter(item =>
    item.toLowerCase().includes(search.toLowerCase()) && search
  );

  return (
    <header className="h-16 border-b border-border bg-card flex items-center justify-between px-6 md:px-8 sticky top-0 z-40">
      {/* Autocomplete Search Bar */}
      <div className="relative w-full max-w-md">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <input
            type="text"
            placeholder="Search stocks (e.g., RELIANCE, TCS)..."
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setShowDropdown(true);
            }}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                handleSearch(search || "RELIANCE");
              }
            }}
            onFocus={() => setShowDropdown(true)}
            className="w-full pl-10 pr-4 py-2 rounded-lg bg-muted text-sm border-0 focus:ring-2 focus:ring-primary focus:outline-none transition-all"
          />
        </div>
        
        {showDropdown && filteredSuggestions.length > 0 && (
          <ul className="absolute top-12 left-0 w-full bg-card border border-border rounded-lg shadow-xl py-1 z-50">
            {filteredSuggestions.map((item) => (
              <li
                key={item}
                onClick={() => handleSearch(item)}
                className="px-4 py-2 hover:bg-muted text-sm cursor-pointer transition-colors"
              >
                {item}
              </li>
            ))}
          </ul>
        )}
      </div>

      {/* Action buttons */}
      <div className="flex items-center gap-4">
        {/* Theme Toggle */}
        <button
          onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
          className="p-2 rounded-lg hover:bg-muted text-muted-foreground hover:text-foreground transition-all"
        >
          <Sun className="h-5 w-5 dark:hidden" />
          <Moon className="h-5 w-5 hidden dark:block" />
        </button>

        {/* Auth profile or Mock login */}
        {isAuthenticated ? (
          <div className="flex items-center gap-3">
            <div className="flex flex-col text-right hidden sm:flex">
              <span className="text-sm font-medium">{user?.full_name || user?.email}</span>
              <span className="text-xs text-muted-foreground">{user?.is_premium ? "Premium Member" : "Free Account"}</span>
            </div>
            <button
              onClick={logout}
              className="p-2 rounded-lg hover:bg-red-500/10 hover:text-red-500 text-muted-foreground transition-all"
              title="Logout"
            >
              <LogOut className="h-5 w-5" />
            </button>
          </div>
        ) : (
          <button
            onClick={() => {
              // Simulate mock authentication login
              useAuthStore.setState({
                isAuthenticated: true,
                user: { email: "investor@antigravity.in", full_name: "Pro Investor", is_premium: true }
              });
            }}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-primary hover:bg-primary/90 text-primary-foreground text-sm font-medium transition-all shadow-md shadow-primary/20 glow-btn"
          >
            <UserIcon className="h-4 w-4" />
            Sign In
          </button>
        )}
      </div>
    </header>
  );
}
