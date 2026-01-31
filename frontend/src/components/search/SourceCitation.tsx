import Link from "next/link";
import type { SourceCitation as SourceCitationType } from "@/lib/types";
import ConfidenceBadge from "./ConfidenceBadge";
import { truncate } from "@/lib/utils";

export default function SourceCitation({
  citation,
}: {
  citation: SourceCitationType;
}) {
  return (
    <div className="rounded-lg border border-[var(--border-color)] bg-[var(--bg-tertiary)] p-3">
      <div className="flex items-center justify-between mb-2">
        <Link
          href={`/documents/${citation.document_id}`}
          className="text-sm font-medium text-blue-400 hover:underline"
        >
          [{citation.index}] {citation.document_title}
        </Link>
        <ConfidenceBadge confidence={citation.confidence} />
      </div>
      <p className="text-xs text-[var(--text-secondary)] leading-relaxed">
        {truncate(citation.chunk_content, 200)}
      </p>
    </div>
  );
}
