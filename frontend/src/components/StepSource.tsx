import React, { useState } from 'react'
import { ProjectState, SourceConfig } from '../types'
import { updateSource, runToStep } from '../api'
import ArtifactViewer from './ArtifactViewer'

export default function StepSource(props: {
  projectId: string
  state: ProjectState | null
  onState: (s: ProjectState) => void
}) {
  const { projectId, state, onState } = props
  const [source, setSource] = useState<SourceConfig>(state?.intake?.source || { type: 'mock' })
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)

  React.useEffect(() => {
    setSource(state?.intake?.source || { type: 'mock' })
  }, [state?.project_id, state?.intake?.source?.type])

  async function save() {
    setSaving(true); setError(null)
    try {
      const s = await updateSource(projectId, source)
      onState(s)
    } catch (e: any) {
      setError(String(e.message || e))
    } finally {
      setSaving(false)
    }
  }

  async function generatePlan() {
    setSaving(true); setError(null)
    try {
      await updateSource(projectId, source)
      const s = await runToStep(projectId, 'plan')
      onState(s)
    } catch (e: any) {
      setError(String(e.message || e))
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <div className="title">3) Source configuration</div>
          <div className="muted">Choose the search connector. This starter ships with a mock local resume database.</div>
        </div>
        <div className="right-actions">
          <button className="btn" onClick={save} disabled={saving}>{saving ? 'Saving…' : 'Save'}</button>
          <button className="btn primary" onClick={generatePlan} disabled={saving}>{saving ? 'Running…' : 'Generate Plan'}</button>
        </div>
      </div>
      <div className="panel-body">
        {error ? <div style={{ color: '#b91c1c', marginBottom: 10 }}>{error}</div> : null}

        <label>Source type</label>
        <select className="select" value={source.type} onChange={(e) => setSource({ ...source, type: e.target.value as any })}>
          <option value="mock">Mock Resume DB (local)</option>
          <option value="custom" disabled>Custom (not in starter)</option>
        </select>

        {source.type === 'custom' ? (
          <div style={{ marginTop: 12 }}>
            <label>Base URL</label>
            <input className="input" value={source.base_url || ''} onChange={(e) => setSource({ ...source, base_url: e.target.value })} />
            <label style={{ marginTop: 10 }}>API key</label>
            <input className="input" value={source.api_key || ''} onChange={(e) => setSource({ ...source, api_key: e.target.value })} />
          </div>
        ) : (
          <div className="muted" style={{ marginTop: 12 }}>
            Mock source loads resumes from <code>backend/app/data/mock_resumes.json</code>.
          </div>
        )}

        <ArtifactViewer title="Source config" data={source} />
      </div>
    </div>
  )
}
