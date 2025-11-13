from __future__ import annotations
import json
import logging
from typing import Any, Optional
import redis

from app.core.db import settings

log = logging.getLogger(__name__)

redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)

def set_json(key: str, value: Any, ttl_seconds: int) -> None:
    redis_client.set(key, json.dumps(value, default=str), ex=ttl_seconds)

def get_json(key: str) -> Optional[Any]:
    raw = redis_client.get(key)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except Exception:
        log.warning("Failed to decode JSON from cache key=%s", key)
        return None

def delete(key: str) -> None:
    redis_client.delete(key)

def sadd(key: str, *members: str) -> int:
    if members:
        return redis_client.sadd(key, *members)
    return 0

def srem(key: str, *members: str) -> None:
    if members:
        redis_client.srem(key, *members)

def smembers(key: str) -> set[str]:
    return set(m or "" for m in redis_client.smembers(key))

def expire(key: str, seconds: int) -> None:
    redis_client.expire(key, seconds)
