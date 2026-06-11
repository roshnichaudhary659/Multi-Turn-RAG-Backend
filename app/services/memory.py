import json
import redis
from app.core.config import settings

class MemoryService:

    client = redis.Redis(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        decode_responses=True
    )

    @classmethod
    def get(cls, key: str):
        data = cls.client.get(key)
        return json.loads(data) if data else []

    @classmethod
    def save(cls, key: str, role: str, content: str):
        history = cls.get(key)

        history.append({
            "role": role,
            "content": content
        })

        cls.client.set(key, json.dumps(history))