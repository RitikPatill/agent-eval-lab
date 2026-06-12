import Link from "next/link";
import { RunItem } from "@/types/api";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function getRuns(): Promise<RunItem[]> {
  const res = await fetch(`${API_URL}/api/runs`, { cache: "no-store" });
  if (!res.ok) return [];
  return res.json();
}

export default async function RunsPage() {
  const runs = await getRuns();

  return (
    <main className="max-w-4xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">Runs</h1>

      {runs.length === 0 ? (
        <p className="text-gray-500">No runs yet. Use the CLI to start an eval.</p>
      ) : (
        <table className="w-full text-sm border-collapse">
          <thead>
            <tr className="border-b text-left text-gray-500">
              <th className="py-2 pr-4">Run ID</th>
              <th className="py-2 pr-4">Dataset</th>
              <th className="py-2 pr-4">Agent</th>
              <th className="py-2 pr-4">Created</th>
              <th className="py-2 pr-4">Avg Score</th>
              <th className="py-2 pr-4">Status</th>
              <th className="py-2"></th>
            </tr>
          </thead>
          <tbody>
            {runs.map((run) => (
              <tr key={run.id} className="border-b hover:bg-gray-50">
                <td className="py-2 pr-4 font-mono">{run.id}</td>
                <td className="py-2 pr-4">{run.dataset}</td>
                <td className="py-2 pr-4 truncate max-w-[160px]">{run.agent}</td>
                <td className="py-2 pr-4 text-gray-500">
                  {new Date(run.created_at).toLocaleString()}
                </td>
                <td className="py-2 pr-4">
                  {run.avg_score != null ? run.avg_score.toFixed(2) : "—"}
                </td>
                <td className="py-2 pr-4">
                  {run.has_regression && (
                    <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-red-100 text-red-700">
                      ⚠ regression
                    </span>
                  )}
                </td>
                <td className="py-2">
                  <Link
                    href={`/compare?a=${run.id}`}
                    className="text-blue-600 hover:underline text-xs"
                  >
                    Compare →
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </main>
  );
}
