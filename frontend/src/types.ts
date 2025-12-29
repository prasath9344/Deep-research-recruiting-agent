export type ConstraintSpec = {
  location?: string | null
  remote_ok?: boolean | null
  years_min?: number | null
  years_max?: number | null
  industries: string[]
  must_have_skills: string[]
  exclude_keywords: string[]
}

export type SourceConfig = {
  type: 'mock' | 'custom'
  base_url?: string | null
  api_key?: string | null
  index_name?: string | null
}

export type Intake = {
  job_description: string
  hiring_manager_notes: string
  constraints: ConstraintSpec
  source: SourceConfig
}

export type RoleBrief = {
  role_summary: string
  non_negotiables: string[]
  strong_signals: string[]
  culture_signals: string[]
  deprioritized: string[]
  red_flags: string[]
  conflicts: string[]
}

export type RubricCriterion = {
  id: string
  name: string
  weight: number
  required: boolean
  scoring_guide: string
  keywords: string[]
}

export type Rubric = {
  criteria: RubricCriterion[]
  disqualifiers: string[]
  notes_priority: string
}

export type PlanItem = {
  id: string
  strategy_bucket: 'precision' | 'balanced' | 'explore' | 'counterbias'
  enabled: boolean
  query_string: string
  filters: Record<string, any>
  negative_filters: Record<string, any>
  rationale: string
  expected_yield?: number | null
}

export type SearchPlan = { plan_items: PlanItem[] }

export type CandidateHit = {
  candidate_id: string
  name: string
  headline: string
  location: string
  retrieval_score: number
  tags: string[]
  matched_snippets: string[]
  source_plan_item_ids: string[]
}

export type CandidateSet = { candidates: CandidateHit[] }

export type EvidenceSnippet = { snippet_id: string; text: string; line_number: number }

export type CandidateDossier = {
  candidate_id: string
  name: string
  headline: string
  location: string
  years_experience: number
  industries: string[]
  companies: string[]
  skills: string[]
  summary: string
  evidence_snippets: EvidenceSnippet[]
  resume_text: string
}

export type CriterionScore = {
  criterion_id: string
  score: number
  evidence_snippet_ids: string[]
  confidence: 'high' | 'medium' | 'low'
  needs_validation: boolean
  rationale: string
}

export type CandidateScore = {
  candidate_id: string
  gate_pass: boolean
  total_weighted_score: number
  criterion_scores: CriterionScore[]
}

export type EvaluationMatrix = { candidate_scores: CandidateScore[] }

export type QualityIssue = {
  severity: 'blocker' | 'warning' | 'info'
  candidate_id?: string | null
  message: string
}

export type QualityReport = { issues: QualityIssue[] }

export type Finalist = {
  candidate_id: string
  name: string
  headline: string
  location: string
  why_match: string[]
  evidence_refs: string[]
  risks: string[]
  interview_questions: string[]
  total_weighted_score: number
}

export type FinalShortlistReport = {
  finalists: Finalist[]
  alternates: Finalist[]
  process_summary: string
}

export type UserFeedback = {
  outcome_rating?: number | null
  process_rating?: number | null
  notes: string
  candidate_feedback: Record<string, string>
  rubric_overweight: string[]
}

export type FeedbackSummary = {
  summary: string
  rubric_suggestions: string[]
  plan_suggestions: string[]
}

export type ProjectState = {
  project_id: string
  name: string
  created_at: string
  updated_at: string
  intake: Intake

  role_brief?: RoleBrief | null
  rubric?: Rubric | null
  search_plan?: SearchPlan | null
  run_log: any[]

  candidate_set?: CandidateSet | null
  dossiers: Record<string, CandidateDossier>
  evaluation?: EvaluationMatrix | null
  quality_report?: QualityReport | null
  shortlist?: FinalShortlistReport | null

  user_feedback?: UserFeedback | null
  feedback_summary?: FeedbackSummary | null

  last_step: string
  target_step: string
  meta?: Record<string, any>
}
