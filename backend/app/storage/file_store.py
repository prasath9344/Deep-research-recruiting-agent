from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Optional
from datetime import datetime, timezone
import uuid

from ..schemas import ProjectState


class ProjectStore:
    def __init__(self, root_dir: str):
        self.root = Path(root_dir)
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, project_id: str) -> Path:
        return self.root / f"{project_id}.json"

    def create(self, name: str) -> ProjectState:
        now = datetime.now(timezone.utc).isoformat()
        project_id = uuid.uuid4().hex[:12]
        state = ProjectState(
            project_id=project_id,
            name=name,
            created_at=now,
            updated_at=now,
        )
        self.save(state)
        return state

    def load(self, project_id: str) -> ProjectState:
        p = self._path(project_id)
        if not p.exists():
            raise FileNotFoundError(f"Project not found: {project_id}")
        data = json.loads(p.read_text())
        return ProjectState.model_validate(data)

    def save(self, state: ProjectState) -> None:
        now = datetime.now(timezone.utc).isoformat()
        state.updated_at = now
        p = self._path(state.project_id)
        p.write_text(json.dumps(state.model_dump(mode="json"), indent=2))

    def list(self) -> list[ProjectState]:
        projects = []
        for p in sorted(self.root.glob("*.json")):
            try:
                data = json.loads(p.read_text())
                projects.append(ProjectState.model_validate(data))
            except Exception:
                continue
        return projects

    def delete(self, project_id: str) -> None:
        p = self._path(project_id)
        if p.exists():
            p.unlink()
