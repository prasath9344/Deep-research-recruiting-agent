import React, { useMemo, useState } from 'react'
import { ProjectState, Rubric } from '../types'
import { runToStep, updateRubric } from '../api'
import ArtifactViewer from './ArtifactViewer'

export default function StepRubric(props: {
  projectId: string
  state: ProjectState | null
  onState: (s: ProjectState) => void
}) {
  const { projectId, state, onState } = props
  const rubric = state?.rubric || null
  const roleBrief = state?.role_brief || null
  const [localRubric, setLocalRubric] = useState<Rubric | null>(rubric)
  const [saving, setSaving] = useState(false)
  const [running, setRunning] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  React.useEffect(() => {
    setLocalRubric(rubric)
  }, [rubric ? JSON.stringify(rubric) : ''])

  const canEdit = !!localRubric

  async function saveRubric() {
    if (!localRubric) return
    setSaving(true); setError(null)
    try {
      const s = await updateRubric(projectId, localRubric)
      onState(s)
    } catch (e: any) {
      setError(String(e.message || e))
    } finally {
      setSaving(false)
    }
  }

  async function generatePlan() {
    setRunning('plan'); setError(null)
    try {
      // ensure rubric saved (optional)
      if (localRubric) await updateRubric(projectId, localRubric)
      const s = await runToStep(projectId, 'plan')
      onState(s)
    } catch (e: any) {
      setError(String(e.message || e))
    } finally {
      setRunning(null)
    }
  }

  const totalWeight = useMemo(() => {
    if (!localRubric) return 0
    return localRubric.criteria.reduce((acc, c) => acc + (Number(c.weight) || 0), 0)
  }, [localRubric])

  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <div className="title">2) Rubric</div>
          <div className="muted">Weighted criteria derived from JD + HM notes. Edit weights before planning.</div>
        </div>
        <div className="right-actions">
          <button className="btn" onClick={saveRubric} disabled={!canEdit || saving}>
            {saving ? 'Saving…' : 'Save rubric'}
          </button>
          <button className="btn primary" onClick={generatePlan} disabled={!!running}>
            {running ? 'Running…' : 'Generate Search Plan'}
          </button>
        </div>
      </div>
      <div className="panel-body">
        {error ? <div style={{ color: '#b91c1c', marginBottom: 10 }}>{error}</div> : null}

        {!roleBrief ? (
          <div className="muted">No role brief yet. Go to Intake and click “Generate Rubric”.</div>
        ) : (
          <>
            <div style={{ fontWeight: 800, marginBottom: 6 }}>Role brief</div>
            <div className="muted" style={{ marginBottom: 10 }}>{roleBrief.role_summary}</div>

            {roleBrief.conflicts?.length ? (
              <div style={{ marginBottom: 12 }}>
                <div style={{ fontWeight: 800 }}>Conflicts detected</div>
                {roleBrief.conflicts.map((c, i) => (
                  <div key={i} className="muted">⚠ {c}</div>
                ))}
              </div>
            ) : null}

            <div className="hr" />

            {!localRubric ? (
              <div className="muted">Rubric not generated yet.</div>
            ) : (
              <>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
                  <div style={{ fontWeight: 800 }}>Criteria</div>
                  <div className="muted">Total weight: {totalWeight.toFixed(1)}</div>
                </div>

                <div style={{ marginTop: 10 }}>
                  {localRubric.criteria.map((c, idx) => (
                    <div key={c.id} style={{ border: '1px solid #e2e8f0', borderRadius: 12, padding: 10, marginBottom: 10 }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', gap: 10 }}>
                        <div style={{ fontWeight: 800, fontSize: 13, flex: 1 }}>{c.name}</div>
                        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                          <label className="muted" style={{ margin: 0 }}>Weight</label>
                          <input
                            className="input"
                            style={{ width: 86 }}
                            type="number"
                            value={c.weight}
                            onChange={(e) => {
                              const next = { ...localRubric }
                              next.criteria = next.criteria.slice()
                              next.criteria[idx] = { ...next.criteria[idx], weight: Number(e.target.value) }
                              setLocalRubric(next)
                            }}
                          />
                          <label className="muted" style={{ margin: 0 }}>Required</label>
                          <input
                            type="checkbox"
                            checked={c.required}
                            onChange={(e) => {
                              const next = { ...localRubric }
                              next.criteria = next.criteria.slice()
                              next.criteria[idx] = { ...next.criteria[idx], required: e.target.checked }
                              setLocalRubric(next)
                            }}
                          />
                        </div>
                      </div>
                      <div className="muted" style={{ marginTop: 6 }}>{c.scoring_guide}</div>
                      <div style={{ marginTop: 6 }}>
                        {c.keywords.map((k, i) => (
                          <span key={i} className="chip">{k}</span>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>

                <ArtifactViewer title="Rubric JSON" data={localRubric} />
              </>
            )}
          </>
        )}
      </div>
    </div>
  )
}
