export type MessageRole = "user" | "assistant";

export interface SourceRef {
  documentName: string;
  excerpt: string;
  score?: number;
}

export interface ChatMessage {
  id: string;
  role: MessageRole;
  content: string;
  sources: SourceRef[];
  timestamp: Date;
}
