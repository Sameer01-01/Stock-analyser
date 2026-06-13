"use client";

import { useState } from "react";
import Link from "next/link";
import { Search, Filter, Sliders, ChevronDown } from "lucide-react";
import RecommendationBadge from "@/components/recommendation/RecommendationBadge";

const SECTORS = ["All Sectors", "Energy", "Technology", "Financial Services", "Consumer Goods", "Automotive"];
const RECOMMENDATIONS = ["ALL", "BUY", "HOLD", "SELL"];

const MOCK_RESULTS = [
  { symbol: "RELIANCE", name: "Reliance Industries", sector: "Energy", mcap: "₹22.3L Cr", pe: 24.5, roe: "16.2%", growth: "+14.5%", recommendation: "BUY", confidence: 78, price: "₹3,250" },
  { symbol: "TCS", name: "Tata Consultancy", sector: "Technology", mcap: "₹14.1L Cr", pe: 28.2, roe: "38.5%", growth: "+11.2%", recommendation: "BUY", confidence: 74, price: "₹3,890" },
  { symbol: "HDFCBANK", name: "HDFC Bank", sector: "Financial Services", mcap: "₹11.8L Cr", pe: 18.4, roe: "17.4%", growth: "+16.8%", recommendation: "BUY", confidence: 72, price: "₹1,560" },
  { symbol: "INFY", name: "Infosys", sector: "Technology", mcap: "₹6.1L Cr", pe: 22.1, roe: "31.2%", growth: "+8.9%", recommendation: "HOLD", confidence: 55, price: "₹1,480" },
  { symbol: "ITC", name: "ITC Limited", sector: "Consumer Goods", mcap: "₹5.4L Cr", pe: 25.8, roe: "29.1%", growth: "+6.5%", recommendation: "HOLD", confidence: 52, price: "₹430" },
  { symbol: "ZOMATO", name: "Zomato", sector: "Technology", mcap: "₹1.6L Cr", pe: 120.4, roe: "4.5%", growth: "+48.2%", recommendation: "SELL", confidence: 69, price: "₹190" },
];

export default function ScreenerPage() {
  const [sector, setSector] = useState("All Sectors");
  const [rec, setRec] = useState("ALL");
  const [peMax, setPeMax] = useState(50);
  const [roeMin, setRoeMin] = useState(15);
  const [growthMin, setGrowthMin] = useState(10);

  const filteredResults = MOCK_RESULTS.filter(stock => {
    if (sector !== "All Sectors" && stock.sector !== sector) return false;
    if (rec !== "ALL" && stock.recommendation !== rec) return false;
    if (stock.pe > peMax) return false;
    const roeVal = parseFloat(stock.roe);
    if (roeVal < roeMin) return false;
    const growthVal = parseFloat(stock.growth);
    if (growthVal < growthMin) return false;
    return true;
  });

  return (
    <div className="space-y-6 pb-12">
      <div className="space-y-1">
        <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight">AI Stock Screener</h1>
        <p className="text-muted-foreground text-sm">Filter NSE equities by valuation multiples, efficiency ratios, AI recommendations, and sectors.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8 items-start">
        {/* Left Filter Sidebar */}
        <div className="rounded-xl border border-border bg-card p-6 space-y-6">
          <div className="flex items-center gap-2 border-b border-border pb-3">
            <Sliders className="h-5 w-5 text-primary" />
            <h2 className="font-bold text-base">Screener Filters</h2>
          </div>

          {/* Sector */}
          <div className="space-y-2">
            <label className="text-xs font-semibold text-muted-foreground uppercase">Sector</label>
            <select
              value={sector}
              onChange={(e) => setSector(e.target.value)}
              className="w-full bg-muted border-0 text-sm rounded-lg p-2.5 focus:ring-2 focus:ring-primary focus:outline-none"
            >
              {SECTORS.map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>

          {/* Recommendation */}
          <div className="space-y-2">
            <label className="text-xs font-semibold text-muted-foreground uppercase">Recommendation</label>
            <select
              value={rec}
              onChange={(e) => setRec(e.target.value)}
              className="w-full bg-muted border-0 text-sm rounded-lg p-2.5 focus:ring-2 focus:ring-primary focus:outline-none"
            >
              {RECOMMENDATIONS.map((r) => (
                <option key={r} value={r}>{r}</option>
              ))}
            </select>
          </div>

          {/* Max PE Slider */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs font-semibold text-muted-foreground uppercase">
              <span>Max PE Ratio</span>
              <span className="text-foreground font-bold">{peMax}x</span>
            </div>
            <input
              type="range"
              min="5"
              max="150"
              value={peMax}
              onChange={(e) => setPeMax(parseInt(e.target.value))}
              className="w-full accent-primary bg-muted rounded-lg appearance-none h-1.5 cursor-pointer"
            />
          </div>

          {/* Min ROE Slider */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs font-semibold text-muted-foreground uppercase">
              <span>Min ROE (%)</span>
              <span className="text-foreground font-bold">{roeMin}%</span>
            </div>
            <input
              type="range"
              min="0"
              max="50"
              value={roeMin}
              onChange={(e) => setRoeMin(parseInt(e.target.value))}
              className="w-full accent-primary bg-muted rounded-lg appearance-none h-1.5 cursor-pointer"
            />
          </div>

          {/* Min Revenue Growth Slider */}
          <div className="space-y-2">
            <div className="flex justify-between text-xs font-semibold text-muted-foreground uppercase">
              <span>Min Revenue Growth (%)</span>
              <span className="text-foreground font-bold">{growthMin}%</span>
            </div>
            <input
              type="range"
              min="0"
              max="50"
              value={growthMin}
              onChange={(e) => setGrowthMin(parseInt(e.target.value))}
              className="w-full accent-primary bg-muted rounded-lg appearance-none h-1.5 cursor-pointer"
            />
          </div>
        </div>

        {/* Right Results Panel */}
        <div className="lg:col-span-3 space-y-4">
          <div className="flex justify-between items-center text-sm text-muted-foreground">
            <span>Showing <span className="font-semibold text-foreground">{filteredResults.length}</span> matching stocks</span>
          </div>

          <div className="rounded-xl border border-border bg-card overflow-hidden">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-border bg-muted/30 text-xs font-semibold text-muted-foreground">
                  <th className="p-4">Symbol</th>
                  <th className="p-4">Sector</th>
                  <th className="p-4">Price</th>
                  <th className="p-4">PE</th>
                  <th className="p-4">ROE</th>
                  <th className="p-4">Growth</th>
                  <th className="p-4">AI Rec</th>
                  <th className="p-4 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {filteredResults.map((stock) => (
                  <tr key={stock.symbol} className="hover:bg-muted/10 transition-colors">
                    <td className="p-4 font-bold text-sm text-foreground">
                      <Link href={`/stock/${stock.symbol}`} className="hover:text-primary hover:underline">
                        {stock.symbol}
                      </Link>
                      <span className="block text-[10px] font-normal text-muted-foreground">{stock.name}</span>
                    </td>
                    <td className="p-4 text-xs text-muted-foreground font-semibold">{stock.sector}</td>
                    <td className="p-4 text-sm font-semibold">{stock.price}</td>
                    <td className="p-4 text-sm">{stock.pe}x</td>
                    <td className="p-4 text-sm text-green-500 font-semibold">{stock.roe}</td>
                    <td className="p-4 text-sm text-green-500 font-semibold">{stock.growth}</td>
                    <td className="p-4">
                      <RecommendationBadge type={stock.recommendation} />
                    </td>
                    <td className="p-4 text-right">
                      <Link href={`/stock/${stock.symbol}`}>
                        <button className="px-3 py-1 bg-primary/10 hover:bg-primary/20 text-primary text-xs font-semibold rounded transition-all">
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
      </div>
    </div>
  );
}
