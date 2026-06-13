import { create } from "zustand";
import { stockAPI } from "@/lib/api";

interface AuthState {
  token: string | null;
  user: any | null;
  isAuthenticated: boolean;
  login: (credentials: any) => Promise<void>;
  register: (userDetails: any) => Promise<void>;
  logout: () => void;
  loadUser: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  token: typeof window !== "undefined" ? localStorage.getItem("token") : null,
  user: null,
  isAuthenticated: false,
  
  login: async (credentials) => {
    const { data } = await stockAPI.login(credentials);
    if (data && data.access_token) {
      localStorage.setItem("token", data.access_token);
      set({ token: data.access_token, isAuthenticated: true });
      await get().loadUser();
    }
  },
  
  register: async (userDetails) => {
    await stockAPI.register(userDetails);
    // Auto login after registration
    await get().login({ email: userDetails.email, password: userDetails.password });
  },
  
  logout: () => {
    localStorage.removeItem("token");
    set({ token: null, user: null, isAuthenticated: false });
  },
  
  loadUser: async () => {
    const token = get().token;
    if (!token) return;
    
    try {
      const { data } = await stockAPI.getMe();
      set({ user: data, isAuthenticated: true });
    } catch (error) {
      // Token expired or invalid
      get().logout();
    }
  }
}));
