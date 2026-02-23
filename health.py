from __future__ import annotations

from typing import Any, Dict

from fastapi import APIRouter, Request


router = APIRouter()


@router.get("/health/redis")
async def health_redis(request: Request) -> Dict[str, Any]:
    client = getattr(request.app.state, "redis_client", None)
    if client is None:
        return {"ok": False, "detail": "redis client not initialized"}
    try:
        await client.ping()
        return {"ok": True}
    except Exception as exc:
        return {"ok": False, "detail": str(exc)}


@router.get("/health/postgres")
async def health_postgres(request: Request) -> Dict[str, Any]:
    pool = getattr(request.app.state, "pg_pool", None)
    if pool is None:
        return {"ok": False, "detail": "postgres pool not initialized"}
    try:
        async with pool.acquire() as conn:
            await conn.fetchval("SELECT 1")
        return {"ok": True}
    except Exception as exc:
        return {"ok": False, "detail": str(exc)}


@router.get("/health/ingestion")
async def health_ingestion(request: Request) -> Dict[str, Any]:
    loop = getattr(request.app.state, "loop", None)
    if loop is None:
        return {"ok": False, "detail": "event loop not initialized"}
    queue = getattr(loop, "queue", None)
    depth = queue.qsize() if queue is not None else None
    return {"ok": True, "queue_depth": depth, "loop_alive": queue is not None}
