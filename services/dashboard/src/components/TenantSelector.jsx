import React from 'react'

export default function TenantSelector({ tenants = [], selected, onSelect }) {
  return (
    <select
      className="tenant-select"
      value={selected || ''}
      onChange={(e) => onSelect(e.target.value || null)}
    >
      <option value="">All Tenants</option>
      {tenants.map(t => (
        <option key={t.id} value={t.id}>
          {t.name}{t.is_active ? '' : ' (inactive)'}
        </option>
      ))}
    </select>
  )
}
