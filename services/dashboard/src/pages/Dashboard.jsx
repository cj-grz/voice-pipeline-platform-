import React, { useState, useCallback, useEffect } from 'react'
import MetricCard from '../components/MetricCard'
import CallChart from '../components/CallChart'
import ActiveCallsTable from '../components/ActiveCallsTable'
import SystemHealth from '../components/SystemHealth'
import TenantSelector from '../components/TenantSelector'
import usePolling from '../hooks/usePolling'
import useWebSocket from '../hooks/useWebSocket'
import { getTenants, getActiveCalls, getStats, getCalls, hangupCall, checkHealth } from '../services/api'

export default function Dashboard() {
  const [selectedTenant, setSelectedTenant] = useState(null)
  const { lastEvent, connected: wsConnected } = useWebSocket()

  const { data: health } = usePolling(checkHealth, 10000)
  const { data: tenants } = usePolling(getTenants, 30000)

  const fetchStats = useCallback(
    () => getStats(selectedTenant),
    [selectedTenant]
  )
  const { data: stats } = usePolling(fetchStats, 3000)

  const fetchActive = useCallback(
    () => getActiveCalls(),
    []
  )
  const { data: activeCalls } = usePolling(fetchActive, 2000)

  const fetchCalls = useCallback(
    () => getCalls({ tenant_id: selectedTenant, limit: 200 }),
    [selectedTenant]
  )
  const { data: allCalls } = usePolling(fetchCalls, 5000)

  const filteredActive = activeCalls
    ? selectedTenant
      ? activeCalls.filter(c => c.tenant_id === selectedTenant)
      : activeCalls
    : []

  const handleHangup = async (callId) => {
    try {
      await hangupCall(callId)
    } catch {
      // will refresh on next poll
    }
  }

  const apiHealthy = health?.status === 'healthy'

  const formatDuration = (seconds) => {
    if (seconds == null) return '--'
    return `${seconds.toFixed(1)}s`
  }

  const formatRate = (rate) => {
    if (rate == null) return '--'
    return `${rate.toFixed(1)}%`
  }

  return (
    <div className="dashboard">
      <header className="top-bar">
        <div className="top-bar-left">
          <h1 className="app-title">
            <span className="title-icon">&#9678;</span>
            Voice Pipeline Monitor
          </h1>
        </div>
        <div className="top-bar-right">
          <SystemHealth apiHealthy={apiHealthy} wsConnected={wsConnected} />
          <TenantSelector
            tenants={tenants || []}
            selected={selectedTenant}
            onSelect={setSelectedTenant}
          />
        </div>
      </header>

      <div className="metrics-grid">
        <MetricCard
          label="Total Calls"
          value={stats?.total_calls ?? '--'}
          subtitle="all time"
          color="var(--blue)"
        />
        <MetricCard
          label="Active Calls"
          value={stats?.active_calls ?? '--'}
          subtitle="currently in progress"
          color="var(--green)"
        />
        <MetricCard
          label="Success Rate"
          value={formatRate(stats?.success_rate)}
          subtitle={`${stats?.completed_calls ?? 0} completed / ${stats?.failed_calls ?? 0} failed`}
          color="var(--yellow)"
        />
        <MetricCard
          label="Avg Duration"
          value={formatDuration(stats?.avg_duration)}
          subtitle="per completed call"
          color="var(--purple)"
        />
      </div>

      <CallChart calls={allCalls || []} />

      <ActiveCallsTable calls={filteredActive} onHangup={handleHangup} />

      {lastEvent && (
        <div className="card event-log">
          <h3 className="section-title">Latest Event</h3>
          <pre className="event-json">{JSON.stringify(lastEvent, null, 2)}</pre>
        </div>
      )}
    </div>
  )
}
