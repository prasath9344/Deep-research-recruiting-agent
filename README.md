# Deep Research Recruiting Agent (Starter)

This is a runnable local starter that implements:
- **Front-end UX flow** (Deep-research style timeline + notebook + candidate drawer)
- **Agent graph** using **LangGraph** (Interpreter → Rubric → Planner → Search → Dossier → Evaluate → Critic → Shortlist → Feedback)
- A **configurable search connector** (ships with a mock local resume database so you can run it immediately)

## Quickstart

### Option A (easiest): Docker Compose (one command)

**Prereq:** Docker Desktop (or docker engine + docker compose plugin).

```bash
cp .env.example .env   # optional: add OPENAI_API_KEY for LLM-powered artifacts
./run.sh
```

Then open:
- Frontend: http://localhost:5173
- Backend health: http://localhost:8000/api/health

Project state is persisted in `./backend/app/storage/projects` (mounted into the API container).

### 1) Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Optional (better outputs): set `OPENAI_API_KEY` before starting the backend.

### 2) Frontend
```bash
cd frontend
npm install
npm run dev
```

Open: http://localhost:5173

## Notes
- Default data source is **Mock Resume Database** (60 synthetic resumes in `backend/app/data/mock_resumes.json`)
- To add a real connector, implement `SearchConnector` in `backend/app/connectors/`


## Sample data
See `sample_inputs.md` for copy/paste demo JD + hiring manager notes.
