import { BaseService } from "../services/BaseService";
import type { ChatMessage, MessageRole } from "../models/ChatMessage";

interface ChatApiResponse {
  id: string;
  role: string;
  content: string;
  sources: { document_name: string; excerpt: string; score: number | null }[];
  timestamp: string;
  session_id: string;
}

function mapMessage(m: ChatApiResponse): ChatMessage {
  return {
    id: m.id,
    role: m.role as MessageRole,
    content: m.content,
    sources: m.sources.map((s) => ({
      documentName: s.document_name,
      excerpt: s.excerpt,
      score: s.score ?? undefined,
    })),
    timestamp: new Date(m.timestamp),
  };
}

export class ChatService extends BaseService<ChatMessage> {
  constructor(baseUrl: string) {
    super(baseUrl);
  }

  async sendQuery(query: string, sessionId: string): Promise<ChatMessage & { sessionId: string }> {
    try {
      const { data } = await this.httpClient.post<ChatApiResponse>("/chat/query", {
        query,
        session_id: sessionId || undefined,
      });
      return { ...mapMessage(data), sessionId: data.session_id };
    } catch (error) {
      return this.handleError(error);
    }
  }

  async getChatHistory(sessionId: string): Promise<ChatMessage[]> {
    try {
      const { data } = await this.httpClient.get<ChatApiResponse[]>(
        `/chat/history/${sessionId}`
      );
      return data.map(mapMessage);
    } catch (error) {
      return this.handleError(error);
    }
  }

  async clearHistory(sessionId: string): Promise<void> {
    try {
      await this.httpClient.delete(`/chat/history/${sessionId}`);
    } catch (error) {
      return this.handleError(error);
    }
  }
}
