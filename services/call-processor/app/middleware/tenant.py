from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

SKIP_PATHS = {"/health", "/ready", "/metrics", "/docs", "/openapi.json", "/ws"}


class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if any(request.url.path.startswith(p) for p in SKIP_PATHS):
            return await call_next(request)

        tenant_id = request.headers.get("X-Tenant-ID")
        request.state.tenant_id = tenant_id

        return await call_next(request)
