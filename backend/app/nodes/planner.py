from __future__ import annotations

import uuid
import re
from typing import Any

from ..schemas import ProjectState, SearchPlan, PlanItem
from ..connectors.base import SourceCapabilities
from ..llm_utils import structured_generate
from .utils import stable_hash


KNOWN_TITLES = [
    "Senior Product Designer",
    "Product Designer",
    "Lead Product Designer",
    "UX Designer",
    "Senior UX Designer",
    "Interaction Designer",
    "Staff Product Designer",
    "Principal Product Designer",
    "Product Design Manager",
    "Design Lead",
    "UX/UI Designer",
]

ADJACENT_TITLES = [
    "Interaction Designer",
    "UX Designer",
    "Senior Interaction Designer",
    "UX Researcher",
    "UX Engineer",
    "Visual Designer",
]

DOMAIN_KEYWORDS = ["b2b", "saas", "enterprise", "fintech", "healthcare", "developer tools", "security"]


def _extract_titles(text: str) -> list[str]:
    found = []
    for t in KNOWN_TITLES:
        if re.search(re.escape(t), text, re.I):
            found.append(t)
    if not found:
        # fallback to any "designer" phrase
        m = re.search(r"(Senior|Lead|Staff|Principal)?\s*(Product|UX|UI)?\s*Designer", text, re.I)
        if m:
            found.append(m.group(0).strip())
    return found[:3]


def _extract_domain_terms(text: str) -> list[str]:
    t = text.lower()
    out = []
    for kw in DOMAIN_KEYWORDS:
        if kw in t:
            out.append(kw)
    return out[:3]


def planner_node(state: ProjectState, capabilities: SourceCapabilities) -> ProjectState:
    rb = state.role_brief
    rubric = state.rubric
    if rb is None or rubric is None:
        return state

    # If user has manually locked plan, do not overwrite it.
    if state.search_plan is not None and state.meta.get("plan_locked"):
        state.last_step = "plan"
        return state

    # Cache key: depends on rubric + constraints + capabilities + intake_hash
    plan_from = stable_hash({
        "rubric": rubric.model_dump(mode="json"),
        "constraints": state.intake.constraints.model_dump(mode="json"),
        "capabilities": capabilities.__dict__,
        "intake_hash": state.meta.get("intake_hash"),
    })

    if state.search_plan is not None and state.meta.get("plan_from") == plan_from:
        state.last_step = "plan"
        return state

    # LLM (optional)
    llm_obj = structured_generate(
        SearchPlan,
        system_prompt=(
            "You are a search strategy planner for recruiting. Given a rubric and source capabilities, "
            "create multiple query+filter plan items in buckets: precision, balanced, explore, counterbias. "
            "Ensure filters are supported. Make query strings readable."
        ),
        user_prompt=(
            f"RUBRIC:\n{rubric.model_dump()}\n\n"
            f"SOURCE_CAPABILITIES:\n{capabilities.__dict__}\n\n"
            f"CONSTRAINTS:\n{state.intake.constraints.model_dump()}\n\n"
            "Return SearchPlan."
        ),
    )
    if llm_obj is not None:
        state.search_plan = llm_obj
        state.meta["plan_from"] = plan_from
        state.meta["plan_hash"] = stable_hash(llm_obj.model_dump(mode="json"))
        state.last_step = "plan"
        return state

    jd = state.intake.job_description or ""
    notes = state.intake.hiring_manager_notes or ""
    titles = _extract_titles(jd + "\n" + notes)
    if not titles:
        titles = ["Product Designer"]

    domain_terms = _extract_domain_terms(jd + "\n" + notes)
    must_skills = list(dict.fromkeys(state.intake.constraints.must_have_skills + [kw for c in rubric.criteria if c.required for kw in c.keywords]))
    must_skills = [s for s in must_skills if s and s.lower() not in {"years", "experience"}]

    # Build filters
    c = state.intake.constraints
    base_filters: dict[str, Any] = {}
    if c.location:
        base_filters["location"] = c.location
    if c.remote_ok is not None:
        base_filters["remote_ok"] = c.remote_ok
    if c.years_min is not None:
        base_filters["years_min"] = c.years_min
    if c.years_max is not None:
        base_filters["years_max"] = c.years_max
    if c.industries:
        base_filters["industries_any"] = c.industries
    if c.exclude_keywords:
        base_filters["exclude_keywords"] = c.exclude_keywords

    plan_items: list[PlanItem] = []

    def add_item(bucket: str, query: str, filters: dict[str, Any], rationale: str):
        plan_items.append(PlanItem(
            id="plan_" + uuid.uuid4().hex[:8],
            strategy_bucket=bucket,  # type: ignore
            query_string=query,
            filters=filters,
            rationale=rationale,
        ))

    # Precision: titles + must skills + domain
    q_titles = " OR ".join([f'"{t}"' for t in titles])
    q_skills = " AND ".join([f'"{s}"' for s in must_skills[:3]]) if must_skills else ""
    q_domain = " OR ".join([f'"{d}"' for d in domain_terms]) if domain_terms else ""

    precision_parts = [f"({q_titles})"]
    if q_skills:
        precision_parts.append(q_skills)
    if q_domain:
        precision_parts.append(f"({q_domain})")
    precision_query = " AND ".join(precision_parts)

    precision_filters = dict(base_filters)
    if must_skills:
        precision_filters["skills_any"] = must_skills[:5]
    precision_filters["title_any"] = titles

    add_item(
        "precision",
        precision_query,
        precision_filters,
        "High precision: targets non-negotiables and core title alignment.",
    )

    # Balanced: broader skills_any and fewer constraints
    balanced_filters = dict(base_filters)
    balanced_filters["title_any"] = list(dict.fromkeys(titles + ["UX Designer", "Interaction Designer"]))[:5]
    if must_skills:
        balanced_filters["skills_any"] = must_skills[:8]
    balanced_query = f"({q_titles} OR \"UX Designer\" OR \"Interaction Designer\")"
    if domain_terms:
        balanced_query += " AND (" + " OR ".join([f'"{d}"' for d in domain_terms]) + ")"
    add_item(
        "balanced",
        balanced_query,
        balanced_filters,
        "Balanced: expands adjacent titles while keeping key domain terms.",
    )

    # Explore: adjacent titles + fewer skills
    explore_filters = dict(base_filters)
    explore_filters["title_any"] = ADJACENT_TITLES[:6]
    if must_skills:
        explore_filters["skills_any"] = must_skills[:4]
    explore_query = "(" + " OR ".join([f'"{t}"' for t in ADJACENT_TITLES[:6]]) + ")"
    if must_skills:
        explore_query += " AND (" + " OR ".join([f'"{s}"' for s in must_skills[:4]]) + ")"
    add_item(
        "explore",
        explore_query,
        explore_filters,
        "Exploration: adjacent titles and transferable skill signals.",
    )

    # Counter-bias: relax industry constraint (if any) and rely on core skills
    counter_filters = dict(base_filters)
    counter_filters.pop("industries_any", None)
    if must_skills:
        counter_filters["skills_any"] = must_skills[:6]
    counter_filters["title_any"] = list(dict.fromkeys(titles + ["Product Designer", "Senior Product Designer"]))
    counter_query = f"({q_titles})"
    if must_skills:
        counter_query += " AND (" + " OR ".join([f'"{s}"' for s in must_skills[:6]]) + ")"
    add_item(
        "counterbias",
        counter_query,
        counter_filters,
        "Counter-bias: relaxes industry pedigree, keeps job-relevant skills and titles.",
    )

    sp = SearchPlan(plan_items=plan_items)
    state.search_plan = sp
    state.meta["plan_from"] = plan_from
    state.meta["plan_hash"] = stable_hash(sp.model_dump(mode="json"))
    state.last_step = "plan"
    return state
