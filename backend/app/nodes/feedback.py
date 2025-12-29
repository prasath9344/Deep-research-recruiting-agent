from __future__ import annotations

from ..schemas import ProjectState, FeedbackSummary, Rubric, SearchPlan


def feedback_node(state: ProjectState) -> ProjectState:
    fb = state.user_feedback
    if fb is None:
        return state

    suggestions_rubric = []
    suggestions_plan = []

    if fb.rubric_overweight:
        suggestions_rubric.append(
            "Reduce weight for: " + ", ".join(fb.rubric_overweight[:5]) + "."
        )

    if fb.outcome_rating is not None and fb.outcome_rating <= 2:
        suggestions_plan.append("Broaden search: add more exploratory queries and relax overly strict filters (years/location/industry).")

    if fb.process_rating is not None and fb.process_rating <= 2:
        suggestions_plan.append("Improve transparency: attach evidence snippets to all non-zero rubric scores and show which HM note each criterion comes from.")

    if fb.notes:
        suggestions_plan.append("User notes: " + fb.notes[:200])

    summary = "Feedback captured. " + (" | ".join(suggestions_rubric + suggestions_plan) if (suggestions_rubric or suggestions_plan) else "No actionable changes detected.")

    state.feedback_summary = FeedbackSummary(
        summary=summary,
        rubric_suggestions=suggestions_rubric,
        plan_suggestions=suggestions_plan,
    )
    state.last_step = "feedback"
    return state
