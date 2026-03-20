import { useEffect, useState, useCallback } from "react";
import { RefreshCw, ScanSearch, Loader2, Inbox } from "lucide-react";
import ReviewCard from "./ReviewCard";
import { getAllReviews, triggerScan } from "../api/client";
import type { DriftDetection } from "../types";

export default function ReviewDashboard() {
  const [reviews, setReviews] = useState<DriftDetection[]>([]);
  const [loading, setLoading] = useState(true);
  const [scanning, setScanning] = useState(false);
  const [filter, setFilter] = useState<"all" | "pending" | "approved" | "rejected">("all");

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const data = await getAllReviews();
      setReviews(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function handleScan() {
    setScanning(true);
    try {
      await triggerScan();
      await load();
    } finally {
      setScanning(false);
    }
  }

  function handleUpdate(updated: DriftDetection) {
    setReviews((prev) =>
      prev.map((r) => (r.id === updated.id ? updated : r))
    );
  }

  const filtered =
    filter === "all" ? reviews : reviews.filter((r) => r.status === filter);

  const pendingCount = reviews.filter((r) => r.status === "pending").length;

  return (
    <div className="h-full overflow-y-auto px-4 py-6">
      <div className="mx-auto max-w-4xl space-y-6">
        {/* Header */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              Knowledge Base Review
            </h1>
            <p className="text-sm text-gray-500">
              Human-in-the-loop approval for document changes
              {pendingCount > 0 && (
                <span className="ml-2 rounded-full bg-amber-100 px-2 py-0.5 text-xs font-medium text-amber-800">
                  {pendingCount} pending
                </span>
              )}
            </p>
          </div>
          <div className="flex gap-2">
            <button
              onClick={handleScan}
              disabled={scanning}
              className="flex items-center gap-1.5 rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm font-medium text-gray-700 transition-colors hover:bg-gray-50 disabled:opacity-50"
            >
              {scanning ? (
                <Loader2 size={15} className="animate-spin" />
              ) : (
                <ScanSearch size={15} />
              )}
              Scan for Changes
            </button>
            <button
              onClick={load}
              disabled={loading}
              className="flex items-center gap-1.5 rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm font-medium text-gray-700 transition-colors hover:bg-gray-50 disabled:opacity-50"
            >
              <RefreshCw size={15} className={loading ? "animate-spin" : ""} />
              Refresh
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="flex gap-1 rounded-lg bg-gray-100 p-1">
          {(["all", "pending", "approved", "rejected"] as const).map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`flex-1 rounded-md px-3 py-1.5 text-sm font-medium capitalize transition-colors ${
                filter === f
                  ? "bg-white text-gray-900 shadow-sm"
                  : "text-gray-600 hover:text-gray-900"
              }`}
            >
              {f}
            </button>
          ))}
        </div>

        {/* List */}
        {loading ? (
          <div className="flex items-center justify-center py-16">
            <Loader2 size={24} className="animate-spin text-gray-400" />
          </div>
        ) : filtered.length === 0 ? (
          <div className="flex flex-col items-center gap-3 py-16 text-center text-gray-400">
            <Inbox size={40} />
            <p className="text-sm">
              {filter === "all"
                ? "No drift detections yet. Click 'Scan for Changes' to check."
                : `No ${filter} reviews.`}
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            {filtered.map((item) => (
              <ReviewCard key={item.id} item={item} onUpdate={handleUpdate} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
