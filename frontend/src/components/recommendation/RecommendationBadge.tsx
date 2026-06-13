import React from "react";

interface BadgeProps {
  type: string; // BUY, HOLD, SELL
  className?: string;
}

export default function RecommendationBadge({ type, className = "" }: BadgeProps) {
  const normalized = type?.toUpperCase() || "HOLD";
  
  let styles = "bg-yellow-500/10 text-yellow-500 border border-yellow-500/20";
  if (normalized === "BUY") {
    styles = "bg-green-500/10 text-green-500 border border-green-500/20";
  } else if (normalized === "SELL") {
    styles = "bg-red-500/10 text-red-500 border border-red-500/20";
  }

  return (
    <span className={`px-2.5 py-1 rounded-full text-xs font-semibold tracking-wide uppercase ${styles} ${className}`}>
      {normalized}
    </span>
  );
}
