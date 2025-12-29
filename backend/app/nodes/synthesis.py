from __future__ import annotations

from ..schemas import ProjectState, FinalShortlistReport, Finalist


def _question_for_risk(risk: str) -> str:
    # Simple templated interview questions
    r = risk.lower()
    if "design system" in r or "component" in r:
        return "Tell me about a design system or component library you built or scaled. What was the impact?"
    if "research" in r:
        return "Walk me through a research project you led. How did insights change the design decision?"
    if "stakeholder" in r or "collab" in r:
        return "Describe a time you aligned multiple stakeholders with conflicting goals. What did you do?"
    if "0" in r or "0→1" in r or "mvp" in r:
        return "Describe a 0→1 project you owned. How did you validate the problem and ship an MVP?"
    return f"Can you share evidence or examples related to: {risk}?"


def synthesis_node(state: ProjectState) -> ProjectState:
    rubric = state.rubric
    evalm = state.evaluation
    if rubric is None or evalm is None:
        return state

    crit_by_id = {c.id: c for c in rubric.criteria}

    # pick top gate-pass candidates
    gate = [cs for cs in evalm.candidate_scores if cs.gate_pass]
    gate.sort(key=lambda cs: cs.total_weighted_score, reverse=True)

    finalists_ids = [cs.candidate_id for cs in gate[:4]]
    alternates_ids = [cs.candidate_id for cs in gate[4:8]]

    def build_finalist(cid: str, total: float) -> Finalist:
        dossier = state.dossiers.get(cid)
        if dossier is None:
            return Finalist(candidate_id=cid, name="", headline="", location="", total_weighted_score=total)

        snip_map = {s.snippet_id: s.text for s in dossier.evidence_snippets}

        # Find candidate score
        cs = next((x for x in evalm.candidate_scores if x.candidate_id == cid), None)
        if cs is None:
            return Finalist(candidate_id=cid, name=dossier.name, headline=dossier.headline, location=dossier.location, total_weighted_score=total)

        # Top reasons: top 3 (score * weight)
        scored = []
        for sc in cs.criterion_scores:
            crit = crit_by_id.get(sc.criterion_id)
            if not crit:
                continue
            scored.append((sc.score * crit.weight, crit, sc))
        scored.sort(key=lambda x: x[0], reverse=True)
        top = scored[:3]

        why = []
        evrefs = []
        for _, crit, sc in top:
            if sc.score <= 0:
                continue
            ev = sc.evidence_snippet_ids[:1]
            snippet_txt = snip_map.get(ev[0], "") if ev else ""
            if snippet_txt:
                why.append(f"{crit.name} — evidence: {snippet_txt[:160]}")
            else:
                why.append(f"{crit.name} — supported by resume keywords.")
            evrefs.extend(ev)

        # Risks: low score or needs_validation on high weight criteria
        risks = []
        for _, crit, sc in scored:
            if crit.weight >= 3 and (sc.score <= 1 or sc.needs_validation):
                risks.append(crit.name)
        risks = list(dict.fromkeys(risks))[:4]
        questions = [_question_for_risk(r) for r in risks[:3]]

        return Finalist(
            candidate_id=cid,
            name=dossier.name,
            headline=dossier.headline,
            location=dossier.location,
            why_match=why[:6],
            evidence_refs=evrefs[:6],
            risks=risks,
            interview_questions=questions,
            total_weighted_score=total,
        )

    finalists = [build_finalist(cid, next(cs.total_weighted_score for cs in gate if cs.candidate_id == cid)) for cid in finalists_ids]
    alternates = [build_finalist(cid, next(cs.total_weighted_score for cs in gate if cs.candidate_id == cid)) for cid in alternates_ids]

    process_summary = f"Generated shortlist from {len(state.dossiers)} dossiers using {len(state.search_plan.plan_items) if state.search_plan else 0} planned searches."

    state.shortlist = FinalShortlistReport(
        finalists=finalists,
        alternates=alternates,
        process_summary=process_summary,
    )
    state.last_step = "shortlist"
    return state
