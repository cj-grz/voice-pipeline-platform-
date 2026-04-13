import React from 'react'

export default function MetricCard({ label, value, subtitle, color = 'var(--blue)' }) {
  return (
    <div className="card metric-card" style={{ borderLeft: `3px solid ${color}` }}>
      <span className="metric-label">{label}</span>
      <span className="metric-value" style={{ color }}>{value ?? '--'}</span>
      {subtitle && <span className="metric-subtitle">{subtitle}</span>}
    </div>
  )
}
