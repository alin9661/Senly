"use client";

import { useState, useEffect } from "react";

const SENLY_ASCII = `  ____  _____ _   _ _  __   __
 / ___|| ____| \\ | | | \\ \\ / /
 \\___ \\|  _| |  \\| | |  \\ V /
  ___) | |___| |\\  | |___| |
 |____/|_____|_| \\_|_____|_|`;

export default function AsciiHero() {
  const [displayedLines, setDisplayedLines] = useState<string[]>([]);
  const [showTagline, setShowTagline] = useState(false);
  const lines = SENLY_ASCII.split("\n");

  useEffect(() => {
    lines.forEach((_, i) => {
      setTimeout(() => {
        setDisplayedLines((prev) => [...prev, lines[i]]);
      }, i * 120);
    });
    setTimeout(() => setShowTagline(true), lines.length * 120 + 300);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="flex flex-col items-center">
      <pre
        className="text-[var(--accent-blue)] text-sm md:text-base leading-tight select-none"
        style={{ fontFamily: "var(--font-mono), monospace" }}
      >
        {displayedLines.join("\n")}
        {displayedLines.length < lines.length && (
          <span className="animate-blink">_</span>
        )}
      </pre>
      {showTagline && (
        <div
          className="mt-5 text-[var(--text-secondary)] text-sm tracking-widest uppercase animate-fade-in-up"
          style={{ fontFamily: "var(--font-mono), monospace" }}
        >
          <span className="text-[var(--accent-blue)]">&gt;</span> Research
          Intelligence Platform
          <span className="animate-blink">_</span>
        </div>
      )}
    </div>
  );
}
