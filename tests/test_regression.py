"""Unit tests for aelab.regression — pure logic, no DB."""

import pytest

from aelab.regression import compute_deltas, is_regression


def _make_scores(task_id: str, prompt: str, axes: dict[str, tuple[int, str]]) -> list[dict]:
    """Build flat score rows for a single task."""
    rows = []
    for axis, (score, just) in axes.items():
        rows.append(
            {
                "task_id": task_id,
                "prompt": prompt,
                "axis": axis,
                "score": score,
                "justification": just,
            }
        )
    return rows


# ---------------------------------------------------------------------------
# compute_deltas
# ---------------------------------------------------------------------------

def test_compute_deltas_groups_by_task_and_axis():
    scores_a = _make_scores("t1", "What is 2+2?", {"correctness": (4, "ok"), "format": (3, "fine")})
    scores_b = _make_scores("t1", "What is 2+2?", {"correctness": (4, "ok"), "format": (4, "better")})

    result = compute_deltas(scores_a, scores_b)
    assert len(result) == 1
    task = result[0]
    assert task["task_id"] == "t1"
    assert len(task["deltas"]) == 2

    by_axis = {d["axis"]: d for d in task["deltas"]}
    assert by_axis["correctness"]["delta"] == 0
    assert by_axis["format"]["delta"] == 1


def test_regression_detected_when_any_axis_drops_by_one():
    scores_a = _make_scores("t1", "prompt", {"correctness": (5, ""), "hallucination": (4, "")})
    scores_b = _make_scores("t1", "prompt", {"correctness": (4, ""), "hallucination": (4, "")})

    result = compute_deltas(scores_a, scores_b)
    assert result[0]["has_regression"] is True


def test_no_regression_when_all_equal_or_improved():
    scores_a = _make_scores("t1", "prompt", {"correctness": (3, ""), "format": (3, "")})
    scores_b = _make_scores("t1", "prompt", {"correctness": (4, ""), "format": (3, "")})

    result = compute_deltas(scores_a, scores_b)
    assert result[0]["has_regression"] is False


def test_partial_regression_task_flagged_individually():
    scores_a = (
        _make_scores("t1", "task one", {"correctness": (5, "")})
        + _make_scores("t2", "task two", {"correctness": (4, "")})
    )
    scores_b = (
        _make_scores("t1", "task one", {"correctness": (5, "")})
        + _make_scores("t2", "task two", {"correctness": (3, "")})
    )

    result = compute_deltas(scores_a, scores_b)
    by_task = {r["task_id"]: r for r in result}
    assert by_task["t1"]["has_regression"] is False
    assert by_task["t2"]["has_regression"] is True


def test_tasks_only_in_one_run_are_skipped(caplog):
    scores_a = _make_scores("t1", "only in A", {"correctness": (4, "")})
    scores_b = _make_scores("t2", "only in B", {"correctness": (3, "")})

    result = compute_deltas(scores_a, scores_b)
    assert result == []  # no common tasks


# ---------------------------------------------------------------------------
# is_regression
# ---------------------------------------------------------------------------

def test_is_regression_returns_true_when_regression_present():
    deltas = [
        {"task_id": "t1", "deltas": [{"axis": "correctness", "delta": -1}], "has_regression": True}
    ]
    assert is_regression(deltas) is True


def test_is_regression_returns_false_when_no_regression():
    deltas = [
        {"task_id": "t1", "deltas": [{"axis": "correctness", "delta": 0}], "has_regression": False},
        {"task_id": "t2", "deltas": [{"axis": "correctness", "delta": 1}], "has_regression": False},
    ]
    assert is_regression(deltas) is False


def test_is_regression_empty_input():
    assert is_regression([]) is False
