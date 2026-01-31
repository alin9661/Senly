import { entityTypeColor } from "@/lib/utils";
import type { EntityType } from "@/lib/types";

const types: EntityType[] = [
  "company",
  "person",
  "sector",
  "event",
  "location",
  "product",
];

export default function GraphLegend() {
  return (
    <div className="flex flex-wrap gap-3 text-xs text-[var(--text-secondary)]">
      {types.map((type) => (
        <div key={type} className="flex items-center gap-1.5">
          <span
            className="w-3 h-3 rounded-full"
            style={{ backgroundColor: entityTypeColor(type) }}
          />
          <span className="capitalize">{type}</span>
        </div>
      ))}
    </div>
  );
}
