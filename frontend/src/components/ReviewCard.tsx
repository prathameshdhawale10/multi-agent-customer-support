import { useState } from "react";
import {
  CheckCircle2,
  XCircle,
  Clock,
  FileEdit,
  FilePlus,
  FileX,
  Loader2,
} from "lucide-react";
import { reviewAction } from "../api/client";
import type { DriftDetection } from "../types";

const changeIcons: Record<string, typeof FileEdit> = {
  modified: FileEdit,
  new: FilePlus,
  deleted: FileX,
};

const changeColors: Record<string, string> = {
  modified: "text-amber-600 bg-amber-50",
  new: "text-emerald-600 bg-emerald-50",
  deleted: "text-red-600 bg-red-50",
};

const statusBadge: Record<string, { color: string; icon: typeof Clock }> = {
  pending: { color: "bg-amber-100 text-amber-800", icon: Clock },
  approved: { color: "bg-emerald-100 text-emerald-800", icon: CheckCircle2 },
  rejected: { color: "bg-red-100 text-red-800", icon: XCircle },
};

interface Props {
  item: DriftDetection;
  onUpdate: (updated: DriftDetection) => void;
}

export default function ReviewCard({ item, onUpdate }: Props) {
  const [notes, setNotes] = useState("");
  const [busy, setBusy] = useState(false);

  const ChangeIcon = changeIcons[item.change_type] ?? FileEdit;
  const badge = statusBadge[item.status] ?? statusBadge.pending;
  const BadgeIcon = badge.icon;

  async function handleAction(action: "approved" | "rejected") {
    setBusy(true);
    try {
      const updated = await reviewAction(item.id, action, notes || undefined);
      onUpdate(updated);
    } catch (err) {
      console.error(err);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm transition-shadow hover:shadow-md">
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-3">
          <div
            className={`rounded-lg p-2 ${
              changeColors[item.change_type] ?? changeColors.modified
            }`}
          >
            <ChangeIcon size={20} />
          </div>
          <div>
            <h3 className="font-semibold text-gray-900">
              {item.document_title}
            </h3>
            <p className="text-xs text-gray-500">{item.source_path}</p>
          </div>
        </div>
        <span
          className={`flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-medium ${badge.color}`}
        >
          <BadgeIcon size={12} />
          {item.status}
        </span>
      </div>

      <p className="mt-3 text-sm text-gray-600">{item.diff_summary}</p>

      <div className="mt-3 flex flex-wrap gap-2 text-xs text-gray-500">
        <span className="rounded bg-gray-100 px-2 py-0.5">
          {item.category}
        </span>
        <span className="rounded bg-gray-100 px-2 py-0.5">
          {item.change_type}
        </span>
        <span>
          Detected: {new Date(item.detected_at).toLocaleString()}
        </span>
      </div>

      {item.reviewer_notes && (
        <p className="mt-2 text-xs italic text-gray-500">
          Reviewer: {item.reviewer_notes}
        </p>
      )}

      {item.status === "pending" && (
        <div className="mt-4 space-y-2">
          <input
            type="text"
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder="Reviewer notes (optional)"
            className="w-full rounded-lg border border-gray-200 px-3 py-2 text-sm outline-none focus:border-indigo-300 focus:ring-2 focus:ring-indigo-100"
          />
          <div className="flex gap-2">
            <button
              onClick={() => handleAction("approved")}
              disabled={busy}
              className="flex items-center gap-1 rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-emerald-700 disabled:opacity-40"
            >
              {busy ? (
                <Loader2 size={14} className="animate-spin" />
              ) : (
                <CheckCircle2 size={14} />
              )}
              Approve & Re-ingest
            </button>
            <button
              onClick={() => handleAction("rejected")}
              disabled={busy}
              className="flex items-center gap-1 rounded-lg bg-red-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-red-700 disabled:opacity-40"
            >
              {busy ? (
                <Loader2 size={14} className="animate-spin" />
              ) : (
                <XCircle size={14} />
              )}
              Reject
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
