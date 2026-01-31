"use client";

import { useEffect, useRef, useCallback } from "react";
import * as d3 from "d3";
import type { GraphData, GraphNode, GraphEdge } from "@/lib/types";
import { entityTypeColor } from "@/lib/utils";

interface ForceGraphProps {
  data: GraphData;
  onNodeClick?: (nodeId: string) => void;
  width?: number;
  height?: number;
}

interface SimNode extends d3.SimulationNodeDatum {
  id: string;
  name: string;
  type: string;
  description: string | null;
}

interface SimLink extends d3.SimulationLinkDatum<SimNode> {
  id: string;
  relation_type: string;
  confidence: number;
}

export default function ForceGraph({
  data,
  onNodeClick,
  width = 900,
  height = 600,
}: ForceGraphProps) {
  const svgRef = useRef<SVGSVGElement>(null);

  const render = useCallback(() => {
    if (!svgRef.current || data.nodes.length === 0) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const nodes: SimNode[] = data.nodes.map((n) => ({
      ...n,
      x: undefined,
      y: undefined,
    }));

    const nodeMap = new Map(nodes.map((n) => [n.id, n]));

    const links: SimLink[] = data.edges
      .filter((e) => nodeMap.has(e.source) && nodeMap.has(e.target))
      .map((e) => ({
        id: e.id,
        source: e.source,
        target: e.target,
        relation_type: e.relation_type,
        confidence: e.confidence,
      }));

    // Zoom
    const g = svg.append("g");
    const zoom = d3
      .zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.1, 4])
      .on("zoom", (event) => g.attr("transform", event.transform));
    svg.call(zoom);

    // Simulation
    const simulation = d3
      .forceSimulation(nodes)
      .force(
        "link",
        d3
          .forceLink<SimNode, SimLink>(links)
          .id((d) => d.id)
          .distance(120)
      )
      .force("charge", d3.forceManyBody().strength(-300))
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force("collision", d3.forceCollide().radius(30));

    // Links
    const link = g
      .append("g")
      .selectAll("line")
      .data(links)
      .join("line")
      .attr("stroke", "#3a3a4e")
      .attr("stroke-width", (d) => Math.max(1, d.confidence * 3))
      .attr("stroke-opacity", 0.6);

    // Link labels
    const linkLabel = g
      .append("g")
      .selectAll("text")
      .data(links)
      .join("text")
      .text((d) => d.relation_type.replace("_", " "))
      .attr("font-size", 9)
      .attr("fill", "#71717a")
      .attr("text-anchor", "middle");

    // Nodes
    const node = g
      .append("g")
      .selectAll("g")
      .data(nodes)
      .join("g")
      .attr("cursor", "pointer")
      .call(
        d3
          .drag<SVGGElement, SimNode>()
          .on("start", (event, d) => {
            if (!event.active) simulation.alphaTarget(0.3).restart();
            d.fx = d.x;
            d.fy = d.y;
          })
          .on("drag", (event, d) => {
            d.fx = event.x;
            d.fy = event.y;
          })
          .on("end", (event, d) => {
            if (!event.active) simulation.alphaTarget(0);
            d.fx = null;
            d.fy = null;
          })
      );

    node
      .append("circle")
      .attr("r", 14)
      .attr("fill", (d) => entityTypeColor(d.type as any))
      .attr("stroke", (d) => entityTypeColor(d.type as any))
      .attr("stroke-width", 2)
      .attr("stroke-opacity", 0.3)
      .attr("fill-opacity", 0.8);

    node
      .append("text")
      .text((d) => d.name)
      .attr("x", 18)
      .attr("y", 4)
      .attr("font-size", 11)
      .attr("fill", "#e4e4e7")
      .attr("font-weight", 500);

    node.on("click", (_, d) => {
      if (onNodeClick) onNodeClick(d.id);
    });

    // Hover highlight
    node
      .on("mouseover", function (_, d) {
        d3.select(this).select("circle").attr("stroke-width", 4);
        link.attr("stroke-opacity", (l) =>
          (l.source as SimNode).id === d.id ||
          (l.target as SimNode).id === d.id
            ? 1
            : 0.1
        );
      })
      .on("mouseout", function () {
        d3.select(this).select("circle").attr("stroke-width", 2);
        link.attr("stroke-opacity", 0.6);
      });

    // Tick
    simulation.on("tick", () => {
      link
        .attr("x1", (d) => (d.source as SimNode).x!)
        .attr("y1", (d) => (d.source as SimNode).y!)
        .attr("x2", (d) => (d.target as SimNode).x!)
        .attr("y2", (d) => (d.target as SimNode).y!);

      linkLabel
        .attr("x", (d) => ((d.source as SimNode).x! + (d.target as SimNode).x!) / 2)
        .attr("y", (d) => ((d.source as SimNode).y! + (d.target as SimNode).y!) / 2);

      node.attr("transform", (d) => `translate(${d.x},${d.y})`);
    });

    return () => simulation.stop();
  }, [data, width, height, onNodeClick]);

  useEffect(() => {
    render();
  }, [render]);

  return (
    <svg
      ref={svgRef}
      width={width}
      height={height}
      className="bg-[var(--bg-primary)] rounded-xl border border-[var(--border-color)]"
    />
  );
}
