from __future__ import annotations

import re
from typing import List

from ..schemas import ProjectState, RoleBrief
from ..llm_utils import structured_generate
from .utils import stable_hash


_MUST_PAT = re.compile(r"\b(must|required|non[- ]?negotiable|need to)\b", re.I)
_PREF_PAT = re.compile(r"\b(preferred|nice to have|bonus|plus)\b", re.I)
_CULT_PAT = re.compile(r"\b(culture|values|collab|collaboration|ownership|humble|team|communication|mento)\b", re.I)
_DEPR_PAT = re.compile(r"\b(not important|don't care|do not care|depriorit)\b", re.I)
_RED_PAT = re.compile(r"\b(red flag|avoid|deal[- ]?breaker|no\b)\b", re.I)


def _split_lines(text: str) -> List[str]:
    lines = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s:
            continue
        # remove bullet markers
        s = re.sub(r"^[\-\*•\u2022\d\.\)\s]+", "", s).strip()
        if s:
            lines.append(s)
    return lines


def _pick(lines: List[str], pat: re.Pattern, limit: int = 8) -> List[str]:
    out = []
    for ln in lines:
        if pat.search(ln):
            out.append(ln)
        if len(out) >= limit:
            break
    return out


def interpreter_node(state: ProjectState) -> ProjectState:
    jd = state.intake.job_description or ""
    notes = state.intake.hiring_manager_notes or ""
    constraints = state.intake.constraints.model_dump()
    intake_hash = stable_hash(state.intake.model_dump(mode="json"))

    state.meta["intake_hash"] = intake_hash

    # Cache: if role brief already produced for this exact intake, skip regeneration.
    if state.role_brief is not None and state.meta.get("role_brief_from") == intake_hash:
        state.last_step = "role_brief"
        return state

    # LLM path (optional)
    llm_obj = structured_generate(
        RoleBrief,
        system_prompt=(
            "You are an expert recruiter/research analyst. "
            "Extract a structured RoleBrief from a job description and hiring manager notes. "
            "Prioritize hiring manager notes when there is conflict. Keep items short and specific."
        ),
        user_prompt=(
            f"JOB DESCRIPTION:\n{jd}\n\n"
            f"HIRING MANAGER NOTES:\n{notes}\n\n"
            f"CONSTRAINTS (json):\n{constraints}\n\n"
            "Return RoleBrief."
        ),
    )
    if llm_obj is not None:
        state.role_brief = llm_obj
        state.meta["role_brief_from"] = intake_hash
        state.meta["role_brief_hash"] = stable_hash(llm_obj.model_dump(mode="json"))
        state.last_step = "role_brief"
        return state

    # Heuristic path (works offline)
    jd_lines = _split_lines(jd)
    note_lines = _split_lines(notes)

    non_neg = _pick(note_lines, _MUST_PAT, limit=10) + _pick(jd_lines, _MUST_PAT, limit=6)
    strong = _pick(note_lines, _PREF_PAT, limit=8) + _pick(jd_lines, _PREF_PAT, limit=6)
    culture = _pick(note_lines, _CULT_PAT, limit=8)
    depr = _pick(note_lines, _DEPR_PAT, limit=5)
    red = _pick(note_lines, _RED_PAT, limit=6)

    # crude role summary
    headline = ""
    for ln in jd_lines[:5]:
        if len(ln) > 20:
            headline = ln
            break
    if not headline:
        headline = "Role intake provided."
    role_summary = headline
    if constraints.get("location"):
        role_summary += f" Location: {constraints.get('location')}."
    if constraints.get("years_min"):
        role_summary += f" Target experience: {constraints.get('years_min')}+ years."

    # conflict detection (very light)
    conflicts = []
    # years conflicts: detect a number like "5+ years" in JD vs constraints
    jd_years = None
    m = re.search(r"(\d{1,2})\+?\s*years", jd, re.I)
    if m:
        try:
            jd_years = int(m.group(1))
        except Exception:
            jd_years = None
    if jd_years and constraints.get("years_min") and int(constraints["years_min"]) != jd_years:
        conflicts.append(f"JD suggests {jd_years}+ years, but constraints specify {constraints['years_min']}+.")

    rb = RoleBrief(
        role_summary=role_summary.strip(),
        non_negotiables=list(dict.fromkeys(non_neg)),  # dedupe preserving order
        strong_signals=list(dict.fromkeys(strong)),
        culture_signals=list(dict.fromkeys(culture)),
        deprioritized=list(dict.fromkeys(depr)),
        red_flags=list(dict.fromkeys(red)),
        conflicts=conflicts,
    )
    state.role_brief = rb
    state.meta["role_brief_from"] = intake_hash
    state.meta["role_brief_hash"] = stable_hash(rb.model_dump(mode="json"))
    state.last_step = "role_brief"
    return state
