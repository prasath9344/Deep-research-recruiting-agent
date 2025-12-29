from __future__ import annotations

import re
from collections import defaultdict
from typing import Any

from ..schemas import ProjectState, CandidateSet, CandidateHit, RunLogItem
from ..connectors.base import SearchConnector


def _extract_snippets(resume_text: str, terms: list[str], max_snips: int = 3) -> list[str]:
    lines = [ln.strip() for ln in resume_text.splitlines() if ln.strip()]
    out = []
    terms_l = [t.lower() for t in terms if t]
    for ln in lines:
        lnl = ln.lower()
        if any(t in lnl for t in terms_l):
            out.append(ln)
        if len(out) >= max_snips:
            break
    return out


def search_exec_node(state: ProjectState, connector: SearchConnector) -> ProjectState:
    plan = state.search_plan
    if plan is None:
        return state

    all_hits: dict[str, dict[str, Any]] = {}
    sources: dict[str, list[str]] = defaultdict(list)
    retrieval_scores: dict[str, float] = defaultdict(float)
    matched_snips: dict[str, list[str]] = defaultdict(list)

    run_log: list[RunLogItem] = []

    for item in plan.plan_items:
        if not item.enabled:
            continue
        res = connector.search(item.query_string, item.filters, limit=80, offset=0)
        run_log.append(RunLogItem(
            plan_item_id=item.id,
            query_string=item.query_string,
            filters=item.filters,
            hits=res.total,
            notes=f"Returned {len(res.hits)} hits (showing up to 80).",
        ))

        # Collect
        # Extract lightweight terms from query string
        terms = re.findall(r'"([^"]+)"', item.query_string) or re.findall(r"[a-zA-Z0-9\+→\-]+", item.query_string)
        terms = [t.strip() for t in terms if t.strip()][:12]

        for h in res.hits:
            cid = h.get("id")
            if not cid:
                continue
            all_hits[cid] = h
            sources[cid].append(item.id)
            score = float(h.get("_match_score", 0.0))
            retrieval_scores[cid] = max(retrieval_scores[cid], score)
            # snippets
            sn = _extract_snippets(h.get("resume_text",""), terms, max_snips=2)
            for s in sn:
                if s not in matched_snips[cid]:
                    matched_snips[cid].append(s)

    # Create CandidateSet of top ~30 by retrieval score (plus slight boost if meets must skills)
    # Must skills (if provided)
    must = [s.lower() for s in state.intake.constraints.must_have_skills]
    scored = []
    for cid, h in all_hits.items():
        skills = [s.lower() for s in h.get("skills", [])]
        must_hits = sum(1 for m in must if m in skills) if must else 0
        boost = 0.1 * must_hits
        scored.append((retrieval_scores[cid] + boost, cid))
    scored.sort(key=lambda x: x[0], reverse=True)
    top = [cid for _, cid in scored[:30]]

    candidates: list[CandidateHit] = []
    for cid in top:
        h = all_hits[cid]
        tags = []
        if must:
            skills = [s.lower() for s in h.get("skills", [])]
            missing = [m for m in must if m not in skills]
            if not missing:
                tags.append("✅ must-have skills")
            else:
                tags.append(f"⚠ missing: {', '.join(missing[:2])}")
        candidates.append(CandidateHit(
            candidate_id=cid,
            name=h.get("name",""),
            headline=h.get("headline",""),
            location=h.get("location",""),
            retrieval_score=retrieval_scores[cid],
            tags=tags,
            matched_snippets=matched_snips[cid][:3],
            source_plan_item_ids=sources[cid],
        ))

    state.run_log = run_log
    state.candidate_set = CandidateSet(candidates=candidates)
    state.last_step = "search"
    return state
