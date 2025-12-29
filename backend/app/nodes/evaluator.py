from __future__ import annotations

from typing import Dict, List, Tuple
import re

from ..schemas import ProjectState, EvaluationMatrix, CandidateScore, CriterionScore


def _find_snippets(snippets: list[tuple[str, str]], keywords: list[str]) -> list[str]:
    # snippets: list of (id, text)
    kws = [k.lower() for k in keywords if k]
    if not kws:
        return []
    hits = []
    for sid, txt in snippets:
        t = txt.lower()
        if any(k in t for k in kws):
            hits.append(sid)
    return hits


def evaluator_node(state: ProjectState) -> ProjectState:
    rubric = state.rubric
    if rubric is None or not state.dossiers:
        return state

    cmin = state.intake.constraints.years_min

    candidate_scores: list[CandidateScore] = []

    for cid, dossier in state.dossiers.items():
        snips = [(s.snippet_id, s.text) for s in dossier.evidence_snippets]
        resume_text = dossier.resume_text.lower()

        gate_pass = True
        criterion_scores: list[CriterionScore] = []
        total = 0.0

        for crit in rubric.criteria:
            evidence_ids: list[str] = []
            score = 0.0

            # Special handling: years criterion if name contains 'experience'
            if "experience" in crit.name.lower() and cmin is not None:
                if dossier.years_experience >= int(cmin):
                    score = 4.0
                    evidence_ids = []
                    conf = "high"
                else:
                    score = 0.0
                    conf = "high"
                rationale = f"{dossier.years_experience} years vs target {cmin}+."
                needs_val = False
            else:
                evidence_ids = _find_snippets(snips, crit.keywords)
                # Also allow keyword match in full text
                kw_hits = 0
                for kw in crit.keywords:
                    if kw and kw.lower() in resume_text:
                        kw_hits += 1

                if crit.required:
                    score = 4.0 if (evidence_ids or kw_hits > 0) else 0.0
                else:
                    # score by number of distinct keyword hits
                    score = float(min(4, kw_hits))
                    if kw_hits == 0 and evidence_ids:
                        score = 2.0

                # Confidence heuristic
                if score == 0:
                    conf = "low"
                elif len(evidence_ids) >= 2 or kw_hits >= 3:
                    conf = "high"
                else:
                    conf = "medium"

                rationale = "Matched keywords: " + ", ".join([kw for kw in crit.keywords if kw and kw.lower() in resume_text][:5])
                needs_val = (conf == "low" and score > 0) or (score < 2 and crit.weight >= 3)

            if crit.required and score < 4.0:
                gate_pass = False

            total += score * float(crit.weight)

            criterion_scores.append(CriterionScore(
                criterion_id=crit.id,
                score=score,
                evidence_snippet_ids=evidence_ids[:6],
                confidence=conf,  # type: ignore
                needs_validation=needs_val,
                rationale=rationale,
            ))

        candidate_scores.append(CandidateScore(
            candidate_id=cid,
            gate_pass=gate_pass,
            total_weighted_score=round(total, 2),
            criterion_scores=criterion_scores,
        ))

    candidate_scores.sort(key=lambda cs: cs.total_weighted_score, reverse=True)
    state.evaluation = EvaluationMatrix(candidate_scores=candidate_scores)
    state.last_step = "evaluate"
    return state
