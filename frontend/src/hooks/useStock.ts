import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { stockAPI } from "@/lib/api";

export function useStockQuote(symbol: string) {
  return useQuery({
    queryKey: ["stock", symbol],
    queryFn: async () => {
      const { data } = await stockAPI.getStock(symbol);
      return data;
    },
    enabled: !!symbol,
    staleTime: 60 * 1000, // 1 minute
  });
}

export function useStockHistory(symbol: string, period: string) {
  return useQuery({
    queryKey: ["history", symbol, period],
    queryFn: async () => {
      const { data } = await stockAPI.getHistory(symbol, period);
      return data;
    },
    enabled: !!symbol && !!period,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}

export function useStockTechnical(symbol: string) {
  return useQuery({
    queryKey: ["technical", symbol],
    queryFn: async () => {
      const { data } = await stockAPI.getTechnical(symbol);
      return data;
    },
    enabled: !!symbol,
    staleTime: 15 * 60 * 1000, // 15 minutes
  });
}

export function useStockFundamentals(symbol: string) {
  return useQuery({
    queryKey: ["fundamentals", symbol],
    queryFn: async () => {
      const { data } = await stockAPI.getFundamentals(symbol);
      return data;
    },
    enabled: !!symbol,
    staleTime: 60 * 60 * 1000, // 1 hour
  });
}

export function useStockHoldings(symbol: string) {
  return useQuery({
    queryKey: ["holdings", symbol],
    queryFn: async () => {
      const { data } = await stockAPI.getHoldings(symbol);
      return data;
    },
    enabled: !!symbol,
    staleTime: 60 * 60 * 1000, // 1 hour
  });
}

export function useStockNews(symbol: string) {
  return useQuery({
    queryKey: ["news", symbol],
    queryFn: async () => {
      const { data } = await stockAPI.getNews(symbol);
      return data;
    },
    enabled: !!symbol,
    staleTime: 15 * 60 * 1000, // 15 minutes
  });
}

export function useStockPrediction(symbol: string) {
  return useQuery({
    queryKey: ["prediction", symbol],
    queryFn: async () => {
      const { data } = await stockAPI.getPrediction(symbol);
      return data;
    },
    enabled: !!symbol,
    staleTime: 15 * 60 * 1000, // 15 minutes
  });
}

// Watchlist Hooks
export function useWatchlist() {
  return useQuery({
    queryKey: ["watchlist"],
    queryFn: async () => {
      const { data } = await stockAPI.getWatchlist();
      return data;
    },
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}

export function useAddWatchlist() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ symbol, notes }: { symbol: string; notes?: string }) => {
      const { data } = await stockAPI.addToWatchlist(symbol, notes);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["watchlist"] });
    },
  });
}

export function useRemoveWatchlist() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (symbol: string) => {
      const { data } = await stockAPI.removeFromWatchlist(symbol);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["watchlist"] });
    },
  });
}
