#!/usr/bin/env bash
set -euo pipefail

# One-command local start.
# Requires Docker Desktop (or docker engine + docker compose plugin).

if ! command -v docker >/dev/null 2>&1; then
  echo "❌ Docker not found."
  echo "\nRun without Docker:"
  echo "  1) Backend: cd backend && python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8000"
  echo "  2) Frontend: cd frontend && npm install && npm run dev"
  exit 1
fi

if ! docker compose version >/dev/null 2>&1; then
  echo "❌ 'docker compose' not available. Install Docker Desktop or the Docker Compose plugin."
  exit 1
fi

echo "✅ Starting backend (8000) + frontend (5173) via Docker Compose…"
echo "   - Frontend: http://localhost:5173"
echo "   - Backend:  http://localhost:8000/api/health"

docker compose up --build
