"use client";

import { useState, useCallback, useRef } from "react";
import { uploadDocument } from "@/lib/api";

interface UploadDropzoneProps {
  onUploadComplete: () => void;
}

export default function UploadDropzone({ onUploadComplete }: UploadDropzoneProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleUpload = useCallback(
    async (file: File) => {
      setIsUploading(true);
      setUploadStatus(null);
      try {
        await uploadDocument(file);
        setUploadStatus(`Uploaded "${file.name}" successfully`);
        onUploadComplete();
      } catch (err) {
        setUploadStatus(
          `Upload failed: ${err instanceof Error ? err.message : "Unknown error"}`
        );
      } finally {
        setIsUploading(false);
      }
    },
    [onUploadComplete]
  );

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);
      const file = e.dataTransfer.files[0];
      if (file) handleUpload(file);
    },
    [handleUpload]
  );

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setIsDragging(true);
      }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
      className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${
        isDragging
          ? "border-blue-500 bg-blue-500/5"
          : "border-[var(--border-color)] hover:border-[var(--text-muted)]"
      }`}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.txt,.md"
        className="hidden"
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) handleUpload(file);
        }}
      />
      <svg
        className="w-10 h-10 mx-auto mb-3 text-[var(--text-muted)]"
        fill="none"
        viewBox="0 0 24 24"
        stroke="currentColor"
      >
        <path
          strokeLinecap="round"
          strokeLinejoin="round"
          strokeWidth={1.5}
          d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
        />
      </svg>
      {isUploading ? (
        <p className="text-sm text-blue-400">Uploading & processing...</p>
      ) : (
        <>
          <p className="text-sm text-[var(--text-secondary)]">
            Drop a file here or click to upload
          </p>
          <p className="text-xs text-[var(--text-muted)] mt-1">
            PDF, TXT, or Markdown
          </p>
        </>
      )}
      {uploadStatus && (
        <p
          className={`text-xs mt-2 ${
            uploadStatus.includes("failed") ? "text-red-400" : "text-green-400"
          }`}
        >
          {uploadStatus}
        </p>
      )}
    </div>
  );
}
