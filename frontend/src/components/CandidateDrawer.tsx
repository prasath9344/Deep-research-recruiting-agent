import React, { useMemo } from 'react'
import { ProjectState } from '../types'

export default function CandidateDrawer(props: {
  state: ProjectState | null
  selectedCandidateId: string | null
  onSelectCandidate: (id: string) => void
}) {
  const { state, selectedCandidateId, onSelectCandidate } = props

  const candidates = state?.candidate_set?.candidates || []
  const selected = selectedCandidateId ? state?.dossiers?.[selectedCandidateId] : null

  const selectedScore = useMemo(() => {
    if (!state?.evaluation || !selectedCandidateId) return null
    return state.evaluation.candidate_scores.find((c) => c.candidate_id === selectedCandidateId) || null
  }, [state, selectedCandidateId])

  return (
    <div className="panel">
      <div className="panel-header">
        <div>
          <div className="title">Candidates</div>
          <div className="muted">{candidates.length ? `${candidates.length} in set` : 'No candidates yet'}</div>
        </div>
        <div className="right-actions">
          <span className="muted">{selectedCandidateId || ''}</span>
        </div>
      </div>
      <div className="panel-body">
        {candidates.length === 0 ? (
          <div className="muted">Run the search plan to populate a top ~30 list.</div>
        ) : (
          <>
            <div style={{ marginBottom: 12 }}>
              {candidates.slice(0, 30).map((c) => (
                <div
                  key={c.candidate_id}
                  className={`candidate-row ${selectedCandidateId === c.candidate_id ? 'active' : ''}`}
                  onClick={() => onSelectCandidate(c.candidate_id)}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', gap: 8 }}>
                    <div style={{ fontWeight: 800, fontSize: 13 }}>{c.name}</div>
                    <div className="muted">{(c.retrieval_score * 100).toFixed(0)}%</div>
                  </div>
                  <div className="muted">{c.headline}</div>
                  <div className="muted">{c.location}</div>
                  <div style={{ marginTop: 6 }}>
                    {c.tags.map((t, i) => (
                      <span key={i} className="chip">
                        {t}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
            </div>

            {selected ? (
              <>
                <div className="hr" />
                <div style={{ fontWeight: 800 }}>{selected.name}</div>
                <div className="muted">{selected.headline} • {selected.location} • {selected.years_experience} yrs</div>
                <div style={{ marginTop: 8 }}>
                  <div className="muted">Top skills</div>
                  <div style={{ marginTop: 4 }}>
                    {selected.skills.slice(0, 10).map((s, i) => (
                      <span key={i} className="chip">{s}</span>
                    ))}
                  </div>
                </div>
                {selectedScore ? (
                  <div style={{ marginTop: 10 }}>
                    <div className="muted">Evaluation</div>
                    <div style={{ fontWeight: 800, fontSize: 14 }}>
                      Total score: {selectedScore.total_weighted_score.toFixed(1)} {selectedScore.gate_pass ? '✅' : '⛔'}
                    </div>
                    <div className="muted">Criteria scored: {selectedScore.criterion_scores.length}</div>
                  </div>
                ) : null}
              </>
            ) : (
              <div className="muted">Select a candidate to view dossier + scoring.</div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
