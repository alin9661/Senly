"use client";

import Link from "next/link";
import type { SearchResponse } from "@/lib/types";
import Card from "@/components/ui/Card";
import Badge from "@/components/ui/Badge";
import SourceCitation from "./SourceCitation";
import { entityTypeBg } from "@/lib/utils";

export default function SearchResults({
  results,
}: {
  results: SearchResponse;
}) {
  return (
    <div className="w-full max-w-3xl space-y-6">
      {/* Synthesized Answer */}
      <Card>
        <div className="flex items-center gap-2 mb-3">
          <div className="w-6 h-6 rounded-md bg-blue-600 flex items-center justify-center">
            <svg className="w-3.5 h-3.5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
          </div>
          <span className="text-sm font-semibold">AI Answer</span>
          <span className="text-xs text-[var(--text-muted)]">
            {results.latency_ms}ms
          </span>
        </div>
        <div className="text-sm text-[var(--text-secondary)] leading-relaxed whitespace-pre-wrap">
          {results.answer}
        </div>
      </Card>

      {/* Related Entities */}
      {results.entities_found.length > 0 && (
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[var(--text-muted)] mb-3">
            Related Entities
          </h3>
          <div className="flex flex-wrap gap-2">
            {results.entities_found.map((entity) => (
              <Link key={entity.id} href={`/entities/${entity.id}`}>
                <Badge className={entityTypeBg(entity.entity_type)}>
                  {entity.name}
                </Badge>
              </Link>
            ))}
          </div>
        </div>
      )}

      {/* Source Citations */}
      {results.sources.length > 0 && (
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[var(--text-muted)] mb-3">
            Sources ({results.sources.length})
          </h3>
          <div className="space-y-2">
            {results.sources.map((citation) => (
              <SourceCitation key={citation.index} citation={citation} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
