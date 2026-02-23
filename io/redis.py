from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
import inspect
import json

import redis.asyncio as redis
from service.logging import log_error, log_io


async def create_redis_client(url: str) -> redis.Redis:
    return redis.from_url(url)


async def close_redis_client(client: Optional[redis.Redis]) -> None:
    if client is None:
        return
    result = client.close()
    if inspect.isawaitable(result):
        await result


class RedisWriter:
    def __init__(self, client: Optional[redis.Redis], ttl_seconds: int) -> None:
        self._client = client
        self._ttl = ttl_seconds

    async def write_latest(self, key: str, value: Dict[str, Any]) -> None:
        if self._client is None:
            return
        payload = json.dumps(value)
        await self._client.set(key, payload, ex=self._ttl)

    async def write(self, stream: str, value: Dict[str, Any]) -> str:
        if self._client is None:
            raise RuntimeError("redis client not initialized")
        payload = json.dumps(value)
        message_id = await self._client.xadd(stream, {"payload": payload})
        log_io("redis stream write", stream=stream, message_id=message_id)
        return message_id

    async def publish(self, channel: str, value: Dict[str, Any]) -> int:
        if self._client is None:
            raise RuntimeError("redis client not initialized")
        payload = json.dumps(value)
        receivers = await self._client.publish(channel, payload)
        log_io("redis publish", channel=channel, receivers=receivers)
        return receivers


class RedisReader:
    def __init__(self, client: Optional[redis.Redis]) -> None:
        self._client = client

    async def read_latest(self, key: str) -> Optional[Dict[str, Any]]:
        if self._client is None:
            return None
        raw = await self._client.get(key)
        if raw is None:
            return None
        return json.loads(raw)

    async def read(self, stream: str, last_id: str, block_ms: int = 1000) -> Optional[Tuple[str, Dict[str, Any]]]:
        if self._client is None:
            return None
        entries = await self._client.xread({stream: last_id}, block=block_ms, count=1)
        if not entries:
            return None
        _, messages = entries[0]
        message_id, fields = messages[0]
        payload = self._decode_payload(fields)
        return message_id, payload

    async def read_batch(
        self,
        stream: str,
        last_id: str,
        count: int = 50,
        block_ms: int = 1000,
    ) -> List[Tuple[str, Dict[str, Any]]]:
        if self._client is None:
            return []
        try:
            entries = await self._client.xread({stream: last_id}, block=block_ms, count=count)
            if not entries:
                return []
            _, messages = entries[0]
            results: List[Tuple[str, Dict[str, Any]]] = []
            for message_id, fields in messages:
                payload = self._decode_payload(fields)
                results.append((message_id, payload))
            return results
        except Exception as exc:
            log_error("io", "redis read failed", error=str(exc))
            raise

    @staticmethod
    def _decode_payload(fields: Dict[str, Any]) -> Dict[str, Any]:
        raw_payload = fields.get("payload")
        if raw_payload is None:
            return {}
        if isinstance(raw_payload, (bytes, bytearray)):
            raw_payload = raw_payload.decode("utf-8")
        return json.loads(raw_payload)
