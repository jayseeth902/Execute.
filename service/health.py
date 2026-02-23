from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, Request


router = APIRouter()


@router.get("/health/live")
async def health_live() -> Dict[str, Any]:
    return {"status": "ok"}


@router.get("/health/ready")
async def health_ready(request: Request) -> Dict[str, Any]:
    checks: Dict[str, Any] = {"postgres": False, "redis": False}
    details: Dict[str, Any] = {}

    pool = getattr(request.app.state, "pg_pool", None)
    if pool is not None:
        try:
            async with pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
            checks["postgres"] = True
        except Exception as exc:
            details["postgres_error"] = str(exc)

    client = getattr(request.app.state, "redis_client", None)
    if client is not None:
        try:
            await client.ping()
            checks["redis"] = True
        except Exception as exc:
            details["redis_error"] = str(exc)

    ok = all(checks.values())
    response: Dict[str, Any] = {"status": "ok" if ok else "degraded", "checks": checks}
    if details:
        response["details"] = details
    return response
