# AgentEval Lab — Quickstart

## Prerequisites

- Python 3.11+
- Node 18+
- npm

## Clone and run demo

Run the full v1 vs v2 agent comparison from a single command:

```bash
git clone <repo-url>
cd agent-eval-lab
bash record_demo.sh
```

The script will:
1. Install Python and Node dependencies
2. Seed the SQLite database with two demo runs
3. Start the FastAPI backend on port 8000
4. Start the Next.js dashboard on port 3000
5. Print clickable URLs

## Open the dashboard

| View          | URL                                                        |
|---------------|------------------------------------------------------------|
| Runs list     | http://localhost:3000/runs                                 |
| Trace r_001   | http://localhost:3000/runs/r_001                           |
| Trace r_002   | http://localhost:3000/runs/r_002                           |
| Compare view  | http://localhost:3000/compare?a=r_001&b=r_002              |
| API docs      | http://localhost:8000/docs                                 |

## What you'll see

The **Runs list** shows two runs: `r_001` (v1 baseline, avg score 4.3) and `r_002` (v2 regression, avg score 3.0). Clicking a run opens the **Trace viewer**, which shows collapsible agent steps with per-axis rubric scores and judge justifications. The **Compare view** puts `r_001` and `r_002` side-by-side: tasks where v2 scored worse display a red **regression** badge alongside the judge's explanation, making it immediately obvious which prompts the tweaked system prompt broke.

> **Screenshot:** `docs/screenshot.png` — replace with a real capture after running the demo.
> **Demo GIF:** `docs/demo.gif` — replace with a `terminalizer` recording (`brew install terminalizer`).

## Running tests

```bash
pip install -e ".[dev]"
pytest tests/ -q
```

## Manual API exploration

Interactive Swagger UI is available at http://localhost:8000/docs once the backend is running.
