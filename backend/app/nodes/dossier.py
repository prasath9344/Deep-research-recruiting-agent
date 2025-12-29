from __future__ import annotations

import re
import uuid

from ..schemas import ProjectState, CandidateDossier, EvidenceSnippet
from ..connectors.base import SearchConnector


def _make_snippets(resume_text: str, max_snips: int = 30) -> list[EvidenceSnippet]:
    lines = [ln.rstrip() for ln in resume_text.splitlines()]
    snippets = []
    for idx, ln in enumerate(lines, start=1):
        s = ln.strip()
        if not s:
            continue
        # Prefer bullet lines and experience bullets
        if s.startswith("•") or s.startswith("-") or "•" in s or s.startswith("Summary") or s.startswith("Experience") or s.startswith("Skills"):
            sid = "snip_" + uuid.uuid4().hex[:10]
            snippets.append(EvidenceSnippet(snippet_id=sid, text=s, line_number=idx))
        elif len(s) > 40 and len(snippets) < 8:
            sid = "snip_" + uuid.uuid4().hex[:10]
            snippets.append(EvidenceSnippet(snippet_id=sid, text=s, line_number=idx))
        if len(snippets) >= max_snips:
            break
    return snippets


def dossier_node(state: ProjectState, connector: SearchConnector) -> ProjectState:
    cand_set = state.candidate_set
    if cand_set is None:
        return state

    dossiers = {}
    for hit in cand_set.candidates:
        raw = connector.fetch_candidate(hit.candidate_id)
        resume_text = raw.get("resume_text", "")
        snippets = _make_snippets(resume_text)
        summary = f"{raw.get('headline','')} with {raw.get('years_experience',0)}+ years; skills include {', '.join(raw.get('skills', [])[:6])}."
        dossiers[hit.candidate_id] = CandidateDossier(
            candidate_id=hit.candidate_id,
            name=raw.get("name",""),
            headline=raw.get("headline",""),
            location=raw.get("location",""),
            years_experience=int(raw.get("years_experience", 0)),
            industries=raw.get("industries", []),
            companies=raw.get("companies", []),
            skills=raw.get("skills", []),
            summary=summary,
            evidence_snippets=snippets,
            resume_text=resume_text,
        )

    state.dossiers = dossiers
    state.last_step = "dossier"
    return state
