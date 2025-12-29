import React, { useMemo, useState } from 'react'
import { ProjectState } from '../types'
import { runToStep } from '../api'
import ArtifactViewer from './ArtifactViewer'

export default function StepEvaluate(props: {
  projectId: string
  state: ProjectState | null
  onState: (s: ProjectState) => void
  selectedCandidateId: string | null
}) {
  const { projectId, state, onState, selectedCandidateId } = props
  const [running, setRunning] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function runEval() {
    setRunning(true); setError(null)
    try {
      const s = await runToStep(projectId, 'critic')
      onState(s)
    } catch (e: any) {
      setError(String(e.message || e))
    } finally {
      setRunning(false)
    }
  }

  const evaluation = state?.evaluation
  const rubric = state?.rubric
  const quality = state?.quality_report

  const selectedScore = useMemo(() => {
    if (!evaluation || !selectedCandidateId) return null
    return evaluation.candidate_scores.find(c => c.candidate_id === selectedCandidateId) || null
  }, [evaluation, selectedCandidateId])

  const critName = useMemo(() => {
    const map: Record<string, string> = {}
    rubric?.criteria?.forEach(c => { map[c.id] = c.name })
    return map
  }, [rubric])

  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <div className="title">7) Deep Evaluation</div>
          <div className="muted">Rubric scoring with evidence. Runs Evaluator + Critic.</div>
        </div>
        <div className="right-actions">
          <button className="btn primary" onClick={runEval} disabled={running}>
            {running ? 'Running…' : 'Run evaluation'}
          </button>
        </div>
      </div>
      <div className="panel-body">
        {error ? <div style={{ color: '#b91c1c', marginBottom: 10 }}>{error}</div> : null}

        {!evaluation ? (
          <div className="muted">No evaluation yet. Click “Run evaluation”.</div>
        ) : (
          <>
            <div style={{ fontWeight: 900 }}>Top ranked (preview)</div>
            <div className="muted">Gate-pass candidates are strongest. Select a candidate on the right to inspect criterion-level scores.</div>

            <div style={{ marginTop: 10 }}>
              {evaluation.candidate_scores.slice(0, 10).map((c) => (
                <div key={c.candidate_id} style={{ border: '1px solid #e2e8f0', borderRadius: 12, padding: 10, marginBottom: 8 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <div style={{ fontWeight: 800 }}>{c.candidate_id}</div>
                    <div className="muted">{c.total_weighted_score.toFixed(1)} {c.gate_pass ? '✅' : '⛔'}</div>
                  </div>
                  <div className="muted">Scored criteria: {c.criterion_scores.length}</div>
                </div>
              ))}
            </div>

            {quality?.issues?.length ? (
              <>
                <div className="hr" />
                <div style={{ fontWeight: 900 }}>Quality report</div>
                {quality.issues.slice(0, 10).map((q, i) => (
                  <div key={i} className="muted">
                    {q.severity === 'blocker' ? '⛔' : q.severity === 'warning' ? '⚠' : 'ℹ'} [{q.candidate_id || '—'}] {q.message}
                  </div>
                ))}
              </>
            ) : null}

            {selectedScore ? (
              <>
                <div className="hr" />
                <div style={{ fontWeight: 900 }}>Selected candidate scoring: {selectedScore.candidate_id}</div>
                <div className="muted">Total: {selectedScore.total_weighted_score.toFixed(1)} {selectedScore.gate_pass ? '✅' : '⛔'}</div>

                <div style={{ marginTop: 10 }}>
                  {selectedScore.criterion_scores.map((sc) => (
                    <div key={sc.criterion_id} style={{ border: '1px solid #e2e8f0', borderRadius: 12, padding: 10, marginBottom: 8 }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <div style={{ fontWeight: 800 }}>{critName[sc.criterion_id] || sc.criterion_id}</div>
                        <div className="muted">score {sc.score} • {sc.confidence}</div>
                      </div>
                      <div className="muted" style={{ marginTop: 4 }}>{sc.rationale || ''}</div>
                      {sc.evidence_snippet_ids?.length ? (
                        <div className="muted" style={{ marginTop: 6 }}>Evidence: {sc.evidence_snippet_ids.join(', ')}</div>
                      ) : (
                        <div className="muted" style={{ marginTop: 6 }}>Evidence: (none attached)</div>
                      )}
                    </div>
                  ))}
                </div>
              </>
            ) : null}

            <ArtifactViewer title="Evaluation JSON (preview)" data={{ candidate_scores: evaluation.candidate_scores.slice(0, 3) }} />
          </>
        )}
      </div>
    </div>
  )
}
