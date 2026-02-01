"use client";

import { useRef, useState, useEffect } from "react";
import { sendChatMessage, resumeChat } from "@/lib/api";
import type { ChatMessage as ChatMessageType, ChatSource } from "@/lib/types";
import ChatMessage from "./ChatMessage";
import HITLReview from "./HITLReview";
import Spinner from "@/components/ui/Spinner";

export default function ChatInterface() {
  const [messages, setMessages] = useState<ChatMessageType[]>([]);
  const [input, setInput] = useState("");
  const [threadId, setThreadId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isResuming, setIsResuming] = useState(false);
  const [pendingReview, setPendingReview] = useState<{
    draftAnswer: string;
    sources: ChatSource[];
    confidence: number | null;
    toolsUsed: string[];
  } | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, pendingReview]);

  const handleSend = async () => {
    const query = input.trim();
    if (!query || isLoading) return;

    setInput("");
    const userMsg: ChatMessageType = {
      id: crypto.randomUUID(),
      role: "user",
      content: query,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setIsLoading(true);
    setPendingReview(null);

    try {
      const response = await sendChatMessage(query, threadId ?? undefined);
      setThreadId(response.thread_id);

      if (response.status === "awaiting_review") {
        setPendingReview({
          draftAnswer: response.draft_answer || "",
          sources: response.sources,
          confidence: response.confidence,
          toolsUsed: response.tools_used,
        });
      } else if (response.status === "completed") {
        const assistantMsg: ChatMessageType = {
          id: crypto.randomUUID(),
          role: "assistant",
          content: response.answer || "",
          sources: response.sources,
          tools_used: response.tools_used,
          confidence: response.confidence,
          status: "completed",
          timestamp: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, assistantMsg]);
      } else {
        const errorMsg: ChatMessageType = {
          id: crypto.randomUUID(),
          role: "assistant",
          content: response.answer || "An error occurred while processing your request.",
          status: "completed",
          timestamp: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, errorMsg]);
      }
    } catch (err) {
      const errorMsg: ChatMessageType = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: `Error: ${err instanceof Error ? err.message : "Failed to send message"}`,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleApprove = async (editedAnswer?: string) => {
    if (!threadId || !pendingReview) return;
    setIsResuming(true);

    try {
      const response = await resumeChat(threadId, true, editedAnswer);
      const assistantMsg: ChatMessageType = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: response.final_answer || pendingReview.draftAnswer,
        sources: response.sources.length > 0 ? response.sources : pendingReview.sources,
        tools_used: pendingReview.toolsUsed,
        confidence: pendingReview.confidence,
        status: "completed",
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMsg]);
      setPendingReview(null);
    } catch (err) {
      const errorMsg: ChatMessageType = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: `Error resuming: ${err instanceof Error ? err.message : "Unknown error"}`,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setIsResuming(false);
    }
  };

  const handleReject = async (feedback?: string) => {
    if (!threadId) return;
    setIsResuming(true);

    try {
      await resumeChat(threadId, false, undefined, feedback);
      const systemMsg: ChatMessageType = {
        id: crypto.randomUUID(),
        role: "system",
        content: "Draft answer was rejected.",
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, systemMsg]);
      setPendingReview(null);
    } catch {
      // Still clear the review panel
      setPendingReview(null);
    } finally {
      setIsResuming(false);
    }
  };

  const handleNewChat = () => {
    setMessages([]);
    setThreadId(null);
    setPendingReview(null);
    setInput("");
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Research Agent</h1>
          <p className="text-sm text-[var(--text-secondary)]">
            AI-powered research assistant with document search, entity analysis, and SEC filing access
          </p>
        </div>
        <button
          onClick={handleNewChat}
          className="px-3 py-1.5 text-sm font-medium rounded-lg bg-[var(--bg-secondary)] border border-[var(--border-color)] text-[var(--text-primary)] hover:bg-[var(--bg-tertiary)] transition-colors"
        >
          New Chat
        </button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-auto space-y-4 pb-4">
        {messages.length === 0 && !isLoading && (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <div className="text-5xl mb-4 opacity-20">&#x1F50D;</div>
            <h2 className="text-lg font-semibold text-[var(--text-secondary)] mb-2">
              Ask anything about your research data
            </h2>
            <p className="text-sm text-[var(--text-muted)] max-w-md mb-6">
              The agent will search documents, explore the knowledge graph, and fetch SEC filings to answer your questions.
            </p>
            <div className="grid grid-cols-2 gap-2 max-w-lg">
              {[
                "What are the key findings from recent 10-K filings?",
                "How is Apple connected to its suppliers?",
                "Summarize the latest SEC filings for Tesla",
                "What entities are most mentioned in our documents?",
              ].map((q) => (
                <button
                  key={q}
                  onClick={() => {
                    setInput(q);
                  }}
                  className="text-left text-sm text-[var(--text-secondary)] bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-lg px-3 py-2.5 hover:border-blue-500/30 hover:text-[var(--text-primary)] transition-colors"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg) => (
          <ChatMessage key={msg.id} message={msg} />
        ))}

        {isLoading && (
          <div className="flex justify-start">
            <div className="flex items-center gap-2 bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-xl px-4 py-3">
              <Spinner />
              <span className="text-sm text-[var(--text-muted)]">
                Researching...
              </span>
            </div>
          </div>
        )}

        {pendingReview && (
          <HITLReview
            draftAnswer={pendingReview.draftAnswer}
            sources={pendingReview.sources}
            confidence={pendingReview.confidence}
            toolsUsed={pendingReview.toolsUsed}
            onApprove={handleApprove}
            onReject={handleReject}
            isLoading={isResuming}
          />
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="border-t border-[var(--border-color)] pt-4">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && handleSend()}
            placeholder="Ask a research question..."
            disabled={isLoading || isResuming}
            className="flex-1 bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-lg px-4 py-3 text-sm text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:outline-none focus:border-blue-500/50 disabled:opacity-50"
          />
          <button
            onClick={handleSend}
            disabled={!input.trim() || isLoading || isResuming}
            className="px-6 py-3 text-sm font-medium rounded-lg bg-blue-600 hover:bg-blue-500 text-white transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Send
          </button>
        </div>
        {threadId && (
          <p className="text-[10px] text-[var(--text-muted)] mt-1.5">
            Thread: {threadId}
          </p>
        )}
      </div>
    </div>
  );
}
