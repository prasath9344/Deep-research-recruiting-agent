import { Intake, ProjectState, SourceConfig, UserFeedback, Rubric, SearchPlan } from './types'

const API_BASE = (import.meta as any).env?.VITE_API_BASE || 'http://localhost:8000'

async function req<T>(path: string, opts: RequestInit = {}): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(opts.headers || {}) },
    ...opts
  })
  if (!res.ok) {
    const text = await res.text()
    throw new Error(text || `HTTP ${res.status}`)
  }
  return res.json()
}

export function createProject(name: string): Promise<ProjectState> {
  return req<ProjectState>('/api/projects', { method: 'POST', body: JSON.stringify({ name }) })
}

export function getProject(projectId: string): Promise<ProjectState> {
  return req<ProjectState>(`/api/projects/${projectId}`)
}

export function updateIntake(projectId: string, intake: Intake): Promise<ProjectState> {
  return req<ProjectState>(`/api/projects/${projectId}/intake`, { method: 'PUT', body: JSON.stringify(intake) })
}

export function updateSource(projectId: string, source: SourceConfig): Promise<ProjectState> {
  return req<ProjectState>(`/api/projects/${projectId}/source`, { method: 'PUT', body: JSON.stringify(source) })
}

export function updateRubric(projectId: string, rubric: Rubric): Promise<ProjectState> {
  return req<ProjectState>(`/api/projects/${projectId}/rubric`, { method: 'PUT', body: JSON.stringify(rubric) })
}

export function updatePlan(projectId: string, plan: SearchPlan): Promise<ProjectState> {
  return req<ProjectState>(`/api/projects/${projectId}/plan`, { method: 'PUT', body: JSON.stringify(plan) })
}

export function runToStep(projectId: string, to_step: string): Promise<ProjectState> {
  return req<ProjectState>(`/api/projects/${projectId}/run`, { method: 'POST', body: JSON.stringify({ to_step }) })
}

export function submitFeedback(projectId: string, feedback: UserFeedback): Promise<ProjectState> {
  return req<ProjectState>(`/api/projects/${projectId}/feedback`, { method: 'POST', body: JSON.stringify(feedback) })
}

export function getCandidateResume(projectId: string, candidateId: string): Promise<{candidate_id: string, resume_text: string}> {
  return req(`/api/projects/${projectId}/candidates/${candidateId}/resume`)
}
