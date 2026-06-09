# AgentEval Lab

> **Work in Progress** — M1 (scaffold) complete. Core functionality ships in M2–M6; see the Roadmap below.

[![CI](https://github.com/agenteval-lab/agent-eval-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/agenteval-lab/agent-eval-lab/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**A local-first evaluation harness for LLM agents.**

You define a dataset of tasks, point it at an agent, and get back per-task traces + rubric-graded scores from an LLM judge. A web dashboard lets you browse runs, inspect step-by-step traces, and compare two runs to spot regressions.

---

## Why this exists

The loudest complaint in the AI agent community right now is that teams ship agents without knowing if they actually work. Unit tests don't capture multi-step reasoning quality. Vibes-based "looks good to me" eval doesn't scale. There's no dominant OSS pattern yet — most teams glue together a notebook and a spreadsheet.

AgentEval Lab is an opinionated reference implementation of how to evaluate agents *properly*: rubrics, judges, traces, and regression diffs.

---

## What works now (M1)

- **Python package** — `aelab` installs via `pip install -e ".[dev]"`, exposes an `aelab` CLI entry-point, and reports `aelab.__version__ == "0.1.0"`.
- **Module stubs** — `agent`, `runner`, `judge`, `db`, `api`, and `tools` exist as importable stubs that raise `NotImplementedError` so downstream tests can wire up before implementations land.
- **Dev tooling** — `ruff` (lint + import sort) and `pytest` configured in `pyproject.toml`; scaffold tests verify the version string and that stubs raise correctly.
- **CI** — GitHub Actions workflow runs `ruff check` and `pytest` on every push and pull request.
- **Next.js scaffold** — `web/` bootstrapped with Next.js 14, TypeScript, and Tailwind CSS; renders a placeholder home page.
- **Repo structure** — `agents/` and `datasets/` directories in place; `.gitignore` covers Python and Node artefacts; MIT `LICENSE` present.

## Planned features

- **Agent harness** — ReAct-style agent loop with tool use (calculator, web-fetch, file-read); every thought, tool call, and observation captured as a structured trace. *(M2)*
- **Datasets** — YAML files describing tasks (`prompt`, `expected_outcome`, `rubric`); `research_qa` and `tool_use` example datasets. *(M3)*
- **CLI runner** — `aelab run dataset.yaml --agent agents/researcher.py` drives the full eval loop and emits a run ID. *(M3)*
- **LLM-as-judge** — a separate Claude call grades each trace on correctness, tool efficiency, hallucination, and format compliance; returns structured JSON scores + justifications. *(M4)*
- **Storage** — SQLite backend for runs, traces, and scores; zero external infrastructure. *(M5)*
- **REST API** — FastAPI layer that the dashboard consumes. *(M5)*
- **Dashboard** — Next.js UI: Runs list, collapsible Trace viewer, and Compare view showing per-task score deltas with a regression badge. *(M6)*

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
    db.py                   # sqlite schema + queries (stub — M5)
    api.py                  # fastapi app (stub — M5)
  agents/                   # example agent configs (M2+)
  datasets/                 # research_qa.yaml, tool_use.yaml (M3)
  tests/
    test_scaffold.py        # version + stub smoke tests
  web/                      # next.js 14 + tailwind scaffold
    src/app/
      page.tsx              # placeholder home page
      layout.tsx
    src/app/runs/           # run list + trace viewer (M6)
    src/app/compare/        # regression compare view (M6)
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
| M5 | SQLite storage + FastAPI backend | planned |
| M6 | Next.js dashboard: runs list, trace viewer, compare view | planned |

<!-- TODO: update status column as milestones ship -->

---

## License

MIT — see [LICENSE](LICENSE).
