"use client";

import React, { useState } from "react";
import { TaskCompare } from "@/types/api";
import ScoreDeltaComponent from "./ScoreDelta";

interface CompareTableProps {
  tasks: TaskCompare[];
}

export default function CompareTable({ tasks }: CompareTableProps) {
  const [expanded, setExpanded] = useState<Set<string>>(new Set());

  const toggle = (taskId: string) => {
    setExpanded((prev) => {
      const next = new Set(prev);
      if (next.has(taskId)) {
        next.delete(taskId);
      } else {
        next.add(taskId);
      }
      return next;
    });
  };

  if (tasks.length === 0) {
    return <p className="text-gray-500">No tasks in common between the two runs.</p>;
  }

  // Collect all unique axes in order
  const allAxes = Array.from(
    new Set(tasks.flatMap((t) => t.deltas.map((d) => d.axis)))
  ).sort();

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm border-collapse">
        <thead>
          <tr className="border-b text-left text-gray-500">
            <th className="py-2 pr-3 w-8"></th>
            <th className="py-2 pr-4">Task ID</th>
            <th className="py-2 pr-4 max-w-xs">Prompt</th>
            {allAxes.map((axis) => (
              <th key={axis} className="py-2 pr-4 capitalize">
                {axis}
              </th>
            ))}
            <th className="py-2">Badge</th>
          </tr>
        </thead>
        <tbody>
          {tasks.map((task) => {
            const deltaByAxis = Object.fromEntries(
              task.deltas.map((d) => [d.axis, d])
            );
            const isOpen = expanded.has(task.task_id);

            return (
              <React.Fragment key={task.task_id}>
                <tr
                  className={`border-b hover:bg-gray-50 cursor-pointer ${
                    task.has_regression ? "bg-red-50" : ""
                  }`}
                  onClick={() => toggle(task.task_id)}
                >
                  <td className="py-2 pr-3 text-gray-400 select-none">
                    {isOpen ? "▾" : "▸"}
                  </td>
                  <td className="py-2 pr-4 font-mono">{task.task_id}</td>
                  <td
                    className="py-2 pr-4 max-w-xs truncate"
                    title={task.prompt}
                  >
                    {task.prompt}
                  </td>
                  {allAxes.map((axis) => {
                    const d = deltaByAxis[axis];
                    return (
                      <td key={axis} className="py-2 pr-4">
                        {d ? (
                          <ScoreDeltaComponent
                            scoreA={d.score_a}
                            scoreB={d.score_b}
                            delta={d.delta}
                          />
                        ) : (
                          <span className="text-gray-400">—</span>
                        )}
                      </td>
                    );
                  })}
                  <td className="py-2">
                    {task.has_regression && (
                      <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-semibold bg-red-100 text-red-700">
                        REGRESSION
                      </span>
                    )}
                  </td>
                </tr>

                {isOpen && (
                  <tr className="bg-gray-50">
                    <td colSpan={3 + allAxes.length + 1} className="p-4">
                      <div className="grid grid-cols-1 gap-4">
                        {task.deltas.map((d) => (
                          <div key={d.axis} className="border rounded p-3 bg-white">
                            <p className="font-medium capitalize mb-2">{d.axis}</p>
                            <div className="grid grid-cols-2 gap-4 text-xs text-gray-700">
                              <div>
                                <p className="font-semibold text-gray-500 mb-1">
                                  Run A (score: {d.score_a})
                                </p>
                                <p className="whitespace-pre-wrap">{d.just_a || "—"}</p>
                              </div>
                              <div>
                                <p className="font-semibold text-gray-500 mb-1">
                                  Run B (score: {d.score_b})
                                </p>
                                <p className="whitespace-pre-wrap">{d.just_b || "—"}</p>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </td>
                  </tr>
                )}
              </React.Fragment>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
