"use client";

interface ScoreDeltaProps {
  scoreA: number;
  scoreB: number;
  delta: number;
}

export default function ScoreDelta({ scoreA, scoreB, delta }: ScoreDeltaProps) {
  const chipClass =
    delta < 0
      ? "bg-red-100 text-red-700"
      : delta > 0
      ? "bg-green-100 text-green-700"
      : "bg-gray-100 text-gray-500";

  const sign = delta > 0 ? "+" : "";

  return (
    <span className="inline-flex items-center gap-1 font-mono text-sm">
      <span>
        {scoreA} → {scoreB}
      </span>
      <span className={`px-1.5 py-0.5 rounded text-xs font-medium ${chipClass}`}>
        {sign}
        {delta}
      </span>
    </span>
  );
}
