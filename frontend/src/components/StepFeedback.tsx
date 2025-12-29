import React, { useState } from 'react'
import { ProjectState, UserFeedback } from '../types'
import { submitFeedback } from '../api'
import ArtifactViewer from './ArtifactViewer'

export default function StepFeedback(props: {
  projectId: string
  state: ProjectState | null
  onState: (s: ProjectState) => void
}) {
  const { projectId, state, onState } = props
  const [fb, setFb] = useState<UserFeedback>(state?.user_feedback || {
    outcome_rating: 4,
    process_rating: 4,
    notes: '',
    candidate_feedback: {},
    rubric_overweight: []
  })
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)

  React.useEffect(() => {
    if (state?.user_feedback) setFb(state.user_feedback)
  }, [state?.user_feedback ? JSON.stringify(state.user_feedback) : ''])

  async function send() {
    setSaving(true); setError(null)
    try {
      const s = await submitFeedback(projectId, fb)
      onState(s)
    } catch (e: any) {
      setError(String(e.message || e))
    } finally {
      setSaving(false)
    }
  }

  const rubricNames = state?.rubric?.criteria?.map(c => c.name) || []

  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <div className="title">9) Feedback</div>
          <div className="muted">Give feedback on the outcome + process. The agent will propose improvements.</div>
        </div>
        <div className="right-actions">
          <button className="btn primary" onClick={send} disabled={saving}>{saving ? 'Submitting…' : 'Submit feedback'}</button>
        </div>
      </div>
      <div className="panel-body">
        {error ? <div style={{ color: '#b91c1c', marginBottom: 10 }}>{error}</div> : null}

        <div className="kv">
          <div>
            <label>Outcome rating (1-5)</label>
            <input className="input" type="number" min={1} max={5}
              value={fb.outcome_rating ?? 4}
              onChange={(e) => setFb({ ...fb, outcome_rating: Number(e.target.value) })}
            />
          </div>
          <div>
            <label>Process rating (1-5)</label>
            <input className="input" type="number" min={1} max={5}
              value={fb.process_rating ?? 4}
              onChange={(e) => setFb({ ...fb, process_rating: Number(e.target.value) })}
            />
          </div>
        </div>

        <div style={{ marginTop: 10 }}>
          <label>Notes</label>
          <textarea className="textarea" value={fb.notes} onChange={(e) => setFb({ ...fb, notes: e.target.value })} />
        </div>

        <div style={{ marginTop: 10 }}>
          <label>Over-weighted rubric criteria (comma separated)</label>
          <input
            className="input"
            value={(fb.rubric_overweight || []).join(', ')}
            onChange={(e) => setFb({ ...fb, rubric_overweight: e.target.value.split(',').map(s => s.trim()).filter(Boolean) })}
            placeholder={rubricNames.slice(0, 2).join(', ')}
          />
        </div>

        {state?.feedback_summary ? (
          <>
            <div className="hr" />
            <div style={{ fontWeight: 900 }}>Agent feedback summary</div>
            <div className="muted">{state.feedback_summary.summary}</div>

            {state.feedback_summary.rubric_suggestions?.length ? (
              <div style={{ marginTop: 8 }}>
                <div style={{ fontWeight: 800 }}>Rubric suggestions</div>
                {state.feedback_summary.rubric_suggestions.map((s, i) => (
                  <div key={i} className="muted">• {s}</div>
                ))}
              </div>
            ) : null}

            {state.feedback_summary.plan_suggestions?.length ? (
              <div style={{ marginTop: 8 }}>
                <div style={{ fontWeight: 800 }}>Plan suggestions</div>
                {state.feedback_summary.plan_suggestions.map((s, i) => (
                  <div key={i} className="muted">• {s}</div>
                ))}
              </div>
            ) : null}

            <ArtifactViewer title="FeedbackSummary JSON" data={state.feedback_summary} />
          </>
        ) : (
          <div className="muted" style={{ marginTop: 12 }}>Submit feedback to see suggestions.</div>
        )}
      </div>
    </div>
  )
}
