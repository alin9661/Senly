"use client";

import { useState, useEffect } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { getDocument, getDocumentEntities } from "@/lib/api";
import type { DocumentDetail, EntityBrief } from "@/lib/types";
import Card from "@/components/ui/Card";
import Badge from "@/components/ui/Badge";
import Spinner from "@/components/ui/Spinner";
import { entityTypeBg, formatDate } from "@/lib/utils";

export default function DocumentDetailPage() {
  const params = useParams();
  const id = params.id as string;
  const [doc, setDoc] = useState<DocumentDetail | null>(null);
  const [entities, setEntities] = useState<EntityBrief[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    Promise.all([getDocument(id), getDocumentEntities(id)])
      .then(([docData, entityData]) => {
        setDoc(docData);
        setEntities(entityData);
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

  if (!doc) {
    return (
      <div className="text-center py-24 text-[var(--text-muted)]">
        Document not found
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <Link
          href="/documents"
          className="text-xs text-[var(--text-muted)] hover:text-[var(--text-secondary)] mb-2 inline-block"
        >
          &larr; Back to Documents
        </Link>
        <h1 className="text-2xl font-bold tracking-tight">{doc.title}</h1>
        <div className="flex items-center gap-3 mt-2 text-xs text-[var(--text-muted)]">
          {doc.file_type && (
            <span className="uppercase font-medium">{doc.file_type}</span>
          )}
          {doc.word_count && <span>{doc.word_count.toLocaleString()} words</span>}
          {doc.page_count && <span>{doc.page_count} pages</span>}
          <span>Ingested {formatDate(doc.ingested_at)}</span>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-6">
        {/* Document content */}
        <div className="col-span-2 space-y-4">
          {doc.summary && (
            <Card>
              <h2 className="text-sm font-semibold mb-2">Summary</h2>
              <p className="text-sm text-[var(--text-secondary)] leading-relaxed whitespace-pre-wrap">
                {doc.summary}
              </p>
            </Card>
          )}

          <Card>
            <h2 className="text-sm font-semibold mb-2">Content</h2>
            <div className="text-sm text-[var(--text-secondary)] leading-relaxed whitespace-pre-wrap max-h-[600px] overflow-auto">
              {doc.raw_text || "No text content available."}
            </div>
          </Card>
        </div>

        {/* Sidebar */}
        <div className="space-y-4">
          <Card>
            <h2 className="text-sm font-semibold mb-3">
              Extracted Entities ({entities.length})
            </h2>
            {entities.length === 0 ? (
              <p className="text-xs text-[var(--text-muted)]">
                No entities extracted
              </p>
            ) : (
              <div className="flex flex-wrap gap-1.5">
                {entities.map((entity) => (
                  <Link key={entity.id} href={`/entities/${entity.id}`}>
                    <Badge className={entityTypeBg(entity.entity_type)}>
                      {entity.name}
                    </Badge>
                  </Link>
                ))}
              </div>
            )}
          </Card>

          <Card>
            <h2 className="text-sm font-semibold mb-3">Metadata</h2>
            <dl className="space-y-2 text-xs">
              <div>
                <dt className="text-[var(--text-muted)]">Status</dt>
                <dd className="text-[var(--text-primary)] capitalize">
                  {doc.status}
                </dd>
              </div>
              <div>
                <dt className="text-[var(--text-muted)]">Filename</dt>
                <dd className="text-[var(--text-primary)]">
                  {doc.filename || "N/A"}
                </dd>
              </div>
              {doc.processed_at && (
                <div>
                  <dt className="text-[var(--text-muted)]">Processed</dt>
                  <dd className="text-[var(--text-primary)]">
                    {formatDate(doc.processed_at)}
                  </dd>
                </div>
              )}
            </dl>
          </Card>
        </div>
      </div>
    </div>
  );
}
