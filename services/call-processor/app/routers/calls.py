from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_session, Call, Tenant
from app.models.schemas import CallCreate, CallResponse, CallStats

router = APIRouter(prefix="/api/calls", tags=["calls"])


@router.post("/", response_model=CallResponse)
async def create_call(
    body: CallCreate,
    request: Request,
    session: AsyncSession = Depends(get_session),
):
    tenant_id = getattr(request.state, "tenant_id", None)
    if not tenant_id:
        raise HTTPException(status_code=400, detail="X-Tenant-ID header required")

    tenant = await session.get(Tenant, UUID(tenant_id))
    if not tenant:
        raise HTTPException(status_code=404, detail="tenant not found")

    engine = request.app.state.call_engine
    try:
        call = await engine.initiate_call(
            session, UUID(tenant_id), body.caller_number, body.callee_number, body.direction
        )
    except ValueError as e:
        raise HTTPException(status_code=429, detail=str(e))

    return call


@router.get("/", response_model=list[CallResponse])
async def list_calls(
    tenant_id: Optional[UUID] = Query(None),
    status: Optional[str] = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_session),
):
    query = select(Call)
    if tenant_id:
        query = query.where(Call.tenant_id == tenant_id)
    if status:
        query = query.where(Call.status == status)
    query = query.order_by(Call.started_at.desc()).limit(limit).offset(offset)

    result = await session.execute(query)
    return result.scalars().all()


@router.get("/active", response_model=list[CallResponse])
async def active_calls(
    request: Request,
    session: AsyncSession = Depends(get_session),
):
    query = select(Call).where(Call.status.in_(["queued", "ringing", "connected"]))

    tenant_id = getattr(request.state, "tenant_id", None)
    if tenant_id:
        query = query.where(Call.tenant_id == UUID(tenant_id))

    query = query.order_by(Call.started_at.desc())
    result = await session.execute(query)
    return result.scalars().all()


@router.get("/stats/summary", response_model=CallStats)
async def call_stats(
    tenant_id: Optional[UUID] = Query(None),
    session: AsyncSession = Depends(get_session),
):
    base = select(Call)
    if tenant_id:
        base = base.where(Call.tenant_id == tenant_id)

    total = await session.scalar(
        select(func.count()).select_from(base.subquery())
    )

    active = await session.scalar(
        select(func.count()).select_from(
            base.where(Call.status.in_(["queued", "ringing", "connected"])).subquery()
        )
    )

    completed = await session.scalar(
        select(func.count()).select_from(
            base.where(Call.status == "completed").subquery()
        )
    )

    failed = await session.scalar(
        select(func.count()).select_from(
            base.where(Call.status == "failed").subquery()
        )
    )

    avg_dur = await session.scalar(
        select(func.avg(Call.duration_seconds)).where(
            Call.status == "completed",
            Call.duration_seconds.is_not(None),
            *([Call.tenant_id == tenant_id] if tenant_id else [])
        )
    )

    total = total or 0
    completed = completed or 0
    rate = (completed / total * 100) if total > 0 else 0.0

    return CallStats(
        total_calls=total,
        active_calls=active or 0,
        completed_calls=completed,
        failed_calls=failed or 0,
        avg_duration=round(avg_dur, 2) if avg_dur else None,
        success_rate=round(rate, 2),
    )


@router.get("/{call_id}", response_model=CallResponse)
async def get_call(
    call_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    call = await session.get(Call, call_id)
    if not call:
        raise HTTPException(status_code=404, detail="call not found")
    return call


@router.post("/{call_id}/hangup", response_model=CallResponse)
async def hangup_call(
    call_id: UUID,
    request: Request,
    session: AsyncSession = Depends(get_session),
):
    engine = request.app.state.call_engine
    try:
        call = await engine.hangup_call(session, call_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return call
