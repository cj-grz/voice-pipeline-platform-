from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class TenantCreate(BaseModel):
    name: str
    slug: str
    max_concurrent_calls: int = 50


class TenantResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    max_concurrent_calls: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CallCreate(BaseModel):
    caller_number: str
    callee_number: str
    direction: str = "outbound"


class CallResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    caller_number: str
    callee_number: str
    status: str
    direction: str
    started_at: Optional[datetime] = None
    connected_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)


class CallStats(BaseModel):
    total_calls: int
    active_calls: int
    completed_calls: int
    failed_calls: int
    avg_duration: Optional[float]
    success_rate: float


class AgentResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    name: str
    status: str
    current_call_id: Optional[UUID] = None

    model_config = ConfigDict(from_attributes=True)


class SystemStats(BaseModel):
    total_calls: int
    active_calls: int
    total_tenants: int
    uptime_seconds: float
    calls_per_minute: float
