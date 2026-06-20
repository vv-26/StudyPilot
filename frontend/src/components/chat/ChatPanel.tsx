import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react";
import { Send, BookOpen, Bot, User as UserIcon } from "lucide-react";
import { BasePanel } from "../../components/common/BasePanel";
import { EmptyState } from "../../components/common/Feedback";
import { useChatStore } from "../../stores/useChatStore";
import type { ChatMessage } from "../../models/ChatMessage";

function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";
  return (
    <div className={`flex gap-3 ${isUser ? "justify-end" : "justify-start"}`}>
      {!isUser && (
        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-brand-100 text-brand-600">
          <Bot size={16} />
        </div>
      )}
      <div className={`max-w-[75%] ${isUser ? "order-1" : ""}`}>
        <div
          className={`rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
            isUser
              ? "bg-brand-600 text-white"
              : "border border-slate-200 bg-white text-slate-800"
          }`}
        >
          {message.content}
        </div>
        {message.sources.length > 0 && (
          <div className="mt-2 space-y-1.5">
            {message.sources.map((source, i) => (
              <div
                key={i}
                className="flex items-start gap-2 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-600"
              >
                <BookOpen size={13} className="mt-0.5 shrink-0 text-slate-400" />
                <div>
                  <p className="font-medium text-slate-700">{source.documentName}</p>
                  <p className="mt-0.5 text-slate-500">{source.excerpt}</p>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
      {isUser && (
        <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-slate-200 text-slate-600">
          <UserIcon size={16} />
        </div>
      )}
    </div>
  );
}

export function ChatPanel() {
  const { messages, isTyping, error, sendMessage } = useChatStore();
  const [inputText, setInputText] = useState("");
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  function scrollToBottom() {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }

  async function handleSubmit(e?: FormEvent) {
    e?.preventDefault();
    const text = inputText.trim();
    if (!text || isTyping) return;
    setInputText("");
    await sendMessage(text);
  }

  function handleKeyDown(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      void handleSubmit();
    }
  }

  return (
    <BasePanel
      title="Ask StudyPilot"
      description="Get answers grounded in your uploaded notes, with source citations."
      error={error}
    >
      <div className="flex h-full flex-col">
        <div ref={scrollRef} className="flex-1 space-y-4 overflow-y-auto pb-4 pr-1">
          {messages.length === 0 ? (
            <EmptyState
              title="No questions yet"
              description="Ask anything about your uploaded study materials — StudyPilot will cite the relevant sections."
              icon={<Bot size={28} />}
            />
          ) : (
            messages.map((msg) => <MessageBubble key={msg.id} message={msg} />)
          )}
          {isTyping && (
            <div className="flex items-center gap-2 text-sm text-slate-400">
              <Bot size={16} />
              <span className="animate-pulse">StudyPilot is thinking…</span>
            </div>
          )}
        </div>

        <form onSubmit={handleSubmit} className="mt-2 flex items-end gap-2 border-t border-slate-200 pt-3">
          <textarea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a doubt about your study material…"
            rows={1}
            className="flex-1 resize-none rounded-xl border border-slate-300 px-3 py-2.5 text-sm focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-100"
          />
          <button
            type="submit"
            disabled={!inputText.trim() || isTyping}
            className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-brand-600 text-white transition-colors hover:bg-brand-700 disabled:cursor-not-allowed disabled:opacity-40"
          >
            <Send size={16} />
          </button>
        </form>
      </div>
    </BasePanel>
  );
}
