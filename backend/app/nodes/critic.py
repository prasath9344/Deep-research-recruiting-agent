from __future__ import annotations

from ..schemas import ProjectState, QualityReport, QualityIssue


def critic_node(state: ProjectState) -> ProjectState:
    rubric = state.rubric
    evalm = state.evaluation
    if rubric is None or evalm is None:
        return state

    crit_by_id = {c.id: c for c in rubric.criteria}
    issues: list[QualityIssue] = []

    for cs in evalm.candidate_scores:
        if not cs.gate_pass:
            issues.append(QualityIssue(
                severity="blocker",
                candidate_id=cs.candidate_id,
                message="Candidate failed one or more required (non-negotiable) criteria.",
            ))

        for sc in cs.criterion_scores:
            crit = crit_by_id.get(sc.criterion_id)
            if crit is None:
                continue
            if sc.score > 0 and (not sc.evidence_snippet_ids) and "experience" not in crit.name.lower():
                issues.append(QualityIssue(
                    severity="warning",
                    candidate_id=cs.candidate_id,
                    message=f"Score for '{crit.name[:40]}…' has no snippet evidence attached (keyword-only match).",
                ))
            if crit.required and sc.score < 4:
                issues.append(QualityIssue(
                    severity="blocker",
                    candidate_id=cs.candidate_id,
                    message=f"Required criterion not met: {crit.name}",
                ))
            if sc.needs_validation:
                issues.append(QualityIssue(
                    severity="info",
                    candidate_id=cs.candidate_id,
                    message=f"Needs interview validation: {crit.name}",
                ))

    state.quality_report = QualityReport(issues=issues)
    state.last_step = "critic"
    return state
