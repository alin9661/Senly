"use client";

import { useState, useEffect } from "react";
import {
  getDashboardStats,
  getDashboardFreshness,
  getDashboardQuality,
} from "@/lib/api";
import type { DashboardStats } from "@/lib/types";
import Card from "@/components/ui/Card";
import Spinner from "@/components/ui/Spinner";

interface FreshnessEntry {
  source: string;
  total: number;
  oldest_days: number | null;
  newest_days: number | null;
}

interface QualityData {
  avg_relationship_confidence: number;
  entity_description_coverage: number;
  total_entities: number;
  entities_with_description: number;
}

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [freshness, setFreshness] = useState<FreshnessEntry[]>([]);
  const [quality, setQuality] = useState<QualityData | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      getDashboardStats(),
      getDashboardFreshness(),
      getDashboardQuality(),
    ])
      .then(([s, f, q]) => {
        setStats(s);
        setFreshness(f);
        setQuality(q);
      })
      .catch(console.error)
      .finally(() => setIsLoading(false));
  }, []);

  if (isLoading) {
    return (
      <div className="flex justify-center py-24">
        <Spinner size="lg" />
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Dashboard</h1>
        <p className="text-sm text-[var(--text-secondary)] mt-1">
          Data quality, freshness, and system metrics.
        </p>
      </div>

      {/* Stats Cards */}
      {stats && (
        <div className="grid grid-cols-5 gap-4">
          {[
            {
              label: "Documents",
              value: stats.total_documents,
              color: "text-blue-400",
            },
            {
              label: "Processed",
              value: stats.processed_documents,
              color: "text-green-400",
            },
            {
              label: "Failed",
              value: stats.failed_documents,
              color: "text-red-400",
            },
            {
              label: "Entities",
              value: stats.total_entities,
              color: "text-purple-400",
            },
            {
              label: "Relationships",
              value: stats.total_relationships,
              color: "text-amber-400",
            },
          ].map((stat) => (
            <Card key={stat.label}>
              <p className="text-xs text-[var(--text-muted)] uppercase tracking-wider">
                {stat.label}
              </p>
              <p className={`text-2xl font-bold mt-1 ${stat.color}`}>
                {stat.value}
              </p>
            </Card>
          ))}
        </div>
      )}

      <div className="grid grid-cols-2 gap-6">
        {/* Freshness Table */}
        <Card>
          <h2 className="text-sm font-semibold mb-4">Data Freshness</h2>
          {freshness.length === 0 ? (
            <p className="text-xs text-[var(--text-muted)]">
              No processed documents yet
            </p>
          ) : (
            <table className="w-full text-xs">
              <thead>
                <tr className="text-[var(--text-muted)] border-b border-[var(--border-color)]">
                  <th className="text-left pb-2">Source</th>
                  <th className="text-right pb-2">Count</th>
                  <th className="text-right pb-2">Newest</th>
                  <th className="text-right pb-2">Oldest</th>
                </tr>
              </thead>
              <tbody>
                {freshness.map((entry) => (
                  <tr
                    key={entry.source}
                    className="border-b border-[var(--border-color)] last:border-0"
                  >
                    <td className="py-2 uppercase font-medium">
                      {entry.source}
                    </td>
                    <td className="py-2 text-right">{entry.total}</td>
                    <td className="py-2 text-right">
                      {entry.newest_days != null
                        ? `${entry.newest_days}d`
                        : "—"}
                    </td>
                    <td className="py-2 text-right">
                      {entry.oldest_days != null
                        ? `${entry.oldest_days}d`
                        : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </Card>

        {/* Quality Metrics */}
        <Card>
          <h2 className="text-sm font-semibold mb-4">Quality Metrics</h2>
          {quality ? (
            <div className="space-y-4">
              <div>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-[var(--text-muted)]">
                    Avg Relationship Confidence
                  </span>
                  <span className="font-medium">
                    {(quality.avg_relationship_confidence * 100).toFixed(1)}%
                  </span>
                </div>
                <div className="w-full h-2 bg-[var(--bg-tertiary)] rounded-full">
                  <div
                    className="h-2 bg-green-500 rounded-full"
                    style={{
                      width: `${quality.avg_relationship_confidence * 100}%`,
                    }}
                  />
                </div>
              </div>
              <div>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-[var(--text-muted)]">
                    Entity Description Coverage
                  </span>
                  <span className="font-medium">
                    {(quality.entity_description_coverage * 100).toFixed(1)}%
                  </span>
                </div>
                <div className="w-full h-2 bg-[var(--bg-tertiary)] rounded-full">
                  <div
                    className="h-2 bg-blue-500 rounded-full"
                    style={{
                      width: `${quality.entity_description_coverage * 100}%`,
                    }}
                  />
                </div>
              </div>
              <div className="text-xs text-[var(--text-muted)] pt-2">
                {quality.entities_with_description} of {quality.total_entities}{" "}
                entities have descriptions
              </div>
            </div>
          ) : (
            <p className="text-xs text-[var(--text-muted)]">
              No quality data available
            </p>
          )}
        </Card>
      </div>
    </div>
  );
}
