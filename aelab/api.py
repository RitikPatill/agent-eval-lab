"""FastAPI service."""

import logging
import os
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from aelab import db as _db
from aelab.regression import compute_deltas, is_regression

logger = logging.getLogger(__name__)

app = FastAPI(title="AgentEval Lab API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_DB_PATH = os.environ.get("AELAB_DB", "./aelab.db")


def _conn():
    return _db.get_connection(_DB_PATH)


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class RunItem(BaseModel):
    id: str
    dataset: str
    agent: str
    created_at: str
    avg_score: Optional[float]
    has_regression: bool


class ScoreDeltaModel(BaseModel):
    axis: str
    score_a: int
    score_b: int
    delta: int
    just_a: str
    just_b: str


class TaskCompare(BaseModel):
    task_id: str
    prompt: str
    deltas: list[ScoreDeltaModel]
    has_regression: bool


class CompareResponse(BaseModel):
    run_a: dict
    run_b: dict
    tasks: list[TaskCompare]
    regression_count: int


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/api/runs", response_model=list[RunItem])
def list_runs():
    conn = _conn()
    try:
        runs = _db.get_all_runs(conn)
        result = []
        for r in runs:
            has_reg = _db.has_regression_vs_prior(conn, r["id"])
            result.append(RunItem(**r, has_regression=has_reg))
        return result
    finally:
        conn.close()


@app.get("/api/runs/{run_id}")
def get_run(run_id: str):
    conn = _conn()
    try:
        run = _db.get_run(conn, run_id)
        if run is None:
            raise HTTPException(status_code=404, detail=f"Run {run_id!r} not found")
        run["has_regression"] = _db.has_regression_vs_prior(conn, run_id)
        return run
    finally:
        conn.close()


@app.get("/api/compare", response_model=CompareResponse)
def compare_runs(a: str, b: str):
    conn = _conn()
    try:
        run_a = _db.get_run(conn, a)
        if run_a is None:
            raise HTTPException(status_code=404, detail=f"Run {a!r} not found")
        run_b = _db.get_run(conn, b)
        if run_b is None:
            raise HTTPException(status_code=404, detail=f"Run {b!r} not found")

        scores_a = _db.get_scores_for_run(conn, a)
        scores_b = _db.get_scores_for_run(conn, b)
    finally:
        conn.close()

    task_dicts = compute_deltas(scores_a, scores_b)
    tasks = [TaskCompare(**t) for t in task_dicts]
    regression_count = sum(1 for t in tasks if t.has_regression)

    return CompareResponse(
        run_a=run_a,
        run_b=run_b,
        tasks=tasks,
        regression_count=regression_count,
    )
