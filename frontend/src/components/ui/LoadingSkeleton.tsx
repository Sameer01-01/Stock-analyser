import React from "react";

export default function LoadingSkeleton() {
  return (
    <div className="w-full space-y-6 animate-pulse p-4">
      {/* Top section */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div className="space-y-2 w-64">
          <div className="h-8 bg-muted rounded w-3/4"></div>
          <div className="h-4 bg-muted rounded w-1/2"></div>
        </div>
        <div className="h-10 bg-muted rounded w-32"></div>
      </div>
      
      {/* Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="md:col-span-2 space-y-6">
          <div className="h-[400px] bg-muted rounded-xl"></div>
          <div className="h-[200px] bg-muted rounded-xl"></div>
        </div>
        <div className="space-y-6">
          <div className="h-[300px] bg-muted rounded-xl"></div>
          <div className="h-[300px] bg-muted rounded-xl"></div>
        </div>
      </div>
    </div>
  );
}
