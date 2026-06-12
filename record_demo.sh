#!/usr/bin/env bash
# record_demo.sh — run the full AgentEval Lab demo end-to-end.
#
# Usage: bash record_demo.sh
#
# What it does:
#   1. Checks prerequisites (python3, pip, node, npm)
#   2. Installs Python and Node dependencies
#   3. Seeds the SQLite DB with two demo runs (r_001 baseline vs r_002 regression)
#   4. Starts the FastAPI backend on port 8000
#   5. Starts the Next.js dashboard on port 3000
#   6. Prints dashboard URLs

set -euo pipefail

# Clean up background servers on exit
trap 'echo ""; echo "Shutting down servers..."; kill $(jobs -p) 2>/dev/null || true' EXIT

# ---------------------------------------------------------------------------
# Colours
# ---------------------------------------------------------------------------
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
ok()   { echo -e "${GREEN}✓${NC} $*"; }
info() { echo -e "${YELLOW}→${NC} $*"; }
err()  { echo -e "${RED}✗ $*${NC}" >&2; exit 1; }

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║       AgentEval Lab — Demo Runner        ║"
echo "╚══════════════════════════════════════════╝"
echo ""

# ---------------------------------------------------------------------------
# 1. Pre-flight checks
# ---------------------------------------------------------------------------
info "Checking prerequisites..."
command -v python3 >/dev/null 2>&1 || err "python3 not found. Install Python 3.11+"
command -v pip    >/dev/null 2>&1 || err "pip not found. Install pip."
command -v node   >/dev/null 2>&1 || err "node not found. Install Node 18+"
command -v npm    >/dev/null 2>&1 || err "npm not found. Install npm."
ok "Prerequisites satisfied"

# ---------------------------------------------------------------------------
# 2. Install Python deps
# ---------------------------------------------------------------------------
info "Installing Python dependencies..."
pip install -e . -q
ok "Python dependencies installed"

# ---------------------------------------------------------------------------
# 3. Install Node deps
# ---------------------------------------------------------------------------
info "Installing Node dependencies..."
(cd web && npm install --silent)
ok "Node dependencies installed"

# ---------------------------------------------------------------------------
# 4. Seed DB
# ---------------------------------------------------------------------------
info "Seeding database..."
python3 scripts/seed_demo.py
ok "Database seeded"

# ---------------------------------------------------------------------------
# Helper: wait for a port to accept connections
# ---------------------------------------------------------------------------
wait_for_port() {
    local port=$1
    local label=$2
    for i in $(seq 1 20); do
        if curl -s "http://localhost:${port}" >/dev/null 2>&1; then
            ok "${label} ready on port ${port}"
            return 0
        fi
        sleep 1
    done
    err "${label} did not become ready on port ${port} after 20 seconds"
}

# ---------------------------------------------------------------------------
# Helper: check if a port is already in use
# ---------------------------------------------------------------------------
port_in_use() {
    local port=$1
    if command -v lsof >/dev/null 2>&1; then
        lsof -ti:"${port}" >/dev/null 2>&1
    elif command -v ss >/dev/null 2>&1; then
        ss -ltnp 2>/dev/null | grep -q ":${port} "
    else
        # Fallback: try to connect
        (echo >/dev/tcp/localhost/"${port}") 2>/dev/null
    fi
}

# ---------------------------------------------------------------------------
# 5. Start FastAPI backend
# ---------------------------------------------------------------------------
if port_in_use 8000; then
    err "Port 8000 is already in use. Kill the process and retry."
fi

info "Starting FastAPI backend on port 8000..."
uvicorn aelab.api:app --port 8000 --reload --log-level warning &
wait_for_port 8000 "FastAPI"

# ---------------------------------------------------------------------------
# 6. Start Next.js dashboard
# ---------------------------------------------------------------------------
if port_in_use 3000; then
    err "Port 3000 is already in use. Kill the process and retry."
fi

info "Starting Next.js dashboard on port 3000..."
(cd web && npm run dev -- --port 3000) &
wait_for_port 3000 "Next.js"

# ---------------------------------------------------------------------------
# 7. Print URLs
# ---------------------------------------------------------------------------
echo ""
echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║                    Demo is running!                             ║"
echo "╠══════════════════════════════════════════════════════════════════╣"
printf "║  %-18s  %-43s║\n" "Runs list:"   "http://localhost:3000/runs"
printf "║  %-18s  %-43s║\n" "Trace r_001:" "http://localhost:3000/runs/r_001"
printf "║  %-18s  %-43s║\n" "Trace r_002:" "http://localhost:3000/runs/r_002"
printf "║  %-18s  %-43s║\n" "Compare view:" "http://localhost:3000/compare?a=r_001&b=r_002"
printf "║  %-18s  %-43s║\n" "API docs:"    "http://localhost:8000/docs"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""
echo "Press Ctrl-C to stop all servers."
echo ""

# Keep script alive until Ctrl-C
wait
