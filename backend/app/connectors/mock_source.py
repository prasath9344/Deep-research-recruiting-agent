from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .base import SearchConnector, SearchResult, SourceCapabilities


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def _tokenize_query(query: str) -> list[str]:
    # Very lightweight query parsing:
    # - Extract quoted phrases as tokens
    # - Extract remaining alphanumeric tokens
    q = query or ""
    phrases = re.findall(r'"([^"]+)"', q)
    q_wo_quotes = re.sub(r'"[^"]+"', " ", q)
    words = re.findall(r"[a-zA-Z0-9\+→\-]+", q_wo_quotes)
    tokens = [p.strip().lower() for p in phrases if p.strip()]
    tokens += [w.strip().lower() for w in words if w.strip() and w.lower() not in {"and","or","not"}]
    # Deduplicate while preserving order
    seen = set()
    out = []
    for t in tokens:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def _match_score(candidate: dict[str, Any], tokens: list[str]) -> float:
    hay = _norm(candidate.get("resume_text", "") + " " + candidate.get("headline", "") + " " + " ".join(candidate.get("skills", [])))
    if not tokens:
        return 0.0
    hits = 0
    for t in tokens:
        if t in hay:
            hits += 1
    # add mild boost for exact title match
    title = _norm(candidate.get("headline",""))
    for t in tokens:
        if t in title:
            hits += 0.5
    return float(hits) / float(len(tokens))


def _passes_filters(candidate: dict[str, Any], filters: dict[str, Any]) -> bool:
    if not filters:
        return True

    loc = candidate.get("location", "")
    years = int(candidate.get("years_experience", 0))
    skills = set([s.lower() for s in candidate.get("skills", [])])
    title = candidate.get("headline", "").lower()
    industries = set([i.lower() for i in candidate.get("industries", [])])
    companies = set([c.lower() for c in candidate.get("companies", [])])
    resume_text = candidate.get("resume_text", "").lower()

    # location (substring match)
    if (v := filters.get("location")):
        if isinstance(v, list):
            if not any(str(x).lower() in loc.lower() for x in v):
                return False
        else:
            if str(v).lower() not in loc.lower():
                return False

    # remote_ok
    if (ro := filters.get("remote_ok")) is not None:
        if bool(ro) is False:
            if "remote" in loc.lower():
                return False

    # years
    if (ymin := filters.get("years_min")) is not None:
        if years < int(ymin):
            return False
    if (ymax := filters.get("years_max")) is not None:
        if years > int(ymax):
            return False

    # skills_any / skills_all
    if (sa := filters.get("skills_any")):
        wanted = set([s.lower() for s in sa])
        if skills.isdisjoint(wanted):
            return False
    if (sa := filters.get("skills_all")):
        wanted = set([s.lower() for s in sa])
        if not wanted.issubset(skills):
            return False

    # title_any
    if (ta := filters.get("title_any")):
        wanted = [t.lower() for t in ta]
        if not any(w in title for w in wanted):
            return False

    # industries_any
    if (ia := filters.get("industries_any")):
        wanted = set([i.lower() for i in ia])
        if industries.isdisjoint(wanted):
            return False

    # companies_any
    if (ca := filters.get("companies_any")):
        wanted = set([c.lower() for c in ca])
        if companies.isdisjoint(wanted):
            return False

    # exclude_keywords
    if (ex := filters.get("exclude_keywords")):
        for kw in ex:
            if str(kw).lower() in resume_text:
                return False

    return True


class MockResumeSource(SearchConnector):
    def __init__(self, data_path: str):
        self.data_path = Path(data_path)
        self._candidates = json.loads(self.data_path.read_text())

    def capabilities(self) -> SourceCapabilities:
        return SourceCapabilities(supports_count=True)

    def count(self, query: str, filters: dict[str, Any]) -> int:
        tokens = _tokenize_query(query)
        n = 0
        for c in self._candidates:
            if _passes_filters(c, filters) and _match_score(c, tokens) > 0:
                n += 1
        return n

    def search(self, query: str, filters: dict[str, Any], limit: int = 50, offset: int = 0) -> SearchResult:
        tokens = _tokenize_query(query)
        scored = []
        for c in self._candidates:
            if not _passes_filters(c, filters):
                continue
            score = _match_score(c, tokens)
            if score <= 0:
                continue
            scored.append((score, c))
        scored.sort(key=lambda x: x[0], reverse=True)
        total = len(scored)
        hits = []
        for score, c in scored[offset: offset + limit]:
            item = dict(c)
            item["_match_score"] = score
            hits.append(item)
        return SearchResult(hits=hits, total=total)

    def fetch_candidate(self, candidate_id: str) -> dict[str, Any]:
        for c in self._candidates:
            if c.get("id") == candidate_id:
                return c
        raise KeyError(f"Candidate not found: {candidate_id}")
