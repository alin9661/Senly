const API_BASE = "/api/v1";

async function fetchAPI<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });

  if (!res.ok) {
    const error = await res.text();
    throw new Error(`API error ${res.status}: ${error}`);
  }

  return res.json();
}

// Documents
export async function uploadDocument(file: File) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${API_BASE}/documents/upload`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) throw new Error(`Upload failed: ${res.status}`);
  return res.json();
}

export async function listDocuments(skip = 0, limit = 20) {
  return fetchAPI<{ items: import("./types").Document[]; total: number }>(
    `/documents?skip=${skip}&limit=${limit}`
  );
}

export async function getDocument(id: string) {
  return fetchAPI<import("./types").DocumentDetail>(`/documents/${id}`);
}

export async function deleteDocument(id: string) {
  return fetchAPI(`/documents/${id}`, { method: "DELETE" });
}

export async function getDocumentEntities(id: string) {
  return fetchAPI<import("./types").EntityBrief[]>(
    `/documents/${id}/entities`
  );
}

// Entities
export async function listEntities(params?: {
  entity_type?: string;
  search?: string;
  skip?: number;
  limit?: number;
}) {
  const searchParams = new URLSearchParams();
  if (params?.entity_type) searchParams.set("entity_type", params.entity_type);
  if (params?.search) searchParams.set("search", params.search);
  if (params?.skip) searchParams.set("skip", String(params.skip));
  if (params?.limit) searchParams.set("limit", String(params.limit));
  return fetchAPI<{ items: import("./types").Entity[]; total: number }>(
    `/entities?${searchParams}`
  );
}

export async function getEntity(id: string) {
  return fetchAPI<import("./types").Entity>(`/entities/${id}`);
}

export async function getEntityRelationships(id: string) {
  return fetchAPI<import("./types").Relationship[]>(
    `/entities/${id}/relationships`
  );
}

export async function getEntityDocuments(id: string) {
  return fetchAPI<import("./types").Document[]>(`/entities/${id}/documents`);
}

// Search
export async function hybridSearch(query: string, topK = 10) {
  return fetchAPI<import("./types").SearchResponse>("/search", {
    method: "POST",
    body: JSON.stringify({ query, top_k: topK }),
  });
}

// Graph
export async function getGraph(params?: {
  skip?: number;
  limit?: number;
  entity_type?: string;
}) {
  const searchParams = new URLSearchParams();
  if (params?.skip) searchParams.set("skip", String(params.skip));
  if (params?.limit) searchParams.set("limit", String(params.limit));
  if (params?.entity_type)
    searchParams.set("entity_type", params.entity_type);
  return fetchAPI<import("./types").GraphData>(`/graph?${searchParams}`);
}

export async function getNeighborhood(entityId: string, hops = 1) {
  return fetchAPI<import("./types").GraphData>(
    `/graph/neighborhood/${entityId}?hops=${hops}`
  );
}

export async function getShortestPath(sourceId: string, targetId: string) {
  return fetchAPI<import("./types").GraphData>(
    `/graph/path/${sourceId}/${targetId}`
  );
}

// Dashboard
export async function getDashboardStats() {
  return fetchAPI<import("./types").DashboardStats>("/dashboard/stats");
}

export async function getDashboardFreshness() {
  return fetchAPI<
    { source: string; total: number; oldest_days: number; newest_days: number }[]
  >("/dashboard/freshness");
}

export async function getDashboardQuality() {
  return fetchAPI<{
    avg_relationship_confidence: number;
    entity_description_coverage: number;
    total_entities: number;
    entities_with_description: number;
  }>("/dashboard/quality");
}

// Agent Chat
export async function sendChatMessage(message: string, threadId?: string) {
  return fetchAPI<import("./types").ChatResponse>("/agent/chat", {
    method: "POST",
    body: JSON.stringify({ message, thread_id: threadId }),
  });
}

export async function resumeChat(
  threadId: string,
  approved: boolean,
  editedAnswer?: string,
  feedback?: string
) {
  return fetchAPI<import("./types").ReviewResponse>(
    `/agent/chat/${threadId}/resume`,
    {
      method: "POST",
      body: JSON.stringify({
        approved,
        edited_answer: editedAnswer,
        feedback,
      }),
    }
  );
}

export async function getChatHistory(threadId: string) {
  return fetchAPI<{
    thread_id: string;
    messages: { role: string; content: string; metadata: Record<string, unknown> }[];
  }>(`/agent/chat/${threadId}/history`);
}
