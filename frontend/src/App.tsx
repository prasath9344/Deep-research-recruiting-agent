import React, { useEffect, useState } from 'react'
import Timeline, { StepKey } from './components/Timeline'
import CandidateDrawer from './components/CandidateDrawer'
import StepIntake from './components/StepIntake'
import StepRubric from './components/StepRubric'
import StepSource from './components/StepSource'
import StepPlan from './components/StepPlan'
import StepRun from './components/StepRun'
import StepCandidates from './components/StepCandidates'
import StepEvaluate from './components/StepEvaluate'
import StepShortlist from './components/StepShortlist'
import StepFeedback from './components/StepFeedback'
import { ProjectState } from './types'
import { createProject, getProject } from './api'

export default function App() {
  const [projectId, setProjectId] = useState<string | null>(localStorage.getItem('dra_project_id'))
  const [state, setState] = useState<ProjectState | null>(null)
  const [active, setActive] = useState<StepKey>('intake')
  const [selectedCandidateId, setSelectedCandidateId] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function bootstrap() {
    setLoading(true); setError(null)
    try {
      let pid = projectId
      if (!pid) {
        const p = await createProject('Local Demo Project')
        pid = p.project_id
        localStorage.setItem('dra_project_id', pid)
        setProjectId(pid)
        setState(p)
      } else {
        const p = await getProject(pid)
        setState(p)
      }
    } catch (e: any) {
      setError(String(e.message || e))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { bootstrap() }, [])

  function reset() {
    localStorage.removeItem('dra_project_id')
    setProjectId(null)
    setState(null)
    setSelectedCandidateId(null)
    setActive('intake')
    bootstrap()
  }

  const center = (() => {
    if (!projectId) return <div className="panel"><div className="panel-body">Creating project…</div></div>
    switch (active) {
      case 'intake':
        return <StepIntake projectId={projectId} state={state} onState={setState} />
      case 'rubric':
        return <StepRubric projectId={projectId} state={state} onState={setState} />
      case 'source':
        return <StepSource projectId={projectId} state={state} onState={setState} />
      case 'plan':
        return <StepPlan projectId={projectId} state={state} onState={setState} />
      case 'run':
        return <StepRun projectId={projectId} state={state} onState={setState} />
      case 'candidates':
        return <StepCandidates state={state} selectedCandidateId={selectedCandidateId} />
      case 'evaluate':
        return <StepEvaluate projectId={projectId} state={state} onState={setState} selectedCandidateId={selectedCandidateId} />
      case 'shortlist':
        return <StepShortlist projectId={projectId} state={state} onState={setState} />
      case 'feedback':
        return <StepFeedback projectId={projectId} state={state} onState={setState} />
      default:
        return <div className="panel"><div className="panel-body">Unknown step.</div></div>
    }
  })()

  return (
    <div className="app-shell">
      <Timeline active={active} onSelect={setActive} lastStep={state?.last_step} />

      <div className="panel">
        <div className="panel-header">
          <div>
            <div className="title">Deep Research Recruiting Agent</div>
            <div className="muted">
              Project: <span style={{ fontFamily: 'ui-monospace, SFMono-Regular, Menlo, monospace' }}>{projectId || '—'}</span>
              {state?.meta?.rubric_drift ? <span style={{ marginLeft: 10, color: '#b45309' }}>⚠ rubric drift (intake changed after rubric was locked)</span> : null}
            </div>
          </div>
          <div className="right-actions">
            <button className="btn" onClick={bootstrap} disabled={loading}>{loading ? 'Refreshing…' : 'Refresh'}</button>
            <button className="btn" onClick={reset}>Reset demo</button>
          </div>
        </div>
        <div className="panel-body" style={{ padding: 0 }}>
          {error ? (
            <div style={{ padding: 12, color: '#b91c1c' }}>{error}</div>
          ) : (
            <div style={{ padding: 12 }}>{center}</div>
          )}
        </div>
      </div>

      <CandidateDrawer
        state={state}
        selectedCandidateId={selectedCandidateId}
        onSelectCandidate={(id) => { setSelectedCandidateId(id); if (active === 'intake') setActive('candidates') }}
      />
    </div>
  )
}
