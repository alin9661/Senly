"use client";

import { useState, useEffect } from "react";
import { getDashboardStats } from "@/lib/api";
import type { DashboardStats } from "@/lib/types";

export default function AsciiStats() {
  const [stats, setStats] = useState<DashboardStats | null>(null);

  useEffect(() => {
    getDashboardStats().then(setStats).catch(() => {});
  }, []);

  if (!stats) return null;

  const items = [
    { label: "DOCUMENTS", value: stats.total_documents, color: "text-blue-400" },
    { label: "ENTITIES", value: stats.total_entities, color: "text-purple-400" },
    { label: "RELATIONS", value: stats.total_relationships, color: "text-amber-400" },
  ];

  return (
    <div style={{ fontFamily: "var(--font-mono), monospace" }} className="text-xs">
      <div className="text-[var(--text-muted)] mb-3">
        <span className="text-[var(--accent-blue)]">//</span> system.status
      </div>
      <div className="flex gap-10">
        {items.map((item) => (
          <div key={item.label} className="flex flex-col gap-1">
            <span className="text-[var(--text-muted)] tracking-wider text-[10px]">
              {item.label}
            </span>
            <span className={`text-2xl font-bold ${item.color}`}>
              {item.value.toLocaleString()}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
