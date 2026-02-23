from __future__ import annotations

import asyncio
from typing import Any, Dict

from fastapi import Body, FastAPI

from config.settings import get_settings
from ingestion.adapter import Adapter, adapt
from ingestion.consumer import IngestionConsumer
from ingestion.producer import IngestionProducer
from io.postgres import PostgresWriter, close_postgres_pool, create_postgres_pool
from io.redis import (
    RedisReader,
    RedisWriter,
    close_redis_client,
    create_redis_client,
)
from service.health import router as health_router
from service.event_loop import EventDrivenLoop
from service.logging import log_error, log_info, log_ingestion
from service.router import MessageRouter


app = FastAPI(title="Execute I/O Service")
app.include_router(health_router)
settings = get_settings()


@app.on_event("startup")
async def _startup() -> None:
    log_info("startup", "initializing service")
    pg_pool = await create_postgres_pool(settings.postgres_dsn)
    redis_client = await create_redis_client(settings.redis_url)

    pg_writer = PostgresWriter(pool=pg_pool)
    redis_writer = RedisWriter(client=redis_client, ttl_seconds=settings.cache_ttl_seconds)
    redis_reader = RedisReader(client=redis_client)

    router = MessageRouter(pg_writer=pg_writer, redis_writer=redis_writer)
    adapter = Adapter(
        redis_reader=redis_reader,
        pg_writer=pg_writer,
        validator=None,
        router=router,
    )
    loop = EventDrivenLoop(router=router, idle_timeout=settings.idle_timeout_seconds)
    consumer = IngestionConsumer(
        queue=loop.queue,
        router=router,
        redis_reader=redis_reader,
    )
    producer = IngestionProducer(loop=loop, redis_writer=redis_writer)

    app.state.pg_pool = pg_pool
    app.state.redis_client = redis_client
    app.state.redis_reader = redis_reader
    app.state.adapter = adapter
    app.state.loop = loop
    app.state.consumer = consumer
    app.state.producer = producer

    asyncio.create_task(loop.run())
    asyncio.create_task(consumer.consume())
    asyncio.create_task(loop.start(consumer=consumer, adapter=adapter))
    log_info("startup", "service initialized")


@app.on_event("shutdown")
async def _shutdown() -> None:
    log_info("shutdown", "shutting down service")
    try:
        await close_postgres_pool(app.state.pg_pool)
        await close_redis_client(app.state.redis_client)
    except Exception as exc:
        log_error("shutdown", "shutdown error", error=str(exc))
        raise


@app.post("/ingest")
async def ingest(raw: Dict[str, Any] = Body(...)) -> Dict[str, str]:
    standardized = adapt(raw)
    log_ingestion("ingest request", symbol=standardized.get("symbol"), type=standardized.get("type"))
    await app.state.producer.produce(standardized)
    return {"status": "queued"}
