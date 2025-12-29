from __future__ import annotations

from typing import Any

from ..schemas import ProjectState, SearchPlan
from ..connectors.base import SearchConnector


def calibrate_node(state: ProjectState, connector: SearchConnector) -> ProjectState:
    plan = state.search_plan
    if plan is None:
        return state

    # For each plan item, estimate yield and lightly adjust query/filters if wildly off.
    for item in plan.plan_items:
        if not item.enabled:
            continue
        try:
            count = connector.count(item.query_string, item.filters)
        except Exception:
            count = None
        item.expected_yield = count

        # Very light heuristic calibration
        if count is None:
            continue
        if count < 5:
            # broaden: remove title_any if present
            if "title_any" in item.filters and len(item.filters.get("title_any", [])) > 1:
                item.filters["title_any"] = item.filters["title_any"][:1]
            # broaden: drop years_min
            if "years_min" in item.filters:
                item.filters.pop("years_min", None)
        elif count > 200:
            # narrow: add skills_all if we have a skills_any list
            if "skills_any" in item.filters and "skills_all" not in item.filters:
                any_skills = item.filters.get("skills_any", [])
                if len(any_skills) >= 2:
                    item.filters["skills_all"] = any_skills[:2]

    state.search_plan = SearchPlan(plan_items=plan.plan_items)
    state.last_step = "calibrate"
    return state
