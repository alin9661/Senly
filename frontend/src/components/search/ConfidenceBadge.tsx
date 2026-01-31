import { confidenceColor } from "@/lib/utils";

export default function ConfidenceBadge({
  confidence,
}: {
  confidence: number;
}) {
  const pct = Math.round(confidence * 100);
  const color = confidenceColor(confidence);

  return (
    <span
      className={`inline-flex items-center gap-1 text-xs font-medium ${color}`}
    >
      <span className="w-1.5 h-1.5 rounded-full bg-current" />
      {pct}%
    </span>
  );
}
