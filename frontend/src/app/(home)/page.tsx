"use client";

import AsciiHero from "@/components/home/AsciiHero";
import AsciiStats from "@/components/home/AsciiStats";
import AsciiNavGrid from "@/components/home/AsciiNavGrid";

export default function HomePage() {
  return (
    <div className="max-w-4xl mx-auto flex flex-col items-center gap-12 py-12">
      {/* ASCII Banner */}
      <AsciiHero />

      {/* Live Stats */}
      <AsciiStats />

      {/* Separator */}
      <div
        className="w-full text-[var(--border-color)] text-xs text-center select-none"
        style={{ fontFamily: "var(--font-mono), monospace" }}
      >
        {"─".repeat(60)}
      </div>

      {/* Navigation Cards */}
      <div className="w-full">
        <div
          className="text-[var(--text-muted)] text-xs mb-4"
          style={{ fontFamily: "var(--font-mono), monospace" }}
        >
          <span className="text-[var(--accent-blue)]">//</span> modules.available
        </div>
        <AsciiNavGrid />
      </div>
    </div>
  );
}
