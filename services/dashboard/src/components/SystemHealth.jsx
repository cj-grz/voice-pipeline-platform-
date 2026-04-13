import React from 'react'

function StatusDot({ ok }) {
  return (
    <span
      className={`status-dot ${ok ? 'status-dot-ok' : 'status-dot-err'}`}
    />
  )
}

export default function SystemHealth({ apiHealthy, wsConnected }) {
  return (
    <div className="health-bar">
      <div className="health-item">
        <StatusDot ok={apiHealthy} />
        <span className="health-label">API {apiHealthy ? 'Connected' : 'Disconnected'}</span>
      </div>
      <div className="health-item">
        <StatusDot ok={wsConnected} />
        <span className="health-label">WebSocket {wsConnected ? 'Live' : 'Disconnected'}</span>
      </div>
    </div>
  )
}
