import axios from "axios";

// Determine if we are on client or server
const API_BASE = typeof window !== "undefined" 
  ? (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1")
  : "http://backend:8000/api/v1";

const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    "Content-Type": "application/json",
  },
});

// Automatically inject JWT token into header
if (typeof window !== "undefined") {
  apiClient.interceptors.request.use((config) => {
    const token = localStorage.getItem("token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  });
}

export const stockAPI = {
  getStock: (symbol: string) => apiClient.get(`/stocks/${symbol}`),
  getHistory: (symbol: string, period: string) => 
    apiClient.get(`/stocks/${symbol}/history?period=${period}`),
  getTechnical: (symbol: string) => apiClient.get(`/stocks/${symbol}/technical`),
  getFundamentals: (symbol: string) => apiClient.get(`/stocks/${symbol}/fundamentals`),
  getHoldings: (symbol: string) => apiClient.get(`/stocks/${symbol}/holdings`),
  getNews: (symbol: string) => apiClient.get(`/stocks/${symbol}/news`),
  getPrediction: (symbol: string) => apiClient.get(`/stocks/${symbol}/prediction`),
  
  // Watchlist
  getWatchlist: () => apiClient.get(`/watchlist/`),
  addToWatchlist: (symbol: string, notes?: string) => 
    apiClient.post(`/watchlist/`, { symbol, notes }),
  removeFromWatchlist: (symbol: string) => apiClient.delete(`/watchlist/${symbol}`),
  
  // Screener
  screenStocks: (params: any) => apiClient.get(`/screener/`, { params }),
  
  // Auth
  register: (data: any) => apiClient.post(`/auth/register`, data),
  login: (data: any) => apiClient.post(`/auth/login`, data),
  getMe: () => apiClient.get(`/auth/me`),
};

export default apiClient;
