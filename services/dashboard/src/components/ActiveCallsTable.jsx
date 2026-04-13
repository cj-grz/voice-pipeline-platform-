import React, { useState, useEffect } from 'react'

const statusColors = {
  queued: '#d29922',
  ringing: '#58a6ff',
  connected: '#3fb950',
  disconnecting: '#f85149',
}

function formatDuration(startedAt) {
  if (!startedAt) return '--:--'
  const elapsed = Math.floor((Date.now() - new Date(startedAt).getTime()) / 1000)
  if (elapsed < 0) return '00:00'
  const mins = Math.floor(elapsed / 60)
  const secs = elapsed % 60
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`
}

function DurationCell({ startedAt }) {
  const [display, setDisplay] = useState(() => formatDuration(startedAt))

  useEffect(() => {
    const timer = setInterval(() => {
      setDisplay(formatDuration(startedAt))
    }, 1000)
    return () => clearInterval(timer)
  }, [startedAt])

  return <span className="mono">{display}</span>
}

export default function ActiveCallsTable({ calls = [], onHangup }) {
  if (!calls.length) {
    return (
      <div className="card">
        <h3 className="section-title">Active Calls</h3>
        <div className="table-empty">No active calls</div>
      </div>
    )
  }

  return (
    <div className="card">
      <h3 className="section-title">
        Active Calls
        <span className="badge badge-blue">{calls.length}</span>
      </h3>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Call ID</th>
              <th>Direction</th>
              <th>Caller</th>
              <th>Callee</th>
              <th>Status</th>
              <th>Duration</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {calls.map(call => (
              <tr key={call.id}>
                <td className="mono">{String(call.id).slice(0, 8)}</td>
                <td>
                  <span className={`direction-badge ${call.direction}`}>
                    {call.direction === 'inbound' ? '\u2190 IN' : 'OUT \u2192'}
                  </span>
                </td>
                <td className="mono">{call.caller_number}</td>
                <td className="mono">{call.callee_number}</td>
                <td>
                  <span
                    className="status-badge"
                    style={{ background: `${statusColors[call.status] || '#8b949e'}22`, color: statusColors[call.status] || '#8b949e' }}
                  >
                    {call.status}
                  </span>
                </td>
                <td><DurationCell startedAt={call.started_at} /></td>
                <td>
                  <button
                    className="btn btn-danger btn-sm"
                    onClick={() => onHangup?.(call.id)}
                  >
                    Hangup
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
