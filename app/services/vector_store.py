from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import (
    PointStruct,
    Distance,
    VectorParams,
    Filter,
    FieldCondition,
    MatchValue
)

from app.core.config import settings


class VectorStoreService:

    client = QdrantClient(
        host=settings.QDRANT_HOST,
        port=settings.QDRANT_PORT
    )

    @classmethod
    def create_collection(cls) -> None:

        if not cls.client.collection_exists(
            settings.QDRANT_COLLECTION
        ):
            cls.client.create_collection(
                collection_name=settings.QDRANT_COLLECTION,
                vectors_config=VectorParams(
                    size=768,
                    distance=Distance.COSINE
                )
            )

    @classmethod
    def store_chunk(
        cls,
        document_id: int,
        filename: str,
        chunk_text: str,
        embedding: list[float]
    ) -> None:

        cls.client.upsert(
            collection_name=settings.QDRANT_COLLECTION,
            points=[
                PointStruct(
                    id=str(uuid4()),
                    vector=embedding,
                    payload={
                        "document_id": document_id,
                        "filename": filename,
                        "text": chunk_text
                    }
                )
            ]
        )

    @classmethod
    def search(
        cls,
        document_id: int,
        embedding: list[float],
        limit: int = 5
    ) -> list[str]:

        results = cls.client.query_points(
            collection_name=settings.QDRANT_COLLECTION,
            query=embedding,
            query_filter=Filter(
                must=[
                    FieldCondition(
                        key="document_id",
                        match=MatchValue(
                            value=document_id
                        )
                    )
                ]
            ),
            limit=limit
        ).points

        return [
            point.payload["text"]
            for point in results
        ]