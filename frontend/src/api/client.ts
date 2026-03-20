import type { ChatResponse, DriftDetection, KnowledgeStatus } from "../types";

const BASE = "/api";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API ${res.status}: ${text}`);
  }
  return res.json();
}

export async function sendMessage(
  message: string,
  sessionId?: string
): Promise<ChatResponse> {
  return request<ChatResponse>("/chat", {
    method: "POST",
    body: JSON.stringify({ message, session_id: sessionId }),
  });
}

export async function getKnowledgeStatus(): Promise<KnowledgeStatus> {
  return request<KnowledgeStatus>("/knowledge/status");
}

export async function ingestAll(): Promise<{ chunks_ingested: number }> {
  return request("/knowledge/ingest", { method: "POST" });
}

export async function getPendingReviews(): Promise<DriftDetection[]> {
  return request<DriftDetection[]>("/review/pending");
}

export async function getAllReviews(): Promise<DriftDetection[]> {
  return request<DriftDetection[]>("/review/all");
}

export async function reviewAction(
  reviewId: string,
  action: "approved" | "rejected",
  notes?: string
): Promise<DriftDetection> {
  return request<DriftDetection>(`/review/${reviewId}/action`, {
    method: "POST",
    body: JSON.stringify({ action, reviewer_notes: notes }),
  });
}

export async function triggerScan(): Promise<{
  new_detections: number;
  items: DriftDetection[];
}> {
  return request("/review/scan", { method: "POST" });
}
