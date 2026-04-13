import React, { useMemo } from 'react'
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Legend
} from 'recharts'

function bucketCalls(calls) {
  const now = Date.now()
  const thirtyMinAgo = now - 30 * 60 * 1000
  const buckets = []

  for (let i = 0; i < 30; i++) {
    const bucketStart = thirtyMinAgo + i * 60 * 1000
    const bucketEnd = bucketStart + 60 * 1000
    const time = new Date(bucketStart)
    const label = `${String(time.getHours()).padStart(2, '0')}:${String(time.getMinutes()).padStart(2, '0')}`

    let completed = 0, failed = 0, active = 0

    for (const call of calls) {
      const started = new Date(call.started_at).getTime()
      if (started < bucketStart || started >= bucketEnd) continue

      if (call.status === 'completed') completed++
      else if (call.status === 'failed' || call.status === 'error') failed++
      else active++
    }

    buckets.push({ time: label, completed, failed, active })
  }

  return buckets
}

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null

  return (
    <div className="chart-tooltip">
      <p className="chart-tooltip-label">{label}</p>
      {payload.map((entry) => (
        <p key={entry.dataKey} style={{ color: entry.color }}>
          {entry.name}: {entry.value}
        </p>
      ))}
    </div>
  )
}

export default function CallChart({ calls = [] }) {
  const data = useMemo(() => bucketCalls(calls), [calls])
  const hasData = calls.length > 0

  if (!hasData) {
    return (
      <div className="card chart-container">
        <h3 className="section-title">Call Volume (30 min)</h3>
        <div className="chart-empty">Waiting for call data...</div>
      </div>
    )
  }

  return (
    <div className="card chart-container">
      <h3 className="section-title">Call Volume (30 min)</h3>
      <ResponsiveContainer width="100%" height={280}>
        <AreaChart data={data} margin={{ top: 8, right: 16, left: -8, bottom: 0 }}>
          <defs>
            <linearGradient id="gradCompleted" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#3fb950" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#3fb950" stopOpacity={0} />
            </linearGradient>
            <linearGradient id="gradFailed" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#f85149" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#f85149" stopOpacity={0} />
            </linearGradient>
            <linearGradient id="gradActive" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#58a6ff" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#58a6ff" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#30363d" />
          <XAxis
            dataKey="time"
            stroke="#8b949e"
            tick={{ fill: '#8b949e', fontSize: 11 }}
            interval={4}
          />
          <YAxis
            stroke="#8b949e"
            tick={{ fill: '#8b949e', fontSize: 11 }}
            allowDecimals={false}
          />
          <Tooltip content={<CustomTooltip />} />
          <Legend
            wrapperStyle={{ color: '#8b949e', fontSize: 12, paddingTop: 8 }}
          />
          <Area
            type="monotone"
            dataKey="completed"
            name="Completed"
            stroke="#3fb950"
            fill="url(#gradCompleted)"
            strokeWidth={2}
          />
          <Area
            type="monotone"
            dataKey="failed"
            name="Failed"
            stroke="#f85149"
            fill="url(#gradFailed)"
            strokeWidth={2}
          />
          <Area
            type="monotone"
            dataKey="active"
            name="Active"
            stroke="#58a6ff"
            fill="url(#gradActive)"
            strokeWidth={2}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  )
}
