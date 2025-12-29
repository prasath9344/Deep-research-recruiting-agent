from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass
class SourceCapabilities:
    supports_count: bool = True
    supported_filters: list[str] = None

    def __post_init__(self):
        if self.supported_filters is None:
            self.supported_filters = [
                "location",
                "remote_ok",
                "years_min",
                "years_max",
                "skills_any",
                "skills_all",
                "title_any",
                "industries_any",
                "companies_any",
                "exclude_keywords",
            ]


@dataclass
class SearchResult:
    hits: list[dict[str, Any]]
    total: int


class SearchConnector(Protocol):
    def capabilities(self) -> SourceCapabilities:
        ...

    def count(self, query: str, filters: dict[str, Any]) -> int:
        ...

    def search(self, query: str, filters: dict[str, Any], limit: int = 50, offset: int = 0) -> SearchResult:
        ...

    def fetch_candidate(self, candidate_id: str) -> dict[str, Any]:
        ...
