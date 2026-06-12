"""SQLite storage — schema + queries."""

import logging
import sqlite3
from typing import Optional

logger = logging.getLogger(__name__)

DDL = """
CREATE TABLE IF NOT EXISTS runs (
    id          TEXT PRIMARY KEY,
    dataset     TEXT NOT NULL,
    agent       TEXT NOT NULL,
    created_at  TEXT NOT NULL,
    avg_score   REAL
);

CREATE TABLE IF NOT EXISTS task_runs (
    id               TEXT PRIMARY KEY,
    run_id           TEXT NOT NULL REFERENCES runs(id),
    task_id          TEXT NOT NULL,
    prompt           TEXT NOT NULL,
    expected_outcome TEXT
);

CREATE TABLE IF NOT EXISTS scores (
    id            TEXT PRIMARY KEY,
    task_run_id   TEXT NOT NULL REFERENCES task_runs(id),
    axis          TEXT NOT NULL,
    score         INTEGER NOT NULL,
    justification TEXT NOT NULL DEFAULT ''
);
"""


def init_db(conn: sqlite3.Connection) -> None:
    """Run DDL to create tables if they don't exist."""
    conn.executescript(DDL)
    conn.commit()


def get_connection(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    init_db(conn)
    return conn


# ---------------------------------------------------------------------------
# Run helpers
# ---------------------------------------------------------------------------

def get_all_runs(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute(
        "SELECT id, dataset, agent, created_at, avg_score FROM runs ORDER BY created_at DESC"
    ).fetchall()
    return [dict(r) for r in rows]


def get_run(conn: sqlite3.Connection, run_id: str) -> Optional[dict]:
    row = conn.execute(
        "SELECT id, dataset, agent, created_at, avg_score FROM runs WHERE id = ?",
        (run_id,),
    ).fetchone()
    return dict(row) if row else None


def get_run_preceding(
    conn: sqlite3.Connection, run_id: str, dataset: str
) -> Optional[str]:
    """Return the id of the run immediately before *run_id* on the same dataset."""
    row = conn.execute(
        """
        SELECT id FROM runs
        WHERE dataset = ? AND id != ?
          AND created_at < (SELECT created_at FROM runs WHERE id = ?)
        ORDER BY created_at DESC
        LIMIT 1
        """,
        (dataset, run_id, run_id),
    ).fetchone()
    return row["id"] if row else None


# ---------------------------------------------------------------------------
# Score helpers
# ---------------------------------------------------------------------------

def get_scores_for_run(conn: sqlite3.Connection, run_id: str) -> list[dict]:
    """Return flat score rows for every task in a run.

    Each row: {task_id, prompt, axis, score, justification}
    """
    rows = conn.execute(
        """
        SELECT tr.task_id, tr.prompt, s.axis, s.score, s.justification
        FROM task_runs tr
        JOIN scores s ON s.task_run_id = tr.id
        WHERE tr.run_id = ?
        ORDER BY tr.task_id, s.axis
        """,
        (run_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def has_regression_vs_prior(conn: sqlite3.Connection, run_id: str) -> bool:
    """Return True if this run's avg_score is lower than the preceding run's."""
    run = get_run(conn, run_id)
    if run is None or run["avg_score"] is None:
        return False
    prior_id = get_run_preceding(conn, run_id, run["dataset"])
    if prior_id is None:
        return False
    prior = get_run(conn, prior_id)
    if prior is None or prior["avg_score"] is None:
        return False
    return run["avg_score"] < prior["avg_score"]
