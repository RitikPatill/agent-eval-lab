import { Suspense } from "react";
import Link from "next/link";
import { CompareResponse, RunItem } from "@/types/api";
import CompareTable from "@/components/CompareTable";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function getCompare(a: string, b: string): Promise<CompareResponse | null> {
  const res = await fetch(`${API_URL}/api/compare?a=${a}&b=${b}`, {
    cache: "no-store",
  });
  if (!res.ok) return null;
  return res.json();
}

async function getRuns(): Promise<RunItem[]> {
  const res = await fetch(`${API_URL}/api/runs`, { cache: "no-store" });
  if (!res.ok) return [];
  return res.json();
}

interface PageProps {
  searchParams: { a?: string; b?: string };
}

export default async function ComparePage({ searchParams }: PageProps) {
  const runIdA = searchParams.a ?? "";
  const runIdB = searchParams.b ?? "";

  // If both IDs supplied, fetch compare data
  if (runIdA && runIdB) {
    const data = await getCompare(runIdA, runIdB);

    if (!data) {
      return (
        <main className="max-w-5xl mx-auto p-6">
          <p className="text-red-600">
            Could not load comparison. Check that both run IDs exist.
          </p>
          <Link href="/compare" className="text-blue-600 hover:underline mt-2 block">
            ← Back to run selector
          </Link>
        </main>
      );
    }

    return (
      <main className="max-w-5xl mx-auto p-6">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl font-bold">Compare Runs</h1>
          <Link href="/compare" className="text-sm text-blue-600 hover:underline">
            ← Change selection
          </Link>
        </div>

        {/* Run headers */}
        <div className="grid grid-cols-2 gap-4 mb-6">
          {[data.run_a, data.run_b].map((run, i) => (
            <div key={run.id} className="border rounded p-4 bg-gray-50">
              <p className="text-xs text-gray-500 mb-1">Run {i === 0 ? "A" : "B"}</p>
              <p className="font-mono font-semibold">{run.id}</p>
              <p className="text-sm text-gray-600 mt-1">
                {run.dataset} · {run.agent}
              </p>
              <p className="text-sm text-gray-500">
                Avg score:{" "}
                {run.avg_score != null ? run.avg_score.toFixed(2) : "—"}
              </p>
            </div>
          ))}
        </div>

        {/* Summary badge */}
        {data.regression_count > 0 && (
          <div className="mb-4 flex items-center gap-2">
            <span className="px-3 py-1 rounded-full text-sm font-medium bg-red-100 text-red-700">
              {data.regression_count} regression
              {data.regression_count !== 1 ? "s" : ""} detected
            </span>
          </div>
        )}
        {data.regression_count === 0 && data.tasks.length > 0 && (
          <div className="mb-4">
            <span className="px-3 py-1 rounded-full text-sm font-medium bg-green-100 text-green-700">
              No regressions
            </span>
          </div>
        )}

        <Suspense fallback={<p>Loading table…</p>}>
          <CompareTable tasks={data.tasks} />
        </Suspense>
      </main>
    );
  }

  // No IDs — show run selector form
  const runs = await getRuns();

  return (
    <main className="max-w-xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">Compare Two Runs</h1>

      {runs.length < 2 ? (
        <p className="text-gray-500">
          You need at least two runs to compare.{" "}
          <Link href="/runs" className="text-blue-600 hover:underline">
            View runs
          </Link>
        </p>
      ) : (
        <RunSelectorForm runs={runs} initialA={runIdA} />
      )}
    </main>
  );
}

// Client component wrapper lives in the same file for simplicity.
// Next.js allows mixing server and client exports in the same tree.
import RunSelectorForm from "@/components/RunSelectorForm";
