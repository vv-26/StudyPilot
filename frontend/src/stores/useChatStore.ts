import { create } from "zustand";
import { ChatService } from "../services/ChatService";
import { API_BASE_URL } from "../services";
import type { ChatMessage } from "../models/ChatMessage";
import { createBaseSlice, type BaseStore } from "../stores/BaseStore";

interface ChatState {
  messages: ChatMessage[];
  sessionId: string;
  isTyping: boolean;
}

interface ChatActions {
  sendMessage: (query: string) => Promise<void>;
  loadHistory: () => Promise<void>;
  clearChat: () => void;
  getLastMessage: () => ChatMessage | null;
}

type ChatStoreType = BaseStore<ChatState & ChatActions>;

const chatService = new ChatService(API_BASE_URL);

export const useChatStore = create<ChatStoreType>((set, get) => ({
  ...createBaseSlice(set),
  messages: [],
  sessionId: "",
  isTyping: false,

  sendMessage: async (query: string) => {
    const userMessage: ChatMessage = {
      id: `local-${Date.now()}`,
      role: "user",
      content: query,
      sources: [],
      timestamp: new Date(),
    };
    set((state) => ({ messages: [...state.messages, userMessage] }));
    set({ isTyping: true });
    get().setError(null);

    try {
      const result = await chatService.sendQuery(query, get().sessionId);
      set((state) => ({
        sessionId: result.sessionId,
        messages: [...state.messages, result],
      }));
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Failed to get a response.");
    } finally {
      set({ isTyping: false });
    }
  },

  loadHistory: async () => {
    if (!get().sessionId) return;
    get().setLoading(true);
    try {
      const messages = await chatService.getChatHistory(get().sessionId);
      set({ messages });
    } catch (err) {
      get().setError(err instanceof Error ? err.message : "Failed to load history.");
    } finally {
      get().setLoading(false);
    }
  },

  clearChat: () => {
    if (get().sessionId) {
      chatService.clearHistory(get().sessionId).catch(() => undefined);
    }
    set({ messages: [], sessionId: "" });
  },

  getLastMessage: () => {
    const messages = get().messages;
    return messages.length > 0 ? messages[messages.length - 1] : null;
  },
}));
