import json
import redis.asyncio as redis

class RedisService:
    def __init__(self, host: str, port: int, db: int, ttl_seconds: int, max_history: int):
        self.host = host
        self.port = port
        self.db = db
        self.ttl_seconds = ttl_seconds
        self.max_history = max_history
        self.redis = None

    async def connect(self):
        self.redis = redis.Redis(host=self.host, port=self.port, db=self.db, decode_responses=False)

    async def disconnect(self):
        if self.redis:
            await self.redis.close()

    async def store_context(self, session_id: str, context: dict):
        key = f"session:{session_id}:current"
        await self.redis.set(key, json.dumps(context), ex=self.ttl_seconds)

    async def get_context(self, session_id: str) -> dict | None:
        key = f"session:{session_id}:current"
        data = await self.redis.get(key)
        if data:
            return json.loads(data)
        return None

    async def append_history(self, session_id: str, context: dict):
        key = f"session:{session_id}:history"
        await self.redis.rpush(key, json.dumps(context))
        await self.redis.ltrim(key, -self.max_history, -1)
        await self.redis.expire(key, self.ttl_seconds)

    async def get_history(self, session_id: str) -> list[dict]:
        key = f"session:{session_id}:history"
        data = await self.redis.lrange(key, 0, -1)
        return [json.loads(item) for item in data]

    async def store_embeddings(self, session_id: str, data: bytes):
        key = f"session:{session_id}:embeddings"
        await self.redis.set(key, data, ex=self.ttl_seconds)

    async def get_embeddings(self, session_id: str) -> bytes | None:
        key = f"session:{session_id}:embeddings"
        return await self.redis.get(key)

    async def is_connected(self) -> bool:
        if not self.redis:
            return False
        try:
            return await self.redis.ping()
        except Exception:
            return False
