import type { EntityType } from "./types";

export function entityTypeColor(type: EntityType): string {
  const colors: Record<EntityType, string> = {
    company: "#3b82f6",
    person: "#22c55e",
    sector: "#f59e0b",
    event: "#a855f7",
    location: "#06b6d4",
    product: "#ef4444",
  };
  return colors[type] ?? "#71717a";
}

export function entityTypeBg(type: EntityType): string {
  const colors: Record<EntityType, string> = {
    company: "bg-blue-500/10 text-blue-400 border-blue-500/20",
    person: "bg-green-500/10 text-green-400 border-green-500/20",
    sector: "bg-amber-500/10 text-amber-400 border-amber-500/20",
    event: "bg-purple-500/10 text-purple-400 border-purple-500/20",
    location: "bg-cyan-500/10 text-cyan-400 border-cyan-500/20",
    product: "bg-red-500/10 text-red-400 border-red-500/20",
  };
  return colors[type] ?? "bg-zinc-500/10 text-zinc-400 border-zinc-500/20";
}

export function confidenceColor(confidence: number): string {
  if (confidence >= 0.8) return "text-green-400";
  if (confidence >= 0.5) return "text-amber-400";
  return "text-red-400";
}

export function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

export function timeAgo(iso: string): string {
  const seconds = Math.floor(
    (Date.now() - new Date(iso).getTime()) / 1000
  );
  if (seconds < 60) return "just now";
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
  return `${Math.floor(seconds / 86400)}d ago`;
}

export function truncate(text: string, maxLen: number): string {
  if (text.length <= maxLen) return text;
  return text.slice(0, maxLen) + "...";
}
