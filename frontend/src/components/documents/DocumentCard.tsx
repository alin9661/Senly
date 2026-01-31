import Link from "next/link";
import type { Document } from "@/lib/types";
import Badge from "@/components/ui/Badge";
import { formatDate } from "@/lib/utils";

const statusStyles: Record<string, string> = {
  completed: "bg-green-500/10 text-green-400 border-green-500/20",
  processing: "bg-blue-500/10 text-blue-400 border-blue-500/20",
  pending: "bg-amber-500/10 text-amber-400 border-amber-500/20",
  failed: "bg-red-500/10 text-red-400 border-red-500/20",
};

export default function DocumentCard({ doc }: { doc: Document }) {
  return (
    <Link
      href={`/documents/${doc.id}`}
      className="block rounded-lg border border-[var(--border-color)] bg-[var(--bg-secondary)] p-4 hover:border-[var(--text-muted)] transition-colors"
    >
      <div className="flex items-start justify-between mb-2">
        <h3 className="text-sm font-medium text-[var(--text-primary)] truncate mr-3">
          {doc.title}
        </h3>
        <Badge className={statusStyles[doc.status] ?? ""}>
          {doc.status}
        </Badge>
      </div>
      <div className="flex items-center gap-3 text-xs text-[var(--text-muted)]">
        {doc.file_type && <span className="uppercase">{doc.file_type}</span>}
        {doc.word_count && <span>{doc.word_count.toLocaleString()} words</span>}
        <span>{formatDate(doc.ingested_at)}</span>
      </div>
    </Link>
  );
}
