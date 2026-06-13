import React from "react";

interface BadgeProps {
  sentiment: string; // positive, negative, neutral
  className?: string;
}

export default function SentimentBadge({ sentiment, className = "" }: BadgeProps) {
  const norm = sentiment?.toLowerCase() || "neutral";
  
  let text = "Neutral";
  let styles = "bg-slate-500/10 text-slate-400 border border-slate-500/20";
  
  if (norm === "positive") {
    text = "Positive";
    styles = "bg-green-500/10 text-green-500 border border-green-500/20";
  } else if (norm === "negative") {
    text = "Negative";
    styles = "bg-red-500/10 text-red-500 border border-red-500/20";
  }

  return (
    <span className={`px-2 py-0.5 rounded text-[11px] font-medium tracking-wide ${styles} ${className}`}>
      {text}
    </span>
  );
}
