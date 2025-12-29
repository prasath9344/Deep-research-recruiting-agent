from __future__ import annotations

import re
import uuid

from ..schemas import ProjectState, Rubric, RubricCriterion
from ..llm_utils import structured_generate
from .utils import stable_hash


def _kw_from_text(s: str) -> list[str]:
    # Extract a few useful keywords from a sentence-like string
    s = s.strip()
    s = re.sub(r"[^a-zA-Z0-9\s\+→\-]", " ", s)
    parts = [p.lower() for p in s.split() if len(p) >= 3]
    # keep order, drop stopwords
    stop = {"with","and","the","for","you","are","will","have","this","that","from","into","our","your","able","work","years"}
    out = []
    for p in parts:
        if p in stop:
            continue
        if p not in out:
            out.append(p)
    return out[:8]


def rubric_node(state: ProjectState) -> ProjectState:
    rb = state.role_brief
    if rb is None:
        return state

    rb_hash = stable_hash(rb.model_dump(mode="json"))
    state.meta["role_brief_hash"] = rb_hash

    # If user has manually locked rubric, do not overwrite it.
    if state.rubric is not None and state.meta.get("rubric_locked"):
        # Track drift if role brief changed since rubric was generated.
        if state.meta.get("rubric_from") and state.meta.get("rubric_from") != rb_hash:
            state.meta["rubric_drift"] = True
        state.last_step = "rubric"
        return state

    # Cache: if rubric already produced for this role brief, skip regeneration.
    if state.rubric is not None and state.meta.get("rubric_from") == rb_hash:
        state.last_step = "rubric"
        return state

    # LLM (optional)
    llm_obj = structured_generate(
        Rubric,
        system_prompt=(
            "You are a hiring rubric designer. Convert a RoleBrief into a weighted rubric. "
            "Non-negotiables should be required criteria. Provide concise scoring guides and keywords."
        ),
        user_prompt=f"ROLE BRIEF:\n{rb.model_dump()}\n\nReturn Rubric.",
    )
    if llm_obj is not None:
        state.rubric = llm_obj
        state.meta["rubric_from"] = rb_hash
        state.meta["rubric_hash"] = stable_hash(llm_obj.model_dump(mode="json"))
        state.last_step = "rubric"
        return state

    criteria: list[RubricCriterion] = []

    # Required criteria from non-negotiables
    for item in rb.non_negotiables[:10]:
        cid = "crit_" + uuid.uuid4().hex[:8]
        criteria.append(RubricCriterion(
            id=cid,
            name=item,
            weight=5.0,
            required=True,
            scoring_guide="0 = no evidence. 4 = clear evidence with impact.",
            keywords=_kw_from_text(item),
        ))

    # Strong signals
    for item in rb.strong_signals[:10]:
        cid = "crit_" + uuid.uuid4().hex[:8]
        criteria.append(RubricCriterion(
            id=cid,
            name=item,
            weight=3.0,
            required=False,
            scoring_guide="0 = none. 2 = some evidence. 4 = strong repeated evidence.",
            keywords=_kw_from_text(item),
        ))

    # Culture as a criterion (light weight by default)
    if rb.culture_signals:
        cid = "crit_" + uuid.uuid4().hex[:8]
        criteria.append(RubricCriterion(
            id=cid,
            name="Culture & collaboration signals",
            weight=2.0,
            required=False,
            scoring_guide="0 = no signal. 4 = repeated evidence of collaboration/ownership.",
            keywords=["collaboration","ownership","stakeholder","facilitated","mentored","communication"],
        ))

    # Years-of-experience constraint (optional)
    c = state.intake.constraints
    if c.years_min is not None:
        cid = "crit_" + uuid.uuid4().hex[:8]
        criteria.append(RubricCriterion(
            id=cid,
            name=f"Meets target experience ({c.years_min}+ years)",
            weight=4.0,
            required=True,
            scoring_guide="0 = below target. 4 = meets or exceeds target.",
            keywords=["experience","years"],
        ))

    rub = Rubric(criteria=criteria, disqualifiers=rb.red_flags)
    state.rubric = rub
    state.meta["rubric_from"] = rb_hash
    state.meta["rubric_hash"] = stable_hash(rub.model_dump(mode="json"))
    state.last_step = "rubric"
    return state
