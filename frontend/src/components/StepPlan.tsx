import React, { useMemo, useState } from 'react'
import { ProjectState, SearchPlan, PlanItem } from '../types'
import { updatePlan, runToStep } from '../api'
import ArtifactViewer from './ArtifactViewer'

function pretty(obj: any) {
  return JSON.stringify(obj, null, 2)
}

export default function StepPlan(props: {
  projectId: string
  state: ProjectState | null
  onState: (s: ProjectState) => void
}) {
  const { projectId, state, onState } = props
  const plan = state?.search_plan || null
  const [localPlan, setLocalPlan] = useState<SearchPlan | null>(plan)
  const [saving, setSaving] = useState(false)
  const [running, setRunning] = useState(false)
  const [error, setError] = useState<string | null>(null)

  React.useEffect(() => {
    setLocalPlan(plan)
  }, [plan ? JSON.stringify(plan) : ''])

  const groups = useMemo(() => {
    const items = localPlan?.plan_items || []
    const g: Record<string, PlanItem[]> = { precision: [], balanced: [], explore: [], counterbias: [] }
    items.forEach((it) => g[it.strategy_bucket].push(it))
    return g
  }, [localPlan])

  async function save() {
    if (!localPlan) return
    setSaving(true); setError(null)
    try {
      const s = await updatePlan(projectId, localPlan)
      onState(s)
    } catch (e: any) {
      setError(String(e.message || e))
    } finally {
      setSaving(false)
    }
  }

  async function runSearch() {
    setRunning(true); setError(null)
    try {
      if (localPlan) await updatePlan(projectId, localPlan)
      const s = await runToStep(projectId, 'search')
      onState(s)
    } catch (e: any) {
      setError(String(e.message || e))
    } finally {
      setRunning(false)
    }
  }

  function updateItem(idx: number, patch: Partial<PlanItem>) {
    if (!localPlan) return
    const next = { ...localPlan, plan_items: localPlan.plan_items.slice() }
    next.plan_items[idx] = { ...next.plan_items[idx], ...patch }
    setLocalPlan(next)
  }

  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <div className="title">4) Search Plan</div>
          <div className="muted">Planner agent proposes query + filter combos. Edit and run.</div>
        </div>
        <div className="right-actions">
          <button className="btn" onClick={save} disabled={saving || !localPlan}>{saving ? 'Saving…' : 'Save plan'}</button>
          <button className="btn primary" onClick={runSearch} disabled={running || !localPlan}>{running ? 'Running…' : 'Run search'}</button>
        </div>
      </div>
      <div className="panel-body">
        {error ? <div style={{ color: '#b91c1c', marginBottom: 10 }}>{error}</div> : null}
        {!localPlan ? (
          <div className="muted">No plan yet. Generate it from Rubric or Source step.</div>
        ) : (
          <>
            {localPlan.plan_items.map((it, idx) => (
              <div key={it.id} style={{ border: '1px solid #e2e8f0', borderRadius: 12, padding: 10, marginBottom: 10 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', gap: 10, alignItems: 'center' }}>
                  <div style={{ fontWeight: 800 }}>{it.strategy_bucket.toUpperCase()}</div>
                  <label className="muted" style={{ margin: 0, display: 'flex', gap: 8, alignItems: 'center' }}>
                    enabled <input type="checkbox" checked={it.enabled} onChange={(e) => updateItem(idx, { enabled: e.target.checked })} />
                  </label>
                </div>

                <div style={{ marginTop: 8 }}>
                  <label>Query</label>
                  <input
                    className="input"
                    value={it.query_string}
                    onChange={(e) => updateItem(idx, { query_string: e.target.value })}
                  />
                  <div className="muted" style={{ marginTop: 4 }}>{it.rationale}</div>
                </div>

                <div className="kv" style={{ marginTop: 10 }}>
                  <div>
                    <label>Filters (JSON)</label>
                    <textarea
                      className="textarea"
                      value={pretty(it.filters)}
                      onChange={(e) => {
                        try {
                          const parsed = JSON.parse(e.target.value || '{}')
                          updateItem(idx, { filters: parsed })
                        } catch {
                          // ignore parse errors while typing
                        }
                      }}
                    />
                  </div>
                  <div>
                    <label>Expected yield</label>
                    <input className="input" value={it.expected_yield ?? ''} disabled />
                    <label style={{ marginTop: 10 }}>Negative filters (JSON)</label>
                    <textarea
                      className="textarea"
                      value={pretty(it.negative_filters || {})}
                      onChange={(e) => {
                        try {
                          const parsed = JSON.parse(e.target.value || '{}')
                          updateItem(idx, { negative_filters: parsed })
                        } catch {}
                      }}
                    />
                  </div>
                </div>
              </div>
            ))}

            <ArtifactViewer title="Search Plan JSON" data={localPlan} />
          </>
        )}
      </div>
    </div>
  )
}
