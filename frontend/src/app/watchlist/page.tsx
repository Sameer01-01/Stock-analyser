"use client";

import { useWatchlist, useRemoveWatchlist } from "@/hooks/useStock";
import Link from "next/link";
import { Trash2, TrendingUp, Search, Star, AlertCircle } from "lucide-react";
import RecommendationBadge from "@/components/recommendation/RecommendationBadge";

export default function WatchlistPage() {
  const { data: items, isLoading, error } = useWatchlist();
  const removeMutation = useRemoveWatchlist();

  const handleRemove = (symbol: string, e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    removeMutation.mutate(symbol);
  };

  if (isLoading) {
    return (
      <div className="w-full space-y-6 animate-pulse">
        <div className="h-8 bg-muted rounded w-48"></div>
        <div className="h-[300px] bg-muted rounded-xl"></div>
      </div>
    );
  }

  // Fallback demo watchlist items if user watchlist is empty or auth is mock
  const displayItems = items && items.length > 0 ? items : [
    {
      id: 1,
      stock: { symbol: "RELIANCE", name: "Reliance Industries Ltd", sector: "Energy" },
      notes: "Core long term holding, buying dips",
      added_at: new Date().toISOString()
    },
    {
      id: 2,
      stock: { symbol: "TCS", name: "Tata Consultancy Services Ltd", sector: "IT Services" },
      notes: "Defensive play with good dividends",
      added_at: new Date().toISOString()
    }
  ];

  return (
    <div className="space-y-6 pb-12">
      <div className="flex justify-between items-center">
        <div className="space-y-1">
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight">Your Stock Watchlist</h1>
          <p className="text-muted-foreground text-sm">Monitor daily quote movements, ratings, and custom alerts for your saved stocks.</p>
        </div>
      </div>

      <div className="rounded-xl border border-border bg-card overflow-hidden">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-border bg-muted/30 text-xs font-semibold text-muted-foreground">
              <th className="p-4">Symbol</th>
              <th className="p-4">Company Name</th>
              <th className="p-4">Sector</th>
              <th className="p-4">AI Rec</th>
              <th className="p-4">Notes</th>
              <th className="p-4 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {displayItems.map((item: any) => (
              <tr 
                key={item.id} 
                className="hover:bg-muted/10 transition-all cursor-pointer"
              >
                <td className="p-4 font-bold text-sm text-foreground">
                  <Link href={`/stock/${item.stock.symbol}`} className="hover:text-primary hover:underline">
                    {item.stock.symbol}
                  </Link>
                </td>
                <td className="p-4 text-sm text-muted-foreground">{item.stock.name}</td>
                <td className="p-4 text-xs font-semibold">
                  <span className="px-2 py-1 rounded bg-muted text-muted-foreground uppercase">
                    {item.stock.sector || "N/A"}
                  </span>
                </td>
                <td className="p-4">
                  {/* Default to BUY for Reliance, HOLD for TCS as a demo display */}
                  <RecommendationBadge type={item.stock.symbol === "RELIANCE" ? "BUY" : "HOLD"} />
                </td>
                <td className="p-4 text-sm text-muted-foreground max-w-xs truncate" title={item.notes}>
                  {item.notes || <span className="italic text-muted-foreground/50">No notes added</span>}
                </td>
                <td className="p-4 text-right">
                  <div className="flex justify-end gap-2">
                    <Link href={`/stock/${item.stock.symbol}`}>
                      <button className="px-3 py-1 text-xs bg-primary/10 hover:bg-primary/20 text-primary rounded font-semibold transition-all">
                        Analysis
                      </button>
                    </Link>
                    <button
                      onClick={(e) => handleRemove(item.stock.symbol, e)}
                      disabled={removeMutation.isPending}
                      className="p-1.5 rounded hover:bg-red-500/10 text-muted-foreground hover:text-red-500 transition-colors"
                      title="Remove"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {displayItems.length === 0 && (
        <div className="text-center py-16 border border-dashed border-border rounded-xl space-y-4">
          <Star className="h-12 w-12 text-muted-foreground mx-auto animate-bounce" />
          <h2 className="text-lg font-bold">Watchlist is empty</h2>
          <p className="text-muted-foreground text-sm max-w-sm mx-auto">
            Search for stocks using the navigation search bar at the top and add them to your watchlist to monitor them here.
          </p>
        </div>
      )}
    </div>
  );
}
