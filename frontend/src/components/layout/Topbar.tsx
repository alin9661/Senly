"use client";

import { useState, useEffect } from "react";
import { getDashboardStats } from "@/lib/api";
import type { DashboardStats } from "@/lib/types";

export default function Topbar() {
  const [stats, setStats] = useState<DashboardStats | null>(null);

  useEffect(() => {
    getDashboardStats().then(setStats).catch(() => {});
  }, []);

  return (
    <header className="h-14 flex items-center justify-between px-6 border-b border-[var(--border-color)] bg-[var(--bg-secondary)]">
      <div className="text-sm text-[var(--text-muted)]">
        Research Intelligence Platform
      </div>

      {stats && (
        <div className="flex items-center gap-5 text-xs text-[var(--text-secondary)]">
          <div className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-green-500" />
            <span>{stats.total_documents} docs</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-blue-500" />
            <span>{stats.total_entities} entities</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-purple-500" />
            <span>{stats.total_relationships} relationships</span>
          </div>
        </div>
      )}
    </header>
  );
}
