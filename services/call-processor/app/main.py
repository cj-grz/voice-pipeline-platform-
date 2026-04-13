from contextlib import asynccontextmanager

import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, func

from app.config import Settings
from app.models.database import init_db, get_session, Tenant
from app.routers import calls, tenants, health
from app.services.call_engine import CallEngine
from app.services.metrics import get_metrics_app
from app.middleware.tenant import TenantMiddleware

settings = Settings()
call_engine = CallEngine()


@asynccontextmanager
async def lifespan(app):
    await init_db()
    await call_engine.connect()

    async for session in get_session():
        count = await session.scalar(select(func.count()).select_from(Tenant))
        if count == 0:
            defaults = [
                Tenant(name="Acme Corp", slug="acme", max_concurrent_calls=30),
                Tenant(name="Globex Inc", slug="globex", max_concurrent_calls=50),
                Tenant(name="Initech", slug="initech", max_concurrent_calls=20),
            ]
            session.add_all(defaults)
            await session.commit()
        break

    yield
    await call_engine.disconnect()


app = FastAPI(title="Voice Pipeline API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(TenantMiddleware)

metrics_app = get_metrics_app()
app.mount("/metrics", metrics_app)

app.include_router(health.router)
app.include_router(calls.router)
app.include_router(tenants.router)

app.state.call_engine = call_engine


@app.websocket("/ws/calls")
async def call_events_ws(websocket: WebSocket):
    await websocket.accept()
    pubsub = call_engine.redis.pubsub()
    await pubsub.subscribe("call_events")
    try:
        async for message in pubsub.listen():
            if message["type"] == "message":
                await websocket.send_text(message["data"].decode())
    except WebSocketDisconnect:
        pass
    finally:
        await pubsub.unsubscribe("call_events")
        await pubsub.close()
