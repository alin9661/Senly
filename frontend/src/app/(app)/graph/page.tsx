"use client";

import { useState, useEffect } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { getGraph, getNeighborhood } from "@/lib/api";
import type { GraphData } from "@/lib/types";
import ForceGraph from "@/components/graph/ForceGraph";
import GraphLegend from "@/components/graph/GraphLegend";
import Spinner from "@/components/ui/Spinner";

export default function GraphPage() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const entityId = searchParams.get("entity");

  const [graphData, setGraphData] = useState<GraphData | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    setIsLoading(true);
    const fetchData = entityId
      ? getNeighborhood(entityId, 2)
      : getGraph({ limit: 200 });

    fetchData
      .then(setGraphData)
      .catch(console.error)
      .finally(() => setIsLoading(false));
  }, [entityId]);

  const handleNodeClick = (nodeId: string) => {
    router.push(`/entities/${nodeId}`);
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">
            Graph Explorer
          </h1>
          <p className="text-sm text-[var(--text-secondary)] mt-1">
            Visualize entity relationships. Click a node to view details.
          </p>
        </div>
        <GraphLegend />
      </div>

      {isLoading ? (
        <div className="flex justify-center py-24">
          <Spinner size="lg" />
        </div>
      ) : !graphData || graphData.nodes.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-24 text-[var(--text-muted)]">
          <svg
            className="w-16 h-16 mb-4"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1}
              d="M7 11a4 4 0 100-8 4 4 0 000 8zm10 4a4 4 0 100-8 4 4 0 000 8zm-7 6a4 4 0 100-8 4 4 0 000 8z"
            />
          </svg>
          <p>No entities to visualize yet.</p>
          <p className="text-xs mt-1">
            Upload documents to build the knowledge graph.
          </p>
        </div>
      ) : (
        <ForceGraph
          data={graphData}
          onNodeClick={handleNodeClick}
          width={1100}
          height={650}
        />
      )}

      {graphData && graphData.nodes.length > 0 && (
        <div className="text-xs text-[var(--text-muted)]">
          {graphData.nodes.length} nodes, {graphData.edges.length} edges
        </div>
      )}
    </div>
  );
}
