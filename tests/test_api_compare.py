"""Integration tests for GET /api/compare."""

import os
import uuid

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def db_path(tmp_path):
    return str(tmp_path / "test.db")


@pytest.fixture()
def seeded_db(db_path):
    """Create a temp file DB, seed it, and return the path."""
    import aelab.db as db_module

    conn = db_module.get_connection(db_path)

    run_a = "r_test_001"
    run_b = "r_test_002"

    conn.execute(
        "INSERT OR IGNORE INTO runs VALUES (?, ?, ?, ?, ?)",
        (run_a, "research_qa", "v1", "2024-01-01T00:00:00", 4.0),
    )
    conn.execute(
        "INSERT OR IGNORE INTO runs VALUES (?, ?, ?, ?, ?)",
        (run_b, "research_qa", "v2", "2024-01-02T00:00:00", 3.0),
    )

    tr_a = str(uuid.uuid4())
    tr_b = str(uuid.uuid4())
    conn.execute(
        "INSERT OR IGNORE INTO task_runs VALUES (?, ?, ?, ?, ?)",
        (tr_a, run_a, "task_1", "What is the capital of France?", "Paris"),
    )
    conn.execute(
        "INSERT OR IGNORE INTO task_runs VALUES (?, ?, ?, ?, ?)",
        (tr_b, run_b, "task_1", "What is the capital of France?", "Paris"),
    )

    # Run A: correctness=5, format=4
    conn.execute(
        "INSERT OR IGNORE INTO scores VALUES (?, ?, ?, ?, ?)",
        (str(uuid.uuid4()), tr_a, "correctness", 5, "Correct answer."),
    )
    conn.execute(
        "INSERT OR IGNORE INTO scores VALUES (?, ?, ?, ?, ?)",
        (str(uuid.uuid4()), tr_a, "format", 4, "Good format."),
    )

    # Run B: correctness drops from 5 → 3, format stays at 4
    conn.execute(
        "INSERT OR IGNORE INTO scores VALUES (?, ?, ?, ?, ?)",
        (str(uuid.uuid4()), tr_b, "correctness", 3, "Partial answer."),
    )
    conn.execute(
        "INSERT OR IGNORE INTO scores VALUES (?, ?, ?, ?, ?)",
        (str(uuid.uuid4()), tr_b, "format", 4, "Good format."),
    )

    conn.commit()
    conn.close()
    return db_path


@pytest.fixture()
def client(seeded_db):
    """TestClient with AELAB_DB pointing at the seeded temp file."""
    import aelab.api as api_module

    original = api_module._DB_PATH
    api_module._DB_PATH = seeded_db
    with TestClient(api_module.app) as c:
        yield c
    api_module._DB_PATH = original


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_compare_returns_correct_deltas(client):
    resp = client.get("/api/compare?a=r_test_001&b=r_test_002")
    assert resp.status_code == 200
    data = resp.json()

    assert data["run_a"]["id"] == "r_test_001"
    assert data["run_b"]["id"] == "r_test_002"
    assert len(data["tasks"]) == 1

    task = data["tasks"][0]
    assert task["task_id"] == "task_1"

    by_axis = {d["axis"]: d for d in task["deltas"]}
    assert by_axis["correctness"]["score_a"] == 5
    assert by_axis["correctness"]["score_b"] == 3
    assert by_axis["correctness"]["delta"] == -2
    assert by_axis["format"]["delta"] == 0


def test_regression_badge_present_when_score_drops(client):
    resp = client.get("/api/compare?a=r_test_001&b=r_test_002")
    assert resp.status_code == 200
    data = resp.json()

    task = data["tasks"][0]
    assert task["has_regression"] is True
    assert data["regression_count"] == 1


def test_compare_missing_run_returns_404(client):
    resp = client.get("/api/compare?a=r_test_001&b=nonexistent")
    assert resp.status_code == 404


def test_compare_missing_first_run_returns_404(client):
    resp = client.get("/api/compare?a=nonexistent&b=r_test_002")
    assert resp.status_code == 404
