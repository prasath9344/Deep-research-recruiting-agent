from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .config import settings
from .storage.file_store import ProjectStore
from .schemas import (
    ProjectState,
    Intake,
    SourceConfig,
    UserFeedback,
    Rubric,
    SearchPlan,
)
from .connectors.mock_source import MockResumeSource
from .graph import build_graph
from .nodes.utils import stable_hash


store = ProjectStore(settings.project_store_dir)

# Default connector: mock. (Extend by adding more connectors and a factory.)
def get_connector(source: SourceConfig):
    if source.type == "mock":
        return MockResumeSource(settings.mock_resume_path)
    # Placeholder for custom connectors
    raise HTTPException(status_code=400, detail="Custom source not implemented in this starter. Use mock source.")


app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CreateProjectRequest(BaseModel):
    name: str = "New Recruiting Project"


@app.get("/api/health")
def health():
    return {"ok": True, "app": settings.app_name}


@app.get("/api/sources")
def list_sources():
    return {
        "sources": [
            {
                "type": "mock",
                "label": "Mock Resume Database (local JSON)",
                "supports_count": True,
                "supported_filters": MockResumeSource(settings.mock_resume_path).capabilities().supported_filters,
            }
        ]
    }


@app.post("/api/projects", response_model=ProjectState)
def create_project(req: CreateProjectRequest):
    state = store.create(req.name)
    return state


@app.get("/api/projects", response_model=list[ProjectState])
def list_projects():
    return store.list()


@app.get("/api/projects/{project_id}", response_model=ProjectState)
def get_project(project_id: str):
    try:
        return store.load(project_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Project not found")


@app.put("/api/projects/{project_id}/intake", response_model=ProjectState)
def update_intake(project_id: str, intake: Intake):
    try:
        state = store.load(project_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Project not found")
    state.intake = intake
    state.last_step = "intake"
    store.save(state)
    return state


@app.put("/api/projects/{project_id}/source", response_model=ProjectState)
def update_source(project_id: str, source: SourceConfig):
    try:
        state = store.load(project_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Project not found")
    state.intake.source = source
    store.save(state)
    return state


@app.put("/api/projects/{project_id}/rubric", response_model=ProjectState)
def update_rubric(project_id: str, rubric: Rubric):
    """Allow UI edits to rubric weights/required flags."""
    try:
        state = store.load(project_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Project not found")
    state.rubric = rubric
    state.meta["rubric_locked"] = True
    state.meta["rubric_hash"] = stable_hash(rubric.model_dump(mode="json"))
    store.save(state)
    return state


@app.put("/api/projects/{project_id}/plan", response_model=ProjectState)
def update_plan(project_id: str, plan: SearchPlan):
    """Allow UI edits to plan items."""
    try:
        state = store.load(project_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Project not found")
    state.search_plan = plan
    state.meta["plan_locked"] = True
    state.meta["plan_hash"] = stable_hash(plan.model_dump(mode="json"))
    store.save(state)
    return state


class RunRequest(BaseModel):
    to_step: str  # role_brief | rubric | plan | calibrate | search | dossier | evaluate | critic | shortlist | feedback


@app.post("/api/projects/{project_id}/run", response_model=ProjectState)
def run_to_step(project_id: str, req: RunRequest):
    try:
        state = store.load(project_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Project not found")

    state.target_step = req.to_step

    connector = get_connector(state.intake.source)
    graph = build_graph(connector)

    out = graph.invoke(state.model_dump(mode="json"))
    new_state = ProjectState.model_validate(out)

    store.save(new_state)
    return new_state


@app.post("/api/projects/{project_id}/feedback", response_model=ProjectState)
def submit_feedback(project_id: str, feedback: UserFeedback):
    try:
        state = store.load(project_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Project not found")
    state.user_feedback = feedback
    state.target_step = "feedback"
    connector = get_connector(state.intake.source)
    graph = build_graph(connector)
    out = graph.invoke(state.model_dump(mode="json"))
    new_state = ProjectState.model_validate(out)
    store.save(new_state)
    return new_state


@app.get("/api/projects/{project_id}/candidates/{candidate_id}/resume")
def get_candidate_resume(project_id: str, candidate_id: str):
    try:
        state = store.load(project_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Project not found")
    dossier = state.dossiers.get(candidate_id)
    if dossier is None:
        raise HTTPException(status_code=404, detail="Candidate not found in project")
    return {"candidate_id": candidate_id, "resume_text": dossier.resume_text}
