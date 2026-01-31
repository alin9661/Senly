"use client";

import { useState, useEffect, useCallback } from "react";
import { listDocuments } from "@/lib/api";
import type { Document } from "@/lib/types";
import UploadDropzone from "@/components/documents/UploadDropzone";
import DocumentCard from "@/components/documents/DocumentCard";
import Spinner from "@/components/ui/Spinner";

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [total, setTotal] = useState(0);
  const [isLoading, setIsLoading] = useState(true);

  const fetchDocuments = useCallback(async () => {
    try {
      const data = await listDocuments(0, 50);
      setDocuments(data.items);
      setTotal(data.total);
    } catch (err) {
      console.error("Failed to fetch documents:", err);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Documents</h1>
        <p className="text-sm text-[var(--text-secondary)] mt-1">
          Upload and manage research documents. Entities and relationships are
          extracted automatically.
        </p>
      </div>

      <UploadDropzone onUploadComplete={fetchDocuments} />

      <div>
        <h2 className="text-sm font-semibold text-[var(--text-muted)] uppercase tracking-wider mb-3">
          {total} Document{total !== 1 ? "s" : ""}
        </h2>

        {isLoading ? (
          <div className="flex justify-center py-12">
            <Spinner />
          </div>
        ) : documents.length === 0 ? (
          <p className="text-sm text-[var(--text-muted)] text-center py-12">
            No documents yet. Upload your first document above.
          </p>
        ) : (
          <div className="space-y-2">
            {documents.map((doc) => (
              <DocumentCard key={doc.id} doc={doc} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
