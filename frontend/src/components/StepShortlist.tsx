import React, { useState } from 'react'
import { ProjectState } from '../types'
import { runToStep } from '../api'
import ArtifactViewer from './ArtifactViewer'

export default function StepShortlist(props: {
  projectId: string
  state: ProjectState | null
  onState: (s: ProjectState) => void
}) {
  const { projectId, state, onState } = props
  const [running, setRunning] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function generate() {
    setRunning(true); setError(null)
    try {
      const s = await runToStep(projectId, 'shortlist')
      onState(s)
    } catch (e: any) {
      setError(String(e.message || e))
    } finally {
      setRunning(false)
    }
  }

  const shortlist = state?.shortlist

  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <div className="title">8) Final Shortlist</div>
          <div className="muted">Top 3–4 candidates with evidence-based reasons + interview focus.</div>
        </div>
        <div className="right-actions">
          <button className="btn primary" onClick={generate} disabled={running}>
            {running ? 'Running…' : 'Generate shortlist'}
          </button>
        </div>
      </div>
      <div className="panel-body">
        {error ? <div style={{ color: '#b91c1c', marginBottom: 10 }}>{error}</div> : null}
        {!shortlist ? (
          <div className="muted">No shortlist yet. Click “Generate shortlist”.</div>
        ) : (
          <>
            <div style={{ fontWeight: 900 }}>Finalists</div>
            <div className="muted">{shortlist.process_summary}</div>

            <div style={{ marginTop: 10 }}>
              {shortlist.finalists.map((f, i) => (
                <div key={f.candidate_id} style={{ border: '1px solid #e2e8f0', borderRadius: 12, padding: 12, marginBottom: 10 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                    <div style={{ fontWeight: 900 }}>{i + 1}. {f.name}</div>
                    <div className="muted">{f.total_weighted_score.toFixed(1)}</div>
                  </div>
                  <div className="muted">{f.headline} • {f.location}</div>

                  <div style={{ marginTop: 8 }}>
                    <div style={{ fontWeight: 800 }}>Why match</div>
                    {f.why_match.map((w, idx) => (
                      <div key={idx} className="muted">• {w}</div>
                    ))}
                  </div>

                  {f.risks?.length ? (
                    <div style={{ marginTop: 8 }}>
                      <div style={{ fontWeight: 800 }}>Risks / unknowns</div>
                      {f.risks.map((r, idx) => (
                        <div key={idx} className="muted">⚠ {r}</div>
                      ))}
                    </div>
                  ) : null}

                  {f.interview_questions?.length ? (
                    <div style={{ marginTop: 8 }}>
                      <div style={{ fontWeight: 800 }}>Interview focus</div>
                      {f.interview_questions.map((q, idx) => (
                        <div key={idx} className="muted">Q: {q}</div>
                      ))}
                    </div>
                  ) : null}
                </div>
              ))}
            </div>

            {shortlist.alternates?.length ? (
              <>
                <div className="hr" />
                <div style={{ fontWeight: 900 }}>Alternates</div>
                {shortlist.alternates.map((f) => (
                  <div key={f.candidate_id} style={{ border: '1px solid #e2e8f0', borderRadius: 12, padding: 10, marginBottom: 8 }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <div style={{ fontWeight: 800 }}>{f.name}</div>
                      <div className="muted">{f.total_weighted_score.toFixed(1)}</div>
                    </div>
                    <div className="muted">{f.headline}</div>
                  </div>
                ))}
              </>
            ) : null}

            <ArtifactViewer title="Shortlist JSON" data={shortlist} />
          </>
        )}
      </div>
    </div>
  )
}
