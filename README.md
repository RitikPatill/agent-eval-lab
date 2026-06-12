# AgentEval Lab

> **Work in Progress** — M1 scaffold, M5 storage/API layer, and M7 compare/regression view complete. Core evaluation functionality (M2–M4, M6) ships next.

[![CI](https://github.com/agenteval-lab/agent-eval-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/agenteval-lab/agent-eval-lab/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**A local-first evaluation harness for LLM agents.**

You define a dataset of tasks, point it at an agent, and get back per-task traces + rubric-graded scores from an LLM judge. A web dashboard lets you browse runs, inspect step-by-step traces, and compare two runs to spot regressions.

---

## Why this exists

The loudest complaint in the AI agent community right now is that teams ship agents without knowing if they actually work. Unit tests don't capture multi-step reasoning quality. Vibes-based "looks good to me" eval doesn't scale. There's no dominant OSS pattern yet — most teams glue together a notebook and a spreadsheet.

AgentEval Lab is an opinionated reference implementation of how to evaluate agents *properly*: rubrics, judges, traces, and regression diffs.

---

## What works now

### M1 — Scaffold
- **Python package** — `aelab` installs via `pip install -e ".[dev]"`, exposes an `aelab` CLI entry-point, and reports `aelab.__version__ == "0.1.0"`.
- **Module stubs** — `agent`, `runner`, `judge`, `db`, `api`, and `tools` exist as importable stubs that raise `NotImplementedError` so downstream tests can wire up before implementations land.
- **Dev tooling** — `ruff` (lint + import sort) and `pytest` configured in `pyproject.toml`.
- **CI** — GitHub Actions workflow runs `ruff check` and `pytest` on every push and pull request.
- **Next.js scaffold** — `web/` bootstrapped with Next.js 14, TypeScript, and Tailwind CSS.

### M7 — Compare & Regression View
- **`aelab/db.py`** — SQLite schema (`runs`, `task_runs`, `scores`) with full query layer including `get_scores_for_run`, `get_run_preceding`, and `has_regression_vs_prior`.
- **`aelab/regression.py`** — Pure `compute_deltas` + `is_regression` functions; groups flat score rows by `task_id × axis`, computes `delta = score_b − score_a`, and flags tasks where any axis drops by ≥ 1.
- **`aelab/api.py`** — FastAPI app with CORS:
  - `GET /api/runs` — lists all runs with `has_regression` flag.
  - `GET /api/runs/{run_id}` — single run detail.
  - `GET /api/compare?a=<id>&b=<id>` — per-task score deltas, REGRESSION badges, judge justifications for both runs.
- **Dashboard pages** (`web/src/app/`):
  - `/runs` — table of runs with ⚠ regression badge and "Compare →" link.
  - `/compare` — run selector form (when no params) or full comparison table.
- **Dashboard components** (`web/src/components/`):
  - `CompareTable` — collapsible rows with per-axis score deltas and REGRESSION badge.
  - `ScoreDelta` — score chip coloured red/green/gray by sign.
  - `RunSelectorForm` — client-side two-dropdown form.
- **TypeScript types** — `web/src/types/api.ts` exports `RunItem`, `ScoreDelta`, `TaskCompare`, `CompareResponse`.
- **Tests** — `tests/test_regression.py` (8 unit tests) and `tests/test_api_compare.py` (4 integration tests); all 12 pass.

## Planned features (M2–M4, M6)

- **Agent harness** — ReAct-style agent loop with tool use (calculator, web-fetch, file-read). *(M2)*
- **Datasets** — YAML task files with `prompt`, `expected_outcome`, `rubric`. *(M3)*
- **CLI runner** — `aelab run dataset.yaml --agent agents/researcher.py`. *(M3)*
- **LLM-as-judge** — structured Claude rubric scoring per trace. *(M4)*
- **Trace viewer** — collapsible step-by-step agent trace in the dashboard. *(M6)*

---

## Architecture

```mermaid
flowchart LR
    CLI[aelab CLI] --> Harness[Agent Harness]
    Harness -->|tool calls| Tools[Tools: calc, web-fetch, file-read]
    Harness -->|trace| DB[(SQLite)]
    Harness --> Judge[LLM Judge]
    Judge -->|rubric scores| DB
    DB --> API[FastAPI]
    API --> UI[Next.js Dashboard]
    UI -->|runs / traces / compare| User((User))
    Datasets[YAML datasets] --> Harness
```

---

## Quickstart

```bash
# Install the Python package in editable mode with dev tools
pip install -e ".[dev]"

# Check the version
aelab version

# Lint
ruff check aelab/ tests/

# Run tests
pytest tests/ -q
```

The web dashboard (Next.js) requires Node.js 18+:

```bash
cd web
npm install
npm run dev
# open http://localhost:3000
```

---

## Repo layout

```
agent-eval-lab/
  aelab/                    # python package
    __init__.py             # version string
    cli.py                  # `aelab` entry-point (stub)
    agent.py                # ReAct loop (stub — M2)
    tools/                  # tool implementations (stub — M2)
    runner.py               # dataset → agent → judge → db (stub — M3)
    judge.py                # LLM-as-judge (stub — M4)
    db.py                   # sqlite schema + queries (M7)
    api.py                  # fastapi app — /api/runs, /api/compare (M7)
    regression.py           # pure delta + regression logic (M7)
  agents/                   # example agent configs (M2+)
  datasets/                 # research_qa.yaml, tool_use.yaml (M3)
  tests/
    test_scaffold.py        # version + stub smoke tests
    test_regression.py      # unit tests for regression logic (M7)
    test_api_compare.py     # integration tests for compare endpoint (M7)
  web/                      # next.js 14 + tailwind
    src/
      types/api.ts          # shared TypeScript types (M7)
      app/
        page.tsx            # placeholder home page
        layout.tsx
        runs/page.tsx       # runs list with regression badge (M7)
        compare/page.tsx    # compare view with score deltas (M7)
      components/
        CompareTable.tsx    # collapsible per-task delta table (M7)
        ScoreDelta.tsx      # coloured score chip (M7)
        RunSelectorForm.tsx # two-dropdown run picker (M7)
  .github/workflows/ci.yml  # ruff + pytest on push/PR
  pyproject.toml
```

---

## Roadmap

| Milestone | Scope | Status |
|-----------|-------|--------|
| M1 | Scaffold: package layout, CI, dev tooling, Next.js stub | complete |
| M2 | Agent harness + tools (calculator, web-fetch, file-read) | planned |
| M3 | Dataset loader + CLI runner | planned |
| M4 | LLM-as-judge with structured rubric scoring | planned |
| M5 | SQLite storage + FastAPI backend | complete (shipped in M7) |
| M6 | Next.js dashboard: runs list + trace viewer | planned |
| M7 | Compare page + regression detector | **complete** |

---

## License

MIT — see [LICENSE](LICENSE).
