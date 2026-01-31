"use client";

import { useState, useEffect } from "react";
import { listEntities } from "@/lib/api";
import type { Entity, EntityType } from "@/lib/types";
import EntityCard from "@/components/entities/EntityCard";
import Button from "@/components/ui/Button";
import Spinner from "@/components/ui/Spinner";

const entityTypes: (EntityType | "all")[] = [
  "all",
  "company",
  "person",
  "sector",
  "event",
  "location",
  "product",
];

export default function EntitiesPage() {
  const [entities, setEntities] = useState<Entity[]>([]);
  const [total, setTotal] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [filter, setFilter] = useState<EntityType | "all">("all");
  const [search, setSearch] = useState("");

  useEffect(() => {
    setIsLoading(true);
    listEntities({
      entity_type: filter === "all" ? undefined : filter,
      search: search || undefined,
      limit: 50,
    })
      .then((data) => {
        setEntities(data.items);
        setTotal(data.total);
      })
      .catch(console.error)
      .finally(() => setIsLoading(false));
  }, [filter, search]);

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Entities</h1>
        <p className="text-sm text-[var(--text-secondary)] mt-1">
          Companies, people, sectors, and more extracted from your documents.
        </p>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-3">
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search entities..."
          className="flex-1 max-w-sm px-3 py-2 rounded-lg border border-[var(--border-color)] bg-[var(--bg-secondary)] text-sm text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:outline-none focus:border-blue-500/50"
        />
        <div className="flex gap-1">
          {entityTypes.map((type) => (
            <Button
              key={type}
              variant={filter === type ? "primary" : "ghost"}
              size="sm"
              onClick={() => setFilter(type)}
            >
              {type === "all" ? "All" : type.charAt(0).toUpperCase() + type.slice(1)}
            </Button>
          ))}
        </div>
      </div>

      {/* Results */}
      <div>
        <p className="text-xs text-[var(--text-muted)] mb-3">
          {total} entit{total !== 1 ? "ies" : "y"}
        </p>

        {isLoading ? (
          <div className="flex justify-center py-12">
            <Spinner />
          </div>
        ) : entities.length === 0 ? (
          <p className="text-sm text-[var(--text-muted)] text-center py-12">
            No entities found. Upload documents to extract entities.
          </p>
        ) : (
          <div className="grid grid-cols-2 gap-3">
            {entities.map((entity) => (
              <EntityCard key={entity.id} entity={entity} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
