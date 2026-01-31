"use client";

import { useState, useEffect } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import {
  getEntity,
  getEntityRelationships,
  getEntityDocuments,
} from "@/lib/api";
import type { Entity, Relationship, Document } from "@/lib/types";
import Card from "@/components/ui/Card";
import Badge from "@/components/ui/Badge";
import Spinner from "@/components/ui/Spinner";
import ConfidenceBadge from "@/components/search/ConfidenceBadge";
import { entityTypeBg, formatDate } from "@/lib/utils";

export default function EntityDetailPage() {
  const params = useParams();
  const id = params.id as string;
  const [entity, setEntity] = useState<Entity | null>(null);
  const [relationships, setRelationships] = useState<Relationship[]>([]);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      getEntity(id),
      getEntityRelationships(id),
      getEntityDocuments(id),
    ])
      .then(([entityData, relData, docData]) => {
        setEntity(entityData);
        setRelationships(relData);
        setDocuments(docData);
      })
      .catch(console.error)
      .finally(() => setIsLoading(false));
  }, [id]);

  if (isLoading) {
    return (
      <div className="flex justify-center py-24">
        <Spinner size="lg" />
      </div>
    );
  }

  if (!entity) {
    return (
      <div className="text-center py-24 text-[var(--text-muted)]">
        Entity not found
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <Link
          href="/entities"
          className="text-xs text-[var(--text-muted)] hover:text-[var(--text-secondary)] mb-2 inline-block"
        >
          &larr; Back to Entities
        </Link>
        <div className="flex items-center gap-3">
          <h1 className="text-2xl font-bold tracking-tight">{entity.name}</h1>
          <Badge className={entityTypeBg(entity.entity_type)}>
            {entity.entity_type}
          </Badge>
        </div>
        {entity.description && (
          <p className="text-sm text-[var(--text-secondary)] mt-2 max-w-2xl">
            {entity.description}
          </p>
        )}
      </div>

      <div className="grid grid-cols-3 gap-6">
        {/* Relationships */}
        <div className="col-span-2">
          <Card>
            <h2 className="text-sm font-semibold mb-4">
              Relationships ({relationships.length})
            </h2>
            {relationships.length === 0 ? (
              <p className="text-xs text-[var(--text-muted)]">
                No relationships found
              </p>
            ) : (
              <div className="space-y-2">
                {relationships.map((rel) => {
                  const isSource = rel.source_id === id;
                  const otherName = isSource
                    ? rel.target_entity_name
                    : rel.source_entity_name;
                  const otherId = isSource
                    ? rel.target_id
                    : rel.source_id;

                  return (
                    <div
                      key={rel.id}
                      className="flex items-center justify-between py-2 border-b border-[var(--border-color)] last:border-0"
                    >
                      <div className="flex items-center gap-2">
                        <span className="text-xs px-2 py-0.5 rounded bg-[var(--bg-tertiary)] text-[var(--text-muted)] font-mono">
                          {rel.relation_type.replace("_", " ")}
                        </span>
                        <Link
                          href={`/entities/${otherId}`}
                          className="text-sm text-blue-400 hover:underline"
                        >
                          {otherName || otherId}
                        </Link>
                      </div>
                      <ConfidenceBadge confidence={rel.confidence} />
                    </div>
                  );
                })}
              </div>
            )}
          </Card>
        </div>

        {/* Sidebar: Documents */}
        <div>
          <Card>
            <h2 className="text-sm font-semibold mb-3">
              Documents ({documents.length})
            </h2>
            {documents.length === 0 ? (
              <p className="text-xs text-[var(--text-muted)]">
                No documents found
              </p>
            ) : (
              <div className="space-y-2">
                {documents.map((doc) => (
                  <Link
                    key={doc.id}
                    href={`/documents/${doc.id}`}
                    className="block text-sm text-blue-400 hover:underline truncate"
                  >
                    {doc.title}
                    <span className="text-xs text-[var(--text-muted)] ml-1">
                      {formatDate(doc.ingested_at)}
                    </span>
                  </Link>
                ))}
              </div>
            )}
          </Card>

          <Card className="mt-4">
            <h2 className="text-sm font-semibold mb-3">Actions</h2>
            <Link
              href={`/graph?entity=${id}`}
              className="text-sm text-blue-400 hover:underline block"
            >
              View in Graph Explorer
            </Link>
          </Card>
        </div>
      </div>
    </div>
  );
}
