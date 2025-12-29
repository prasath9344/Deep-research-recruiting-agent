import React from 'react'

export type StepKey =
  | 'intake'
  | 'rubric'
  | 'source'
  | 'plan'
  | 'run'
  | 'candidates'
  | 'evaluate'
  | 'shortlist'
  | 'feedback'

export const steps: { key: StepKey; title: string; subtitle: string }[] = [
  { key: 'intake', title: 'Intake', subtitle: 'JD + HM notes + constraints' },
  { key: 'rubric', title: 'Rubric', subtitle: 'Signals → weighted criteria' },
  { key: 'source', title: 'Source', subtitle: 'Configurable search connector' },
  { key: 'plan', title: 'Search Plan', subtitle: 'Query + filters strategy' },
  { key: 'run', title: 'Search Runs', subtitle: 'Execute & consolidate' },
  { key: 'candidates', title: 'Candidate List', subtitle: 'Top ~30 resumes' },
  { key: 'evaluate', title: 'Deep Evaluation', subtitle: 'Rubric scoring + evidence' },
  { key: 'shortlist', title: 'Final Shortlist', subtitle: 'Top 3–4 + reasoning' },
  { key: 'feedback', title: 'Feedback', subtitle: 'Outcome + process learnings' }
]

export default function Timeline(props: {
  active: StepKey
  onSelect: (k: StepKey) => void
  lastStep?: string
}) {
  const { active, onSelect, lastStep } = props
  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <div className="title">Research Timeline</div>
          <div className="muted">Agent artifacts per step</div>
        </div>
        <div className="muted">{lastStep ? `last: ${lastStep}` : ''}</div>
      </div>
      <div className="panel-body step-list">
        {steps.map((s) => (
          <div
            key={s.key}
            className={`step-item ${active === s.key ? 'active' : ''}`}
            onClick={() => onSelect(s.key)}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8 }}>
              <div style={{ fontWeight: 800, fontSize: 13 }}>{s.title}</div>
              <div className="muted">{s.key}</div>
            </div>
            <div className="muted">{s.subtitle}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
