from typing import List

import httpx

from app.core.config import settings


class EmbeddingService:

    @classmethod
    async def generate_embedding(
        cls,
        text: str
    ) -> List[float]:

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.OLLAMA_HOST}/api/embeddings",
                json={
                    "model": settings.EMBED_MODEL,
                    "prompt": text
                }
            )

        response.raise_for_status()

        data = response.json()

        return data["embedding"]