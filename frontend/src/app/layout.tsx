import type { Metadata } from "next";
import "./globals.css";
import Providers from "./providers";
import Sidebar from "@/components/dashboard/Sidebar";
import Navbar from "@/components/dashboard/Navbar";

export const metadata: Metadata = {
  title: "Stock Intelligence - AI-Powered Indian Stock Analysis Platform",
  description: "Analyze NSE stocks using real-time market data, technicals, fundamentals, holdings, and news sentiment powered by XGBoost, LSTM, and FinBERT.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="bg-background text-foreground min-h-screen flex">
        <Providers>
          <div className="flex w-full min-h-screen">
            {/* Sidebar Navigation */}
            <Sidebar />
            
            {/* Main Area */}
            <div className="flex-1 flex flex-col min-w-0">
              <Navbar />
              <main className="flex-1 p-4 md:p-8 overflow-y-auto max-w-[1600px] w-full mx-auto">
                {children}
              </main>
            </div>
          </div>
        </Providers>
      </body>
    </html>
  );
}
