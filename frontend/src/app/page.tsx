"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { 
  TrendingUp, 
  ArrowUpRight, 
  ArrowDownRight, 
  Search, 
  Layers, 
  Cpu, 
  CheckCircle2, 
  FileText,
  ChevronRight
} from "lucide-react";
import RecommendationBadge from "@/components/recommendation/RecommendationBadge";
import SentimentBadge from "@/components/recommendation/SentimentBadge";

// Mock indices and top stocks for display
const INDICES = [
  { name: "NIFTY 50", price: "23,465.60", change: "+120.50", changePct: "+0.51%", isPositive: true },
  { name: "SENSEX", price: "77,150.30", change: "+380.20", changePct: "+0.49%", isPositive: true },
  { name: "NIFTY BANK", price: "50,120.45", change: "-145.30", changePct: "-0.29%", isPositive: false },
  { name: "NIFTY IT", price: "38,940.10", change: "+425.80", changePct: "+1.11%", isPositive: true },
];

const TOP_BUYS = [
  { symbol: "RELIANCE", name: "Reliance Industries", price: "₹3,250.00", confidence: 78, change: "+1.4%" },
  { symbol: "TCS", name: "Tata Consultancy Services", price: "₹3,890.50", confidence: 74, change: "+2.1%" },
  { symbol: "HDFCBANK", name: "HDFC Bank Ltd", price: "₹1,560.20", confidence: 72, change: "+0.8%" },
  { symbol: "INFY", name: "Infosys Ltd", price: "₹1,480.00", confidence: 70, change: "+1.9%" },
  { symbol: "ICICIBANK", name: "ICICI Bank Ltd", price: "₹1,120.30", confidence: 68, change: "+1.1%" },
];

const RECENT_NEWS = [
  { headline: "Reliance Retail expands footprint with new store formats in Metro cities", source: "Economic Times", date: "2 hrs ago", sentiment: "positive" },
  { headline: "TCS wins multi-million dollar cloud migration deal from European retailer", source: "Moneycontrol", date: "4 hrs ago", sentiment: "positive" },
  { headline: "NSE indices to include new stocks in upcoming quarterly rebalancing", source: "Livemint", date: "6 hrs ago", sentiment: "neutral" },
  { headline: "IT sector facing temporary headwind as clients optimize spending", source: "Business Standard", date: "1 day ago", sentiment: "negative" },
  { headline: "HDFC Bank posts 12% loan growth YoY in Q1 business update", source: "Economic Times", date: "1 day ago", sentiment: "positive" },
];

export default function HomePage() {
  const router = useRouter();
  const [query, setQuery] = useState("");

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query) {
      router.push(`/stock/${query.toUpperCase().trim()}`);
    }
  };

  return (
    <div className="space-y-8 pb-12">
      {/* Hero Section */}
      <section className="relative rounded-2xl overflow-hidden bg-gradient-to-br from-blue-900/40 via-slate-900/60 to-slate-900 border border-border p-8 md:p-12 flex flex-col items-center text-center space-y-6">
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_80%_80%_at_50%_-20%,rgba(59,130,246,0.15),rgba(255,255,255,0))]"></div>
        
        <div className="relative space-y-3 max-w-2xl">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-primary/10 text-primary text-xs font-semibold border border-primary/20">
            <Cpu className="h-3 w-3 animate-spin" />
            Next-Gen Stock Intelligence
          </div>
          <h1 className="text-3xl md:text-5xl font-extrabold tracking-tight">
            AI-Powered Indian Stock Market Intelligence
          </h1>
          <p className="text-muted-foreground text-sm md:text-base">
            Analyze NSE-listed stocks using deep neural networks, XGBoost classifiers, and FinBERT sentiment modeling for institutional-grade, explainable recommendations.
          </p>
        </div>

        {/* Large search input */}
        <form onSubmit={handleSearchSubmit} className="relative w-full max-w-lg">
          <input
            type="text"
            placeholder="Search NSE stock symbols (e.g. RELIANCE, TCS, HDFCBANK)..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="w-full pl-12 pr-28 py-3.5 rounded-xl border border-border bg-card/60 backdrop-blur focus:outline-none focus:ring-2 focus:ring-primary shadow-lg transition-all"
          />
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
          <button
            type="submit"
            className="absolute right-2 top-1/2 -translate-y-1/2 px-4 py-2 rounded-lg bg-primary hover:bg-primary/90 text-primary-foreground text-xs font-semibold shadow-md shadow-primary/20 glow-btn"
          >
            Analyze
          </button>
        </form>
      </section>

      {/* Market Indices Ticker Strip */}
      <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {INDICES.map((idx) => (
          <div key={idx.name} className="p-4 rounded-xl border border-border bg-card flex items-center justify-between">
            <div className="space-y-1">
              <span className="text-xs text-muted-foreground font-medium uppercase">{idx.name}</span>
              <p className="text-lg font-bold">{idx.price}</p>
            </div>
            <div className={`flex items-center gap-1 text-xs font-semibold px-2 py-1 rounded ${
              idx.isPositive ? "bg-green-500/10 text-green-500" : "bg-red-500/10 text-red-500"
            }`}>
              {idx.isPositive ? <ArrowUpRight className="h-4 w-4" /> : <ArrowDownRight className="h-4 w-4" />}
              <span>{idx.changePct}</span>
            </div>
          </div>
        ))}
      </section>

      {/* Platform Stats */}
      <section className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="p-6 rounded-xl border border-border bg-card/40 flex items-center gap-4">
          <div className="p-3 bg-blue-500/10 rounded-lg text-primary">
            <Layers className="h-6 w-6" />
          </div>
          <div>
            <span className="text-xs text-muted-foreground font-medium uppercase">Stocks Monitored</span>
            <p className="text-2xl font-bold">500+ NSE</p>
          </div>
        </div>
        <div className="p-6 rounded-xl border border-border bg-card/40 flex items-center gap-4">
          <div className="p-3 bg-green-500/10 rounded-lg text-green-500">
            <CheckCircle2 className="h-6 w-6" />
          </div>
          <div>
            <span className="text-xs text-muted-foreground font-medium uppercase">Active BUY Signals</span>
            <p className="text-2xl font-bold">14 Today</p>
          </div>
        </div>
        <div className="p-6 rounded-xl border border-border bg-card/40 flex items-center gap-4">
          <div className="p-3 bg-purple-500/10 rounded-lg text-purple-500">
            <Cpu className="h-6 w-6" />
          </div>
          <div>
            <span className="text-xs text-muted-foreground font-medium uppercase">Avg Model Backtest Win Rate</span>
            <p className="text-2xl font-bold">76.5%</p>
          </div>
        </div>
      </section>

      {/* Top BUYS & News grid */}
      <section className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Top BUY recommendations */}
        <div className="lg:col-span-2 space-y-4">
          <div className="flex justify-between items-center">
            <h2 className="text-xl font-bold tracking-tight">Top AI-Generated BUY Recommendations</h2>
            <Link href="/recommendations" className="text-xs text-primary flex items-center font-semibold hover:underline gap-0.5">
              View All <ChevronRight className="h-3 w-3" />
            </Link>
          </div>
          <div className="rounded-xl border border-border bg-card overflow-hidden">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-border bg-muted/30 text-xs font-semibold text-muted-foreground">
                  <th className="p-4">Symbol</th>
                  <th className="p-4">Company</th>
                  <th className="p-4">Last Price</th>
                  <th className="p-4">Confidence</th>
                  <th className="p-4 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {TOP_BUYS.map((stock) => (
                  <tr key={stock.symbol} className="hover:bg-muted/20 transition-colors">
                    <td className="p-4 font-bold text-sm text-foreground">
                      <Link href={`/stock/${stock.symbol}`} className="hover:text-primary">
                        {stock.symbol}
                      </Link>
                    </td>
                    <td className="p-4 text-sm text-muted-foreground">{stock.name}</td>
                    <td className="p-4 text-sm font-semibold">{stock.price}</td>
                    <td className="p-4">
                      <div className="flex items-center gap-2">
                        <div className="w-24 bg-muted h-2 rounded-full overflow-hidden">
                          <div 
                            className="bg-green-500 h-full rounded-full"
                            style={{ width: `${stock.confidence}%` }}
                          ></div>
                        </div>
                        <span className="text-xs font-bold text-green-500">{stock.confidence}%</span>
                      </div>
                    </td>
                    <td className="p-4 text-right">
                      <Link href={`/stock/${stock.symbol}`}>
                        <button className="px-3 py-1 rounded bg-primary/10 hover:bg-primary/20 text-primary text-xs font-medium transition-all">
                          Analyze
                        </button>
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Recent market news */}
        <div className="space-y-4">
          <h2 className="text-xl font-bold tracking-tight">Financial News Sentiment</h2>
          <div className="rounded-xl border border-border bg-card p-4 space-y-4">
            {RECENT_NEWS.map((news, i) => (
              <div key={i} className="space-y-2 border-b border-border last:border-b-0 pb-3 last:pb-0">
                <div className="flex items-start justify-between gap-3">
                  <h3 className="text-xs font-medium text-foreground leading-snug line-clamp-2">
                    {news.headline}
                  </h3>
                  <SentimentBadge sentiment={news.sentiment} />
                </div>
                <div className="flex items-center justify-between text-[10px] text-muted-foreground">
                  <span>{news.source}</span>
                  <span>{news.date}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
