import { AlertTriangle, Bot, User, Info } from "lucide-react";
import type { ChatMessage as ChatMsg } from "../types";

const categoryColors: Record<string, string> = {
  billing: "bg-emerald-100 text-emerald-800",
  technical: "bg-blue-100 text-blue-800",
  general: "bg-gray-100 text-gray-700",
};

const confidenceColors: Record<string, string> = {
  high: "text-emerald-600",
  medium: "text-amber-600",
  low: "text-red-600",
};

export default function ChatMessage({ role, content, meta }: ChatMsg) {
  const isUser = role === "user";

  return (
    <div className={`flex gap-3 ${isUser ? "flex-row-reverse" : ""}`}>
      <div
        className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full ${
          isUser ? "bg-indigo-600" : "bg-gray-200"
        }`}
      >
        {isUser ? (
          <User size={16} className="text-white" />
        ) : (
          <Bot size={16} className="text-gray-700" />
        )}
      </div>

      <div className={`max-w-[75%] space-y-2 ${isUser ? "text-right" : ""}`}>
        <div
          className={`inline-block rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
            isUser
              ? "rounded-tr-md bg-indigo-600 text-white"
              : "rounded-tl-md bg-white text-gray-800 shadow-sm ring-1 ring-gray-200"
          }`}
        >
          <p className="whitespace-pre-wrap">{content}</p>
        </div>

        {meta && !isUser && (
          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span
              className={`rounded-full px-2 py-0.5 font-medium ${
                categoryColors[meta.category] ?? categoryColors.general
              }`}
            >
              {meta.category}
            </span>
            <span
              className={`font-medium ${
                confidenceColors[meta.confidenceLevel] ??
                confidenceColors.medium
              }`}
            >
              {(meta.confidence * 100).toFixed(0)}% confidence
            </span>
            {meta.escalated && (
              <span className="flex items-center gap-1 font-medium text-amber-600">
                <AlertTriangle size={12} />
                Escalated
              </span>
            )}
            {meta.sources.length > 0 && (
              <span className="flex items-center gap-1 text-gray-500">
                <Info size={12} />
                {meta.sources.length} source{meta.sources.length > 1 && "s"}
              </span>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
