import Link from "next/link";
import type { Entity } from "@/lib/types";
import Badge from "@/components/ui/Badge";
import { entityTypeBg, timeAgo, truncate } from "@/lib/utils";

export default function EntityCard({ entity }: { entity: Entity }) {
  return (
    <Link
      href={`/entities/${entity.id}`}
      className="block rounded-lg border border-[var(--border-color)] bg-[var(--bg-secondary)] p-4 hover:border-[var(--text-muted)] transition-colors"
    >
      <div className="flex items-start justify-between mb-2">
        <h3 className="text-sm font-medium text-[var(--text-primary)]">
          {entity.name}
        </h3>
        <Badge className={entityTypeBg(entity.entity_type)}>
          {entity.entity_type}
        </Badge>
      </div>
      {entity.description && (
        <p className="text-xs text-[var(--text-secondary)] mb-2">
          {truncate(entity.description, 120)}
        </p>
      )}
      <span className="text-xs text-[var(--text-muted)]">
        {timeAgo(entity.updated_at)}
      </span>
    </Link>
  );
}
