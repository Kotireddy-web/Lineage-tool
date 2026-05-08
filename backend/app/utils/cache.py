import redis
import json
from app.core.config import settings
from typing import Any, Optional

class CacheService:
    def __init__(self):
        try:
            self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)
        except Exception:
            self.redis = None

    def get(self, key: str) -> Optional[Any]:
        if not self.redis:
            return None
        data = self.redis.get(key)
        return json.loads(data) if data else None

    def set(self, key: str, value: Any, expire: int = 86400): # Default 24h
        if not self.redis:
            return
        self.redis.set(key, json.dumps(value), ex=expire)

    def clear_pattern(self, pattern: str):
        if not self.redis:
            return
        keys = self.redis.keys(pattern)
        if keys:
            self.redis.delete(*keys)

cache_service = CacheService()
