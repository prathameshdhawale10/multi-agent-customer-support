import { useEffect, useState, useCallback } from "react";
import { Database, RefreshCw, Upload, Loader2, HardDrive } from "lucide-react";
import { getKnowledgeStatus, ingestAll } from "../api/client";
import type { KnowledgeStatus } from "../types";

export default function KnowledgePanel() {
  const [status, setStatus] = useState<KnowledgeStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [ingesting, setIngesting] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const data = await getKnowledgeStatus();
      setStatus(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function handleIngest() {
    setIngesting(true);
    try {
      await ingestAll();
      await load();
    } finally {
      setIngesting(false);
    }
  }

  return (
    <div className="h-full overflow-y-auto px-4 py-6">
      <div className="mx-auto max-w-4xl space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              Knowledge Base
            </h1>
            <p className="text-sm text-gray-500">
              FAISS vector store status and management
            </p>
          </div>
          <div className="flex gap-2">
            <button
              onClick={handleIngest}
              disabled={ingesting}
              className="flex items-center gap-1.5 rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-indigo-700 disabled:opacity-50"
            >
              {ingesting ? (
                <Loader2 size={15} className="animate-spin" />
              ) : (
                <Upload size={15} />
              )}
              Re-ingest All
            </button>
            <button
              onClick={load}
              disabled={loading}
              className="flex items-center gap-1.5 rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm font-medium text-gray-700 transition-colors hover:bg-gray-50 disabled:opacity-50"
            >
              <RefreshCw size={15} className={loading ? "animate-spin" : ""} />
            </button>
          </div>
        </div>

        {loading && !status ? (
          <div className="flex items-center justify-center py-16">
            <Loader2 size={24} className="animate-spin text-gray-400" />
          </div>
        ) : status ? (
          <div className="space-y-6">
            {/* Stats cards */}
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
              <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
                <div className="flex items-center gap-3">
                  <div className="rounded-lg bg-indigo-50 p-2">
                    <Database size={20} className="text-indigo-600" />
                  </div>
                  <div>
                    <p className="text-2xl font-bold text-gray-900">
                      {status.total_vectors}
                    </p>
                    <p className="text-xs text-gray-500">Total Vectors</p>
                  </div>
                </div>
              </div>
              <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
                <div className="flex items-center gap-3">
                  <div className="rounded-lg bg-emerald-50 p-2">
                    <HardDrive size={20} className="text-emerald-600" />
                  </div>
                  <div>
                    <p className="text-2xl font-bold text-gray-900">
                      {status.document_count}
                    </p>
                    <p className="text-xs text-gray-500">Source Documents</p>
                  </div>
                </div>
              </div>
              <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
                <div className="flex items-center gap-3">
                  <div className="rounded-lg bg-gray-100 p-2 text-xs font-mono text-gray-600 break-all">
                    {status.knowledge_base_path}
                  </div>
                </div>
              </div>
            </div>

            {/* File list */}
            <div className="rounded-xl border border-gray-200 bg-white shadow-sm">
              <div className="border-b border-gray-100 px-5 py-3">
                <h2 className="font-semibold text-gray-800">
                  Indexed Documents
                </h2>
              </div>
              <ul className="divide-y divide-gray-100">
                {status.document_files.map((file) => (
                  <li
                    key={file}
                    className="flex items-center gap-3 px-5 py-3 text-sm text-gray-700"
                  >
                    <Database size={14} className="text-gray-400" />
                    <span className="font-mono text-xs">{file}</span>
                  </li>
                ))}
                {status.document_files.length === 0 && (
                  <li className="px-5 py-8 text-center text-sm text-gray-400">
                    No documents found. Add .md or .txt files to the knowledge
                    base directory.
                  </li>
                )}
              </ul>
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
}
