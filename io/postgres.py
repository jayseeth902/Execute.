from __future__ import annotations

from typing import Any, Dict, Iterable, Mapping, Optional

import asyncpg

from service.logging import log_error, log_io


async def create_postgres_pool(dsn: str) -> asyncpg.pool.Pool:
    return await asyncpg.create_pool(dsn=dsn)


async def close_postgres_pool(pool: Optional[asyncpg.pool.Pool]) -> None:
    if pool is None:
        return
    await pool.close()


async def write_message(self, message: Dict[str, Any]) -> None:
    if self._pool is None:
        return

    async with self._pool.acquire() as conn:
        try:
            await conn.execute(
                """
                INSERT INTO normalized_messages
                    (type, symbol, prices, size, bid, ask, exchange_ts, receive_ts)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                """,
                message.get("type"),
                message.get("symbol"),
                message.get("prices"),
                message.get("size"),
                message.get("bid"),
                message.get("ask"),
                message.get("exchange_ts"),
                message.get("receive_ts"),
            )
        except Exception as exc:
            # You can log this, send to Redis, or route to a DLQ
            raise exc


class PostgresWriter:
    def __init__(self, pool: Optional[asyncpg.pool.Pool]) -> None:
        self._pool = pool

    async def write_message(self, message: Mapping[str, Any]) -> None:
        await self.write(message)

    async def write(self, message: Mapping[str, Any]) -> None:
        if self._pool is None:
            return

        async with self._pool.acquire() as conn:
            try:
                await conn.execute(
                    """
                    INSERT INTO normalized_messages
                        (type, symbol, prices, size, bid, ask, exchange_ts, receive_ts)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                    """,
                    message.get("type"),
                    message.get("symbol"),
                    message.get("prices"),
                    message.get("size"),
                    message.get("bid"),
                    message.get("ask"),
                    message.get("exchange_ts"),
                    message.get("receive_ts"),
                )
                log_io("postgres write", symbol=message.get("symbol"), type=message.get("type"))
            except Exception as exc:
                log_error("io", "postgres write failed", error=str(exc))
                raise

    async def write_many(self, messages: Iterable[Mapping[str, Any]]) -> None:
        if self._pool is None:
            return

        async with self._pool.acquire() as conn:
            async with conn.transaction():
                try:
                    await conn.executemany(
                        """
                        INSERT INTO normalized_messages
                            (type, symbol, prices, size, bid, ask, exchange_ts, receive_ts)
                        VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                        """,
                        [
                            (
                                message.get("type"),
                                message.get("symbol"),
                                message.get("prices"),
                                message.get("size"),
                                message.get("bid"),
                                message.get("ask"),
                                message.get("exchange_ts"),
                                message.get("receive_ts"),
                            )
                            for message in messages
                        ],
                    )
                    log_io("postgres write_many")
                except Exception as exc:
                    log_error("io", "postgres write_many failed", error=str(exc))
                    raise
