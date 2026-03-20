export type TicketCategory = "billing" | "technical" | "general";
export type ConfidenceLevel = "high" | "medium" | "low";
export type ReviewStatus = "pending" | "approved" | "rejected";
export type ChangeType = "modified" | "new" | "deleted";

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  meta?: ChatMeta;
}

export interface ChatMeta {
  category: TicketCategory;
  confidence: number;
  confidenceLevel: ConfidenceLevel;
  escalated: boolean;
  sources: string[];
}

export interface ChatResponse {
  response: string;
  category: TicketCategory;
  confidence: number;
  confidence_level: ConfidenceLevel;
  escalated: boolean;
  session_id: string;
  sources: string[];
}

export interface DriftDetection {
  id: string;
  document_title: string;
  source_path: string;
  category: TicketCategory;
  change_type: ChangeType;
  old_hash: string | null;
  new_hash: string;
  diff_summary: string;
  detected_at: string;
  status: ReviewStatus;
  reviewer_notes: string | null;
  reviewed_at: string | null;
}

export interface KnowledgeStatus {
  total_vectors: number;
  knowledge_base_path: string;
  document_files: string[];
  document_count: number;
}
