Write-Host "Starting Deep Research Recruiting Agent..." -ForegroundColor Cyan

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
  Write-Host "Docker not found. Run manually:" -ForegroundColor Red
  Write-Host "  Backend: cd backend; python -m venv .venv; .venv\Scripts\activate; pip install -r requirements.txt; uvicorn app.main:app --reload --port 8000"
  Write-Host "  Frontend: cd frontend; npm install; npm run dev"
  exit 1
}

Write-Host "Frontend: http://localhost:5173" -ForegroundColor Green
Write-Host "Backend health: http://localhost:8000/api/health" -ForegroundColor Green

docker compose up --build
