import React from 'react'

export default function ArtifactViewer(props: { title: string; data: any }) {
  const { title, data } = props
  return (
    <div style={{ marginTop: 10 }}>
      <div className="muted" style={{ marginBottom: 6 }}>{title}</div>
      <pre className="code">{JSON.stringify(data, null, 2)}</pre>
    </div>
  )
}
