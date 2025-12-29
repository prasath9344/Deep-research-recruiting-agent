import React, { useEffect, useState } from 'react'
import { Intake, ProjectState } from '../types'
import { updateIntake, runToStep } from '../api'

const defaultIntake: Intake = {
  job_description: '',
  hiring_manager_notes: '',
  constraints: {
    location: 'Remote, US',
    remote_ok: true,
    years_min: 5,
    years_max: null,
    industries: [],
    must_have_skills: ['Design Systems', 'B2B SaaS', 'Figma'],
    exclude_keywords: []
  },
  source: { type: 'mock' }
}

export default function StepIntake(props: {
  projectId: string
  state: ProjectState | null
  onState: (s: ProjectState) => void
}) {
  const { projectId, state, onState } = props
  const [form, setForm] = useState<Intake>(state?.intake || defaultIntake)
  const [saving, setSaving] = useState(false)
  const [running, setRunning] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (state?.intake) setForm(state.intake)
  }, [state?.project_id])

  async function save() {
    setSaving(true); setError(null)
    try {
      const s = await updateIntake(projectId, form)
      onState(s)
    } catch (e: any) {
      setError(String(e.message || e))
    } finally {
      setSaving(false)
    }
  }

  async function run(step: string) {
    setRunning(step); setError(null)
    try {
      // ensure intake saved first
      const s1 = await updateIntake(projectId, form)
      const s2 = await runToStep(projectId, step)
      onState(s2)
    } catch (e: any) {
      setError(String(e.message || e))
    } finally {
      setRunning(null)
    }
  }

  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <div className="title">1) Intake</div>
          <div className="muted">Paste JD + hiring manager notes (high signal) + constraints.</div>
        </div>
        <div className="right-actions">
          <button className="btn" onClick={save} disabled={saving}>{saving ? 'Saving…' : 'Save'}</button>
          <button className="btn primary" onClick={() => run('rubric')} disabled={!!running}>
            {running ? 'Running…' : 'Generate Rubric'}
          </button>
        </div>
      </div>
      <div className="panel-body">
        {error ? <div style={{ color: '#b91c1c', marginBottom: 10 }}>{error}</div> : null}

        <div className="kv">
          <div>
            <label>Job Description</label>
            <textarea
              className="textarea"
              value={form.job_description}
              onChange={(e) => setForm({ ...form, job_description: e.target.value })}
              placeholder="Paste the full job description…"
            />
          </div>
          <div>
            <label>Hiring Manager Notes (high signal)</label>
            <textarea
              className="textarea"
              value={form.hiring_manager_notes}
              onChange={(e) => setForm({ ...form, hiring_manager_notes: e.target.value })}
              placeholder="Paste notes from your HM conversation…"
            />
          </div>
        </div>

        <div className="hr" />

        <div className="kv">
          <div>
            <label>Location</label>
            <input
              className="input"
              value={form.constraints.location || ''}
              onChange={(e) => setForm({ ...form, constraints: { ...form.constraints, location: e.target.value } })}
            />
          </div>
          <div>
            <label>Remote OK?</label>
            <select
              className="select"
              value={String(form.constraints.remote_ok ?? true)}
              onChange={(e) => setForm({ ...form, constraints: { ...form.constraints, remote_ok: e.target.value === 'true' } })}
            >
              <option value="true">Yes</option>
              <option value="false">No</option>
            </select>
          </div>

          <div>
            <label>Years min</label>
            <input
              className="input"
              type="number"
              value={form.constraints.years_min ?? ''}
              onChange={(e) => setForm({ ...form, constraints: { ...form.constraints, years_min: e.target.value ? Number(e.target.value) : null } })}
            />
          </div>
          <div>
            <label>Years max (optional)</label>
            <input
              className="input"
              type="number"
              value={form.constraints.years_max ?? ''}
              onChange={(e) => setForm({ ...form, constraints: { ...form.constraints, years_max: e.target.value ? Number(e.target.value) : null } })}
            />
          </div>

          <div>
            <label>Must-have skills (comma separated)</label>
            <input
              className="input"
              value={(form.constraints.must_have_skills || []).join(', ')}
              onChange={(e) => setForm({ ...form, constraints: { ...form.constraints, must_have_skills: e.target.value.split(',').map(s => s.trim()).filter(Boolean) } })}
            />
          </div>
          <div>
            <label>Exclude keywords (comma separated)</label>
            <input
              className="input"
              value={(form.constraints.exclude_keywords || []).join(', ')}
              onChange={(e) => setForm({ ...form, constraints: { ...form.constraints, exclude_keywords: e.target.value.split(',').map(s => s.trim()).filter(Boolean) } })}
            />
          </div>
        </div>

        <div style={{ marginTop: 10 }} className="muted">
          Tip: This starter runs end-to-end on a local mock resume dataset. Set OPENAI_API_KEY to upgrade artifacts.
        </div>
      </div>
    </div>
  )
}
