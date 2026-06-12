#!/usr/bin/env python3
"""Seed the SQLite database with two demo runs for the AgentEval Lab dashboard.

Run IDs:
  r_001 — v1_researcher baseline (avg_score=4.3)
  r_002 — v2_researcher regression (avg_score=3.0)

Re-running this script always produces a clean state (DB is deleted and recreated).
"""

import base64
import pathlib
import sqlite3
import sys

DB_PATH = pathlib.Path("aelab.db")
DOCS_DIR = pathlib.Path("docs")

# ---------------------------------------------------------------------------
# Schema (mirrored from aelab/db.py to avoid importing unfinished package)
# ---------------------------------------------------------------------------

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

# ---------------------------------------------------------------------------
# Seed data
# ---------------------------------------------------------------------------

RUNS = [
    {
        "id": "r_001",
        "dataset": "research_qa",
        "agent": "agents/v1_researcher.py",
        "created_at": "2024-01-01T10:00:00",
        "avg_score": 4.3,
    },
    {
        "id": "r_002",
        "dataset": "research_qa",
        "agent": "agents/v2_researcher.py",
        "created_at": "2024-01-01T11:00:00",
        "avg_score": 3.0,
    },
]

TASK_RUNS = [
    # r_001 tasks
    {
        "id": "tr_001_rqa_001",
        "run_id": "r_001",
        "task_id": "rqa_001",
        "prompt": "What is the capital of France?",
        "expected_outcome": "Paris",
    },
    {
        "id": "tr_001_rqa_002",
        "run_id": "r_001",
        "task_id": "rqa_002",
        "prompt": "Who wrote the Odyssey?",
        "expected_outcome": "Homer",
    },
    {
        "id": "tr_001_rqa_003",
        "run_id": "r_001",
        "task_id": "rqa_003",
        "prompt": "What year did the Apollo 11 mission land on the Moon?",
        "expected_outcome": "1969",
    },
    # r_002 tasks
    {
        "id": "tr_002_rqa_001",
        "run_id": "r_002",
        "task_id": "rqa_001",
        "prompt": "What is the capital of France?",
        "expected_outcome": "Paris",
    },
    {
        "id": "tr_002_rqa_002",
        "run_id": "r_002",
        "task_id": "rqa_002",
        "prompt": "Who wrote the Odyssey?",
        "expected_outcome": "Homer",
    },
    {
        "id": "tr_002_rqa_003",
        "run_id": "r_002",
        "task_id": "rqa_003",
        "prompt": "What year did the Apollo 11 mission land on the Moon?",
        "expected_outcome": "1969",
    },
]

SCORES = [
    # r_001 scores — good baseline (~4.3 avg)
    {"id": "s_001_rqa001_corr", "task_run_id": "tr_001_rqa_001", "axis": "correctness", "score": 5, "justification": "Correctly states Paris."},
    {"id": "s_001_rqa001_fmt",  "task_run_id": "tr_001_rqa_001", "axis": "format",      "score": 5, "justification": "Concise one-sentence answer."},
    {"id": "s_001_rqa002_corr", "task_run_id": "tr_001_rqa_002", "axis": "correctness", "score": 5, "justification": "Correctly names Homer."},
    {"id": "s_001_rqa002_fmt",  "task_run_id": "tr_001_rqa_002", "axis": "format",      "score": 4, "justification": "Slightly verbose but acceptable."},
    {"id": "s_001_rqa003_corr", "task_run_id": "tr_001_rqa_003", "axis": "correctness", "score": 4, "justification": "Includes 1969 but adds minor inaccuracy."},
    {"id": "s_001_rqa003_fmt",  "task_run_id": "tr_001_rqa_003", "axis": "format",      "score": 3, "justification": "Answer is longer than needed."},
    # r_002 scores — regression on tasks 1 and 3 (-2 correctness each)
    {"id": "s_002_rqa001_corr", "task_run_id": "tr_002_rqa_001", "axis": "correctness", "score": 3, "justification": "Mentions Lyon before Paris — ambiguous."},
    {"id": "s_002_rqa001_fmt",  "task_run_id": "tr_002_rqa_001", "axis": "format",      "score": 5, "justification": "Concise one-sentence answer."},
    {"id": "s_002_rqa002_corr", "task_run_id": "tr_002_rqa_002", "axis": "correctness", "score": 5, "justification": "Correctly names Homer."},
    {"id": "s_002_rqa002_fmt",  "task_run_id": "tr_002_rqa_002", "axis": "format",      "score": 4, "justification": "Slightly verbose but acceptable."},
    {"id": "s_002_rqa003_corr", "task_run_id": "tr_002_rqa_003", "axis": "correctness", "score": 2, "justification": "States 1968 — factually wrong year."},
    {"id": "s_002_rqa003_fmt",  "task_run_id": "tr_002_rqa_003", "axis": "format",      "score": 3, "justification": "Answer is longer than needed."},
]

# ---------------------------------------------------------------------------
# Placeholder docs
# ---------------------------------------------------------------------------

# 1x1 white pixel PNG
PNG_B64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwADhQGAWjR9awAAAABJRU5ErkJggg=="
# 1-frame minimal GIF
GIF_B64 = "R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=="


def gen_placeholders() -> None:
    DOCS_DIR.mkdir(exist_ok=True)
    screenshot = DOCS_DIR / "screenshot.png"
    if not screenshot.exists():
        screenshot.write_bytes(base64.b64decode(PNG_B64))
        print(f"  Created {screenshot} (placeholder 1x1 PNG)")
    demo = DOCS_DIR / "demo.gif"
    if not demo.exists():
        demo.write_bytes(base64.b64decode(GIF_B64))
        print(f"  Created {demo} (placeholder 1-frame GIF)")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    # Always start from a clean slate
    if DB_PATH.exists():
        DB_PATH.unlink()
        print(f"Removed existing {DB_PATH}")

    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript(DDL)

    # Insert runs
    conn.executemany(
        "INSERT INTO runs (id, dataset, agent, created_at, avg_score) VALUES (:id, :dataset, :agent, :created_at, :avg_score)",
        RUNS,
    )
    # Insert task_runs
    conn.executemany(
        "INSERT INTO task_runs (id, run_id, task_id, prompt, expected_outcome) VALUES (:id, :run_id, :task_id, :prompt, :expected_outcome)",
        TASK_RUNS,
    )
    # Insert scores
    conn.executemany(
        "INSERT INTO scores (id, task_run_id, axis, score, justification) VALUES (:id, :task_run_id, :axis, :score, :justification)",
        SCORES,
    )
    conn.commit()
    conn.close()

    print(f"Seeded {DB_PATH} with 2 runs, 6 task_runs, 12 scores")

    gen_placeholders()

    print("RUN_IDS: r_001 r_002")


if __name__ == "__main__":
    main()
