export type EntityType =
  | "company"
  | "person"
  | "sector"
  | "event"
  | "location"
  | "product";

export type RelationshipType =
  | "employs"
  | "invested_in"
  | "acquired"
  | "partners_with"
  | "competes_with"
  | "operates_in"
  | "subsidiary_of"
  | "board_member"
  | "mentioned_with"
  | "supplies_to";

export type DocumentStatus = "pending" | "processing" | "completed" | "failed";

export interface Entity {
  id: string;
  name: string;
  entity_type: EntityType;
  description: string | null;
  metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface EntityBrief {
  id: string;
  name: string;
  entity_type: EntityType;
}

export interface Relationship {
  id: string;
  source_id: string;
  target_id: string;
  relation_type: RelationshipType;
  confidence: number;
  properties: Record<string, unknown>;
  source_doc_id: string | null;
  extracted_at: string;
  source_entity_name?: string;
  target_entity_name?: string;
}

export interface Document {
  id: string;
  title: string;
  filename: string | null;
  file_type: string | null;
  status: DocumentStatus;
  word_count: number | null;
  ingested_at: string;
}

export interface DocumentDetail extends Document {
  raw_text: string | null;
  summary: string | null;
  page_count: number | null;
  processed_at: string | null;
  metadata: Record<string, unknown>;
}

export interface SourceCitation {
  index: number;
  document_id: string;
  document_title: string;
  chunk_content: string;
  relevance_score: number;
  confidence: number;
}

export interface SearchResponse {
  answer: string;
  sources: SourceCitation[];
  entities_found: EntityBrief[];
  semantic_results: ChunkResult[];
  latency_ms: number;
}

export interface ChunkResult {
  chunk_id: string;
  document_id: string;
  document_title: string;
  content: string;
  score: number;
}

export interface GraphNode {
  id: string;
  name: string;
  type: EntityType;
  description: string | null;
  metadata: Record<string, unknown>;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  relation_type: RelationshipType;
  confidence: number;
  source_doc_id: string | null;
}

export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export interface DashboardStats {
  total_documents: number;
  processed_documents: number;
  failed_documents: number;
  total_entities: number;
  total_relationships: number;
}

// Agent / Chat types
export interface ChatResponse {
  thread_id: string;
  status: "completed" | "awaiting_review" | "error";
  answer: string | null;
  draft_answer: string | null;
  sources: ChatSource[];
  entities_found: Record<string, unknown>[];
  tools_used: string[];
  confidence: number | null;
}

export interface ChatSource {
  index: number;
  title: string;
  content: string;
  score: number;
}

export interface ReviewResponse {
  thread_id: string;
  status: "completed" | "rejected";
  final_answer: string | null;
  sources: ChatSource[];
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant" | "system";
  content: string;
  status?: "pending" | "awaiting_review" | "completed";
  draft_answer?: string;
  sources?: ChatSource[];
  tools_used?: string[];
  confidence?: number | null;
  timestamp: string;
}
