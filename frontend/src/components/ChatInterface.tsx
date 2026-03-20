import { useRef, useState, useEffect, type FormEvent } from "react";
import { Send, Loader2, Trash2 } from "lucide-react";
import ChatMessageComponent from "./ChatMessage";
import { sendMessage } from "../api/client";
import type { ChatMessage } from "../types";

export default function ChatInterface() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | undefined>();
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const text = input.trim();
    if (!text || loading) return;

    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: text }]);
    setLoading(true);

    try {
      const res = await sendMessage(text, sessionId);
      setSessionId(res.session_id);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: res.response,
          meta: {
            category: res.category,
            confidence: res.confidence,
            confidenceLevel: res.confidence_level,
            escalated: res.escalated,
            sources: res.sources,
          },
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Error: ${err instanceof Error ? err.message : "Something went wrong"}`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function handleClear() {
    setMessages([]);
    setSessionId(undefined);
  }

  return (
    <div className="flex h-full flex-col">
      {/* Messages area */}
      <div className="flex-1 overflow-y-auto px-4 py-6">
        <div className="mx-auto max-w-3xl space-y-6">
          {messages.length === 0 && (
            <div className="flex flex-col items-center justify-center gap-3 pt-24 text-center text-gray-400">
              <div className="rounded-full bg-indigo-50 p-4">
                <Send size={28} className="text-indigo-400" />
              </div>
              <p className="text-lg font-medium text-gray-600">
                Multi-Agent Customer Support
              </p>
              <p className="max-w-md text-sm">
                Your message is classified by a <strong>Triage Agent</strong>,
                answered by a <strong>Specialist Agent</strong> with RAG, and
                quality-checked by an <strong>Escalation Agent</strong>.
              </p>
            </div>
          )}

          {messages.map((msg, i) => (
            <ChatMessageComponent key={i} {...msg} />
          ))}

          {loading && (
            <div className="flex items-center gap-2 text-sm text-gray-500">
              <Loader2 size={16} className="animate-spin" />
              Agents are processing your message...
            </div>
          )}
          <div ref={bottomRef} />
        </div>
      </div>

      {/* Input bar */}
      <div className="border-t border-gray-200 bg-white px-4 py-3">
        <form
          onSubmit={handleSubmit}
          className="mx-auto flex max-w-3xl items-center gap-2"
        >
          <button
            type="button"
            onClick={handleClear}
            className="rounded-lg p-2 text-gray-400 transition-colors hover:bg-gray-100 hover:text-gray-600"
            title="Clear conversation"
          >
            <Trash2 size={18} />
          </button>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a billing, technical, or general question..."
            className="flex-1 rounded-xl border border-gray-300 bg-gray-50 px-4 py-2.5 text-sm outline-none transition-colors focus:border-indigo-400 focus:bg-white focus:ring-2 focus:ring-indigo-100"
            disabled={loading}
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="rounded-xl bg-indigo-600 p-2.5 text-white transition-colors hover:bg-indigo-700 disabled:opacity-40"
          >
            {loading ? (
              <Loader2 size={18} className="animate-spin" />
            ) : (
              <Send size={18} />
            )}
          </button>
        </form>

        {sessionId && (
          <p className="mx-auto mt-1 max-w-3xl text-xs text-gray-400">
            Session: {sessionId}
          </p>
        )}
      </div>
    </div>
  );
}
