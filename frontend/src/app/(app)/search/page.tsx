"use client";

import { useState } from "react";
import SearchBar from "@/components/search/SearchBar";
import SearchResults from "@/components/search/SearchResults";
import Spinner from "@/components/ui/Spinner";
import { hybridSearch } from "@/lib/api";
import type { SearchResponse } from "@/lib/types";

export default function SearchPage() {
  const [results, setResults] = useState<SearchResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSearch = async (query: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await hybridSearch(query);
      setResults(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Search failed");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col items-center">
      {/* Hero */}
      {!results && !isLoading && (
        <div className="mt-24 mb-8 text-center">
          <h1 className="text-4xl font-bold tracking-tight mb-3">
            Research Intelligence
          </h1>
          <p className="text-[var(--text-secondary)] text-lg max-w-xl">
            Search across documents, entities, and relationships. Get
            AI-synthesized answers with source citations.
          </p>
        </div>
      )}

      {/* Search */}
      <div className={`w-full flex justify-center ${results ? "mt-2" : "mt-4"}`}>
        <SearchBar onSearch={handleSearch} isLoading={isLoading} />
      </div>

      {/* Loading */}
      {isLoading && (
        <div className="mt-12 flex flex-col items-center gap-3">
          <Spinner />
          <span className="text-sm text-[var(--text-muted)]">
            Searching across documents and entities...
          </span>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="mt-8 text-sm text-red-400 bg-red-500/10 border border-red-500/20 rounded-lg px-4 py-3 max-w-3xl">
          {error}
        </div>
      )}

      {/* Results */}
      {results && !isLoading && (
        <div className="mt-8 w-full flex justify-center">
          <SearchResults results={results} />
        </div>
      )}

      {/* Example queries */}
      {!results && !isLoading && (
        <div className="mt-12 max-w-2xl">
          <p className="text-xs font-semibold uppercase tracking-wider text-[var(--text-muted)] mb-3 text-center">
            Example Queries
          </p>
          <div className="grid grid-cols-2 gap-2">
            {[
              "What companies in our portfolio have AI exposure?",
              "Summarize all research on Apple from the last 6 months",
              "How is Microsoft connected to OpenAI?",
              "What's changed for Tesla in the last 24 hours?",
            ].map((q) => (
              <button
                key={q}
                onClick={() => handleSearch(q)}
                className="text-left text-sm text-[var(--text-secondary)] bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-lg px-4 py-3 hover:border-blue-500/30 hover:text-[var(--text-primary)] transition-colors"
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
