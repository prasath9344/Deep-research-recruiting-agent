# Backend (FastAPI + LangGraph)

## Run locally

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # (Windows: .venv\Scripts\activate)
pip install -r requirements.txt

# Optional: enable LLM-powered artifacts
export OPENAI_API_KEY="your_key"
export OPENAI_MODEL="gpt-4o-mini"

uvicorn app.main:app --reload --port 8000
```

Health check: http://localhost:8000/api/health
