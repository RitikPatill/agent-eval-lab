"""Pure regression-detection logic — no DB or HTTP dependencies."""

import logging
from typing import Any

logger = logging.getLogger(__name__)


def compute_deltas(
    scores_a: list[dict],
    scores_b: list[dict],
) -> list[dict]:
    """Group flat score rows by task_id × axis and compute per-axis deltas.

    Args:
        scores_a: rows from get_scores_for_run for run A.
                  Each row: {task_id, prompt, axis, score, justification}
        scores_b: same shape for run B.

    Returns:
        List of TaskCompare-shaped dicts:
        {
            task_id: str,
            prompt: str,
            deltas: [{axis, score_a, score_b, delta, just_a, just_b}, ...],
            has_regression: bool,
        }
    """
    # Index run A: {task_id: {axis: {score, justification, prompt}}}
    index_a: dict[str, dict[str, Any]] = {}
    for row in scores_a:
        tid = row["task_id"]
        if tid not in index_a:
            index_a[tid] = {"_prompt": row.get("prompt", "")}
        index_a[tid][row["axis"]] = {
            "score": row["score"],
            "justification": row.get("justification", ""),
        }

    # Index run B
    index_b: dict[str, dict[str, Any]] = {}
    for row in scores_b:
        tid = row["task_id"]
        if tid not in index_b:
            index_b[tid] = {"_prompt": row.get("prompt", "")}
        index_b[tid][row["axis"]] = {
            "score": row["score"],
            "justification": row.get("justification", ""),
        }

    # Only process tasks present in both runs
    common_tasks = set(index_a.keys()) & set(index_b.keys())
    only_a = set(index_a.keys()) - common_tasks
    only_b = set(index_b.keys()) - common_tasks
    for tid in only_a:
        logger.warning("task %s present in run A but not run B — skipping", tid)
    for tid in only_b:
        logger.warning("task %s present in run B but not run A — skipping", tid)

    results = []
    for tid in sorted(common_tasks):
        axes_a = {k: v for k, v in index_a[tid].items() if not k.startswith("_")}
        axes_b = {k: v for k, v in index_b[tid].items() if not k.startswith("_")}
        common_axes = set(axes_a.keys()) & set(axes_b.keys())

        deltas = []
        for axis in sorted(common_axes):
            sa = axes_a[axis]["score"]
            sb = axes_b[axis]["score"]
            deltas.append(
                {
                    "axis": axis,
                    "score_a": sa,
                    "score_b": sb,
                    "delta": sb - sa,
                    "just_a": axes_a[axis]["justification"],
                    "just_b": axes_b[axis]["justification"],
                }
            )

        has_reg = any(d["delta"] <= -1 for d in deltas)
        results.append(
            {
                "task_id": tid,
                "prompt": index_a[tid]["_prompt"] or index_b[tid].get("_prompt", ""),
                "deltas": deltas,
                "has_regression": has_reg,
            }
        )

    return results


def is_regression(deltas: list[dict]) -> bool:
    """Return True if any task has a delta <= -1 on any axis."""
    for task in deltas:
        for d in task.get("deltas", []):
            if d["delta"] <= -1:
                return True
    return False
