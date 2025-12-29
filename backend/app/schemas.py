from __future__ import annotations

from typing import Any, Literal, Optional
from pydantic import BaseModel, Field


class ConstraintSpec(BaseModel):
    location: Optional[str] = None
    remote_ok: Optional[bool] = True
    years_min: Optional[int] = None
    years_max: Optional[int] = None
    industries: list[str] = Field(default_factory=list)
    must_have_skills: list[str] = Field(default_factory=list)
    exclude_keywords: list[str] = Field(default_factory=list)


class SourceConfig(BaseModel):
    type: Literal["mock", "custom"] = "mock"
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    index_name: Optional[str] = None


class Intake(BaseModel):
    job_description: str = ""
    hiring_manager_notes: str = ""
    constraints: ConstraintSpec = Field(default_factory=ConstraintSpec)
    source: SourceConfig = Field(default_factory=SourceConfig)


class RoleBrief(BaseModel):
    role_summary: str
    non_negotiables: list[str] = Field(default_factory=list)
    strong_signals: list[str] = Field(default_factory=list)
    culture_signals: list[str] = Field(default_factory=list)
    deprioritized: list[str] = Field(default_factory=list)
    red_flags: list[str] = Field(default_factory=list)
    conflicts: list[str] = Field(default_factory=list)


class RubricCriterion(BaseModel):
    id: str
    name: str
    weight: float = 1.0
    required: bool = False
    scoring_guide: str = ""
    keywords: list[str] = Field(default_factory=list)


class Rubric(BaseModel):
    criteria: list[RubricCriterion] = Field(default_factory=list)
    disqualifiers: list[str] = Field(default_factory=list)
    notes_priority: str = "Hiring manager notes override JD when conflicts exist."


class PlanItem(BaseModel):
    id: str
    strategy_bucket: Literal["precision", "balanced", "explore", "counterbias"]
    enabled: bool = True
    query_string: str
    filters: dict[str, Any] = Field(default_factory=dict)
    negative_filters: dict[str, Any] = Field(default_factory=dict)
    rationale: str = ""
    expected_yield: Optional[int] = None


class SearchPlan(BaseModel):
    plan_items: list[PlanItem] = Field(default_factory=list)


class RunLogItem(BaseModel):
    plan_item_id: str
    query_string: str
    filters: dict[str, Any] = Field(default_factory=dict)
    hits: int = 0
    notes: str = ""


class CandidateHit(BaseModel):
    candidate_id: str
    name: str
    headline: str
    location: str
    retrieval_score: float = 0.0
    tags: list[str] = Field(default_factory=list)
    matched_snippets: list[str] = Field(default_factory=list)
    source_plan_item_ids: list[str] = Field(default_factory=list)


class CandidateSet(BaseModel):
    candidates: list[CandidateHit] = Field(default_factory=list)


class EvidenceSnippet(BaseModel):
    snippet_id: str
    text: str
    line_number: int


class CandidateDossier(BaseModel):
    candidate_id: str
    name: str
    headline: str
    location: str
    years_experience: int
    industries: list[str] = Field(default_factory=list)
    companies: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    summary: str = ""
    evidence_snippets: list[EvidenceSnippet] = Field(default_factory=list)
    resume_text: str = ""


class CriterionScore(BaseModel):
    criterion_id: str
    score: float
    evidence_snippet_ids: list[str] = Field(default_factory=list)
    confidence: Literal["high", "medium", "low"] = "low"
    needs_validation: bool = False
    rationale: str = ""


class CandidateScore(BaseModel):
    candidate_id: str
    gate_pass: bool = True
    total_weighted_score: float = 0.0
    criterion_scores: list[CriterionScore] = Field(default_factory=list)


class EvaluationMatrix(BaseModel):
    candidate_scores: list[CandidateScore] = Field(default_factory=list)


class QualityIssue(BaseModel):
    severity: Literal["blocker", "warning", "info"] = "warning"
    candidate_id: Optional[str] = None
    message: str


class QualityReport(BaseModel):
    issues: list[QualityIssue] = Field(default_factory=list)


class Finalist(BaseModel):
    candidate_id: str
    name: str
    headline: str
    location: str
    why_match: list[str] = Field(default_factory=list)
    evidence_refs: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    interview_questions: list[str] = Field(default_factory=list)
    total_weighted_score: float = 0.0


class FinalShortlistReport(BaseModel):
    finalists: list[Finalist] = Field(default_factory=list)
    alternates: list[Finalist] = Field(default_factory=list)
    process_summary: str = ""


class UserFeedback(BaseModel):
    outcome_rating: Optional[int] = Field(default=None, ge=1, le=5)
    process_rating: Optional[int] = Field(default=None, ge=1, le=5)
    notes: str = ""
    candidate_feedback: dict[str, str] = Field(default_factory=dict)  # candidate_id -> notes
    rubric_overweight: list[str] = Field(default_factory=list)


class FeedbackSummary(BaseModel):
    summary: str = ""
    rubric_suggestions: list[str] = Field(default_factory=list)
    plan_suggestions: list[str] = Field(default_factory=list)


class ProjectState(BaseModel):
    project_id: str
    name: str
    created_at: str
    updated_at: str

    intake: Intake = Field(default_factory=Intake)

    role_brief: Optional[RoleBrief] = None
    rubric: Optional[Rubric] = None
    search_plan: Optional[SearchPlan] = None
    run_log: list[RunLogItem] = Field(default_factory=list)

    candidate_set: Optional[CandidateSet] = None
    dossiers: dict[str, CandidateDossier] = Field(default_factory=dict)
    evaluation: Optional[EvaluationMatrix] = None
    quality_report: Optional[QualityReport] = None
    shortlist: Optional[FinalShortlistReport] = None

    user_feedback: Optional[UserFeedback] = None
    feedback_summary: Optional[FeedbackSummary] = None

    # control
    last_step: str = "intake"
    target_step: str = "intake"

    # internal metadata for caching/locking artifacts
    meta: dict[str, Any] = Field(default_factory=dict)
