import type { ChatMessage as ChatMessageType } from "@/lib/types";

const toolLabels: Record<string, string> = {
  search_documents: "Document Search",
  search_entities: "Entity Lookup",
  query_knowledge_graph: "Knowledge Graph",
  fetch_sec_filing: "SEC Filing",
  summarize_text: "Summarization",
};

export default function ChatMessage({ message }: { message: ChatMessageType }) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-3xl rounded-xl px-4 py-3 ${
          isUser
            ? "bg-blue-600 text-white"
            : "bg-[var(--bg-secondary)] border border-[var(--border-color)] text-[var(--text-primary)]"
        }`}
      >
        {/* Tool badges */}
        {!isUser && message.tools_used && message.tools_used.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mb-2">
            {message.tools_used.map((tool) => (
              <span
                key={tool}
                className="text-[10px] font-medium px-2 py-0.5 rounded-full bg-blue-500/10 text-blue-400 border border-blue-500/20"
              >
                {toolLabels[tool] || tool}
              </span>
            ))}
          </div>
        )}

        {/* Content */}
        <div className="text-sm leading-relaxed whitespace-pre-wrap">
          {message.content}
        </div>

        {/* Confidence */}
        {!isUser && message.confidence != null && message.confidence > 0 && (
          <div className="mt-2 flex items-center gap-2">
            <div className="h-1 flex-1 rounded-full bg-[var(--bg-tertiary)] max-w-24">
              <div
                className={`h-1 rounded-full ${
                  message.confidence >= 0.7
                    ? "bg-green-500"
                    : message.confidence >= 0.4
                    ? "bg-yellow-500"
                    : "bg-red-500"
                }`}
                style={{ width: `${message.confidence * 100}%` }}
              />
            </div>
            <span className="text-[10px] text-[var(--text-muted)]">
              {Math.round(message.confidence * 100)}% confidence
            </span>
          </div>
        )}

        {/* Sources */}
        {!isUser && message.sources && message.sources.length > 0 && (
          <div className="mt-3 pt-2 border-t border-[var(--border-color)]">
            <p className="text-[10px] font-semibold uppercase tracking-wider text-[var(--text-muted)] mb-1.5">
              Sources
            </p>
            <div className="space-y-1">
              {message.sources.map((source) => (
                <div
                  key={source.index}
                  className="text-xs text-[var(--text-secondary)] bg-[var(--bg-tertiary)] rounded px-2 py-1.5"
                >
                  <span className="text-blue-400 font-medium">[{source.index}]</span>{" "}
                  {source.title}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
