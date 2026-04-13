import asyncio
import random
import uuid
from datetime import datetime, timezone

import json
import redis.asyncio as aioredis
from sqlalchemy import select, update, func

from app.config import Settings
from app.models.database import get_session, Call, Agent
from app.services.metrics import CALLS_TOTAL, CALLS_ACTIVE, CALL_DURATION, CALL_ERRORS

settings = Settings()


class CallEngine:
    def __init__(self):
        self.redis = None
        self._tasks: dict[str, asyncio.Task] = {}

    async def connect(self):
        self.redis = aioredis.from_url(settings.REDIS_URL, decode_responses=False)

    async def disconnect(self):
        for task in self._tasks.values():
            task.cancel()
        self._tasks.clear()
        if self.redis:
            await self.redis.close()

    async def initiate_call(self, session, tenant_id, caller, callee, direction):
        active_count = await self.get_active_count(tenant_id)

        from app.models.database import Tenant
        tenant = await session.get(Tenant, tenant_id)
        if not tenant:
            raise ValueError("tenant not found")
        if active_count >= tenant.max_concurrent_calls:
            raise ValueError("concurrent call limit reached")

        call = Call(
            id=uuid.uuid4(),
            tenant_id=tenant_id,
            caller_number=caller,
            callee_number=callee,
            direction=direction,
            status="queued",
        )
        session.add(call)
        await session.commit()
        await session.refresh(call)

        tenant_slug = tenant.slug
        CALLS_ACTIVE.labels(tenant=tenant_slug).inc()
        CALLS_TOTAL.labels(tenant=tenant_slug, status="queued", direction=direction).inc()

        if self.redis:
            await self.redis.sadd(f"active_calls:{tenant_id}", str(call.id))

        task = asyncio.create_task(self._simulate_call(call.id, tenant_id, tenant_slug))
        self._tasks[str(call.id)] = task

        return call

    async def _simulate_call(self, call_id, tenant_id, tenant_slug):
        try:
            # queued -> ringing
            await asyncio.sleep(random.uniform(1, 3))
            await self._update_status(call_id, "ringing")
            await self._publish_event("call.ringing", {
                "call_id": str(call_id), "tenant_id": str(tenant_id)
            })

            # ringing -> connected or failed (10% failure rate)
            await asyncio.sleep(random.uniform(3, 8))
            if random.random() < 0.10:
                await self._update_status(call_id, "failed")
                CALL_ERRORS.labels(tenant=tenant_slug, error_type="no_answer").inc()
                CALLS_ACTIVE.labels(tenant=tenant_slug).dec()
                await self._publish_event("call.failed", {
                    "call_id": str(call_id), "tenant_id": str(tenant_id)
                })
                await self._cleanup(call_id, tenant_id)
                return

            now = datetime.now(timezone.utc)
            await self._update_status(call_id, "connected", connected_at=now)
            await self._publish_event("call.connected", {
                "call_id": str(call_id), "tenant_id": str(tenant_id)
            })

            # connected -> completed
            duration = random.uniform(10, 60)
            await asyncio.sleep(duration)

            ended = datetime.now(timezone.utc)
            await self._update_status(
                call_id, "completed", ended_at=ended, duration_seconds=duration
            )
            CALLS_ACTIVE.labels(tenant=tenant_slug).dec()
            CALL_DURATION.labels(tenant=tenant_slug).observe(duration)
            CALLS_TOTAL.labels(tenant=tenant_slug, status="completed", direction="outbound").inc()
            await self._publish_event("call.completed", {
                "call_id": str(call_id), "tenant_id": str(tenant_id),
                "duration": round(duration, 2)
            })
            await self._cleanup(call_id, tenant_id)

        except asyncio.CancelledError:
            await self._update_status(call_id, "completed")
            await self._cleanup(call_id, tenant_id)
        except Exception as e:
            CALL_ERRORS.labels(tenant=tenant_slug, error_type="internal").inc()
            try:
                await self._update_status(call_id, "failed")
                await self._cleanup(call_id, tenant_id)
            except Exception:
                pass

    async def _update_status(self, call_id, status, **kwargs):
        async for session in get_session():
            stmt = (
                update(Call)
                .where(Call.id == call_id)
                .values(status=status, **kwargs)
            )
            await session.execute(stmt)
            await session.commit()
            break

    async def hangup_call(self, session, call_id):
        call = await session.get(Call, call_id)
        if not call:
            raise ValueError("call not found")

        now = datetime.now(timezone.utc)
        duration = None
        if call.connected_at:
            duration = (now - call.connected_at).total_seconds()

        call.status = "completed"
        call.ended_at = now
        call.duration_seconds = duration
        await session.commit()
        await session.refresh(call)

        task = self._tasks.pop(str(call_id), None)
        if task:
            task.cancel()

        await self._cleanup(call_id, call.tenant_id)

        await self._publish_event("call.hangup", {
            "call_id": str(call_id), "tenant_id": str(call.tenant_id)
        })

        return call

    async def get_active_count(self, tenant_id):
        if self.redis:
            try:
                return await self.redis.scard(f"active_calls:{tenant_id}")
            except Exception:
                pass

        # fallback to DB
        async for session in get_session():
            result = await session.scalar(
                select(func.count()).select_from(Call).where(
                    Call.tenant_id == tenant_id,
                    Call.status.in_(["queued", "ringing", "connected"])
                )
            )
            return result or 0

    async def _cleanup(self, call_id, tenant_id):
        if self.redis:
            try:
                await self.redis.srem(f"active_calls:{tenant_id}", str(call_id))
            except Exception:
                pass
        self._tasks.pop(str(call_id), None)

    async def _publish_event(self, event_type, call_data):
        if not self.redis:
            return
        try:
            event = {"type": event_type, "data": call_data, "timestamp": datetime.now(timezone.utc).isoformat()}
            await self.redis.publish("call_events", json.dumps(event))
        except Exception:
            pass
