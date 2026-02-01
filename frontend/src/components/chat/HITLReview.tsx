"use client";

import { useState } from "react";
import type { ChatSource } from "@/lib/types";

interface HITLReviewProps {
  draftAnswer: string;
  sources: ChatSource[];
  confidence: number | null;
  toolsUsed: string[];
  onApprove: (editedAnswer?: string) => void;
  onReject: (feedback?: string) => void;
  isLoading: boolean;
}

export default function HITLReview({
  draftAnswer,
  sources,
  confidence,
  toolsUsed,
  onApprove,
  onReject,
  isLoading,
}: HITLReviewProps) {
  const [editedAnswer, setEditedAnswer] = useState(draftAnswer);
  const [isEditing, setIsEditing] = useState(false);
  const hasEdits = editedAnswer !== draftAnswer;

  return (
    <div className="border border-yellow-500/30 bg-yellow-500/5 rounded-xl p-4">
      <div className="flex items-center gap-2 mb-3">
        <div className="w-2 h-2 rounded-full bg-yellow-500 animate-pulse" />
        <span className="text-sm font-semibold text-yellow-400">
          Awaiting Your Review
        </span>
        {confidence != null && (
          <span className="text-xs text-[var(--text-muted)] ml-auto">
            {Math.round(confidence * 100)}% confidence
          </span>
        )}
      </div>

      {/* Tools used */}
      {toolsUsed.length > 0 && (
        <div className="flex flex-wrap gap-1.5 mb-3">
          {toolsUsed.map((tool) => (
            <span
              key={tool}
              className="text-[10px] font-medium px-2 py-0.5 rounded-full bg-blue-500/10 text-blue-400 border border-blue-500/20"
            >
              {tool}
            </span>
          ))}
        </div>
      )}

      {/* Draft answer */}
      <div className="mb-3">
        {isEditing ? (
          <textarea
            value={editedAnswer}
            onChange={(e) => setEditedAnswer(e.target.value)}
            className="w-full min-h-48 bg-[var(--bg-primary)] border border-[var(--border-color)] rounded-lg p-3 text-sm text-[var(--text-primary)] focus:outline-none focus:border-blue-500/50 resize-y"
          />
        ) : (
          <div className="text-sm text-[var(--text-primary)] leading-relaxed whitespace-pre-wrap bg-[var(--bg-secondary)] rounded-lg p-3 border border-[var(--border-color)]">
            {draftAnswer}
          </div>
        )}
      </div>

      {/* Sources */}
      {sources.length > 0 && (
        <div className="mb-4">
          <p className="text-[10px] font-semibold uppercase tracking-wider text-[var(--text-muted)] mb-1.5">
            Sources Referenced
          </p>
          <div className="space-y-1">
            {sources.map((source) => (
              <div
                key={source.index}
                className="text-xs text-[var(--text-secondary)] bg-[var(--bg-tertiary)] rounded px-2 py-1.5"
              >
                <span className="text-blue-400 font-medium">[{source.index}]</span>{" "}
                {source.title}
                {source.score > 0 && (
                  <span className="text-[var(--text-muted)] ml-2">
                    ({Math.round(source.score * 100)}% relevance)
                  </span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Actions */}
      <div className="flex items-center gap-2">
        <button
          onClick={() => onApprove(hasEdits ? editedAnswer : undefined)}
          disabled={isLoading}
          className="px-4 py-2 text-sm font-medium rounded-lg bg-green-600 hover:bg-green-500 text-white transition-colors disabled:opacity-50"
        >
          {hasEdits ? "Approve Edited" : "Approve"}
        </button>
        <button
          onClick={() => setIsEditing(!isEditing)}
          disabled={isLoading}
          className="px-4 py-2 text-sm font-medium rounded-lg bg-[var(--bg-secondary)] border border-[var(--border-color)] text-[var(--text-primary)] hover:bg-[var(--bg-tertiary)] transition-colors disabled:opacity-50"
        >
          {isEditing ? "Preview" : "Edit"}
        </button>
        <button
          onClick={() => onReject("Answer rejected by user")}
          disabled={isLoading}
          className="px-4 py-2 text-sm font-medium rounded-lg text-red-400 hover:bg-red-500/10 transition-colors disabled:opacity-50 ml-auto"
        >
          Reject
        </button>
      </div>
    </div>
  );
}
