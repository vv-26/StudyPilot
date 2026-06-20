import { create } from "zustand";
import { AuthService } from "../services/AuthService";
import { API_BASE_URL } from "../services";
import type { User } from "../models/User";
import { createBaseSlice, type BaseStore } from "../stores/BaseStore";

interface AuthState {
  user: User | null;
  token: string | null;
}

interface AuthActions {
  login: (email: string, password: string) => Promise<void>;
  register: (name: string, email: string, password: string) => Promise<void>;
  logout: () => void;
  getUser: () => User | null;
  isAuthenticated: () => boolean;
}

type AuthStoreType = BaseStore<AuthState & AuthActions>;

const authService = new AuthService(API_BASE_URL);

export const useAuthStore = create<AuthStoreType>((set, get) => ({
  ...createBaseSlice(set),
  user: null,
  token: localStorage.getItem("studypilot_token"),

  login: async (email: string, password: string) => {
    get().setLoading(true);
    get().setError(null);
    try {
      const result = await authService.login(email, password);
      localStorage.setItem("studypilot_token", result.accessToken);
      set({
        token: result.accessToken,
        user: {
          id: result.user.id,
          name: result.user.name,
          email: result.user.email,
          createdAt: new Date(result.user.createdAt),
          role: "student",
        },
      });
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Login failed.");
      throw err;
    } finally {
      get().setLoading(false);
    }
  },

  register: async (name: string, email: string, password: string) => {
    get().setLoading(true);
    get().setError(null);
    try {
      await authService.register({ name, email, password });
      await get().login(email, password);
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Registration failed.");
      throw err;
    } finally {
      get().setLoading(false);
    }
  },

  logout: () => {
    authService.logout();
    set({ user: null, token: null });
  },

  getUser: () => get().user,

  isAuthenticated: () => Boolean(get().token),
}));
