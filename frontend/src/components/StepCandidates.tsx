import React from 'react'
import { ProjectState } from '../types'

export default function StepCandidates(props: {
  state: ProjectState | null
  selectedCandidateId: string | null
}) {
  const { state, selectedCandidateId } = props
  const dossier = selectedCandidateId ? state?.dossiers?.[selectedCandidateId] : null
  const hit = selectedCandidateId ? state?.candidate_set?.candidates?.find(c => c.candidate_id === selectedCandidateId) : null

  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <div className="title">6) Candidate List</div>
          <div className="muted">Review the top ~30 and select one to inspect.</div>
        </div>
        <div className="right-actions">
          <span className="muted">Select via right drawer →</span>
        </div>
      </div>
      <div className="panel-body">
        {!state?.candidate_set ? (
          <div className="muted">No candidate set yet. Run searches first.</div>
        ) : (
          <>
            <div className="muted">Tip: click a candidate on the right to open their dossier.</div>

            {dossier ? (
              <>
                <div className="hr" />
                <div style={{ fontWeight: 900 }}>{dossier.name}</div>
                <div className="muted">{dossier.headline} • {dossier.location} • {dossier.years_experience} yrs</div>
                {hit?.matched_snippets?.length ? (
                  <div style={{ marginTop: 10 }}>
                    <div style={{ fontWeight: 800 }}>Matched snippets</div>
                    {hit.matched_snippets.map((s, i) => (
                      <div key={i} className="muted">• {s}</div>
                    ))}
                  </div>
                ) : null}

                <div style={{ marginTop: 12 }}>
                  <div style={{ fontWeight: 800 }}>Resume (raw)</div>
                  <pre className="code" style={{ maxHeight: 360 }}>{dossier.resume_text}</pre>
                </div>
              </>
            ) : (
              <div className="muted" style={{ marginTop: 10 }}>No candidate selected yet.</div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
