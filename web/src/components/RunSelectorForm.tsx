"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { RunItem } from "@/types/api";

interface RunSelectorFormProps {
  runs: RunItem[];
  initialA?: string;
}

export default function RunSelectorForm({ runs, initialA = "" }: RunSelectorFormProps) {
  const router = useRouter();
  const [a, setA] = useState(initialA);
  const [b, setB] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (a && b) {
      router.push(`/compare?a=${encodeURIComponent(a)}&b=${encodeURIComponent(b)}`);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Run A (baseline)
        </label>
        <select
          value={a}
          onChange={(e) => setA(e.target.value)}
          className="w-full border rounded px-3 py-2 text-sm"
          required
        >
          <option value="">Select run…</option>
          {runs.map((r) => (
            <option key={r.id} value={r.id}>
              {r.id} — {r.dataset}{" "}
              {r.avg_score != null ? `(avg: ${r.avg_score.toFixed(2)})` : ""}
            </option>
          ))}
        </select>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Run B (candidate)
        </label>
        <select
          value={b}
          onChange={(e) => setB(e.target.value)}
          className="w-full border rounded px-3 py-2 text-sm"
          required
        >
          <option value="">Select run…</option>
          {runs
            .filter((r) => r.id !== a)
            .map((r) => (
              <option key={r.id} value={r.id}>
                {r.id} — {r.dataset}{" "}
                {r.avg_score != null ? `(avg: ${r.avg_score.toFixed(2)})` : ""}
                {r.has_regression ? " ⚠" : ""}
              </option>
            ))}
        </select>
      </div>

      <button
        type="submit"
        disabled={!a || !b}
        className="px-4 py-2 rounded bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        Compare →
      </button>
    </form>
  );
}
