import React, { useState } from 'react'
import { ProjectState } from '../types'
import { runToStep } from '../api'
import ArtifactViewer from './ArtifactViewer'

export default function StepRun(props: {
  projectId: string
  state: ProjectState | null
  onState: (s: ProjectState) => void
}) {
  const { projectId, state, onState } = props
  const [running, setRunning] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function buildDossiers() {
    setRunning(true); setError(null)
    try {
      const s = await runToStep(projectId, 'dossier')
      onState(s)
    } catch (e: any) {
      setError(String(e.message || e))
    } finally {
      setRunning(false)
    }
  }

  const log = state?.run_log || []
  const candidates = state?.candidate_set?.candidates || []

  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <div className="title">5) Search Runs</div>
          <div className="muted">Executed plan items and consolidated hits into a top ~30 list.</div>
        </div>
        <div className="right-actions">
          <button className="btn primary" onClick={buildDossiers} disabled={running || candidates.length === 0}>
            {running ? 'Running…' : 'Build dossiers'}
          </button>
        </div>
      </div>
      <div className="panel-body">
        {error ? <div style={{ color: '#b91c1c', marginBottom: 10 }}>{error}</div> : null}
        {log.length === 0 ? (
          <div className="muted">No run log yet. Run the Search Plan.</div>
        ) : (
          <>
            <div style={{ fontWeight: 800, marginBottom: 8 }}>Run log</div>
            {log.map((l: any, i: number) => (
              <div key={i} style={{ border: '1px solid #e2e8f0', borderRadius: 12, padding: 10, marginBottom: 10 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <div style={{ fontWeight: 800 }}>{l.plan_item_id}</div>
                  <div className="muted">{l.hits} hits</div>
                </div>
                <div className="muted" style={{ marginTop: 4 }}>{l.query_string}</div>
                <div className="muted" style={{ marginTop: 6 }}>Filters: {JSON.stringify(l.filters)}</div>
                <div className="muted" style={{ marginTop: 6 }}>{l.notes}</div>
              </div>
            ))}

            <div className="hr" />
            <div style={{ fontWeight: 800 }}>Candidate set</div>
            <div className="muted">{candidates.length} candidates in top set.</div>

            <ArtifactViewer title="CandidateSet JSON (preview)" data={{ candidates: candidates.slice(0, 5) }} />
          </>
        )}
      </div>
    </div>
  )
}
