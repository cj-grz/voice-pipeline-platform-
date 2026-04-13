import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export const getTenants = () => api.get('/tenants').then(r => r.data)

export const getCalls = (params) => api.get('/calls', { params }).then(r => r.data)

export const getActiveCalls = () => api.get('/calls/active').then(r => r.data)

export const getStats = (tenantId) => {
  const params = tenantId ? { tenant_id: tenantId } : {}
  return api.get('/calls/stats/summary', { params }).then(r => r.data)
}

export const createCall = (tenantId, data) =>
  api.post('/calls', data, { headers: { 'X-Tenant-ID': tenantId } }).then(r => r.data)

export const hangupCall = (callId) =>
  api.post(`/calls/${callId}/hangup`).then(r => r.data)

export const checkHealth = () =>
  axios.get('/health').then(r => r.data).catch(() => null)
