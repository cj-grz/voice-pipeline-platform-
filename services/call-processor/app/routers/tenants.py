from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_session, Tenant, Call
from app.models.schemas import TenantCreate, TenantResponse

router = APIRouter(prefix="/api/tenants", tags=["tenants"])


@router.post("/", response_model=TenantResponse)
async def create_tenant(
    body: TenantCreate,
    session: AsyncSession = Depends(get_session),
):
    tenant = Tenant(
        name=body.name,
        slug=body.slug,
        max_concurrent_calls=body.max_concurrent_calls,
    )
    session.add(tenant)
    await session.commit()
    await session.refresh(tenant)
    return tenant


@router.get("/", response_model=list[TenantResponse])
async def list_tenants(
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(select(Tenant).order_by(Tenant.created_at))
    return result.scalars().all()


@router.get("/{tenant_id}")
async def get_tenant(
    tenant_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    tenant = await session.get(Tenant, tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="tenant not found")

    active_count = await session.scalar(
        select(func.count()).select_from(Call).where(
            Call.tenant_id == tenant_id,
            Call.status.in_(["queued", "ringing", "connected"])
        )
    )

    return {
        "id": tenant.id,
        "name": tenant.name,
        "slug": tenant.slug,
        "max_concurrent_calls": tenant.max_concurrent_calls,
        "is_active": tenant.is_active,
        "created_at": tenant.created_at,
        "active_calls": active_count or 0,
    }
