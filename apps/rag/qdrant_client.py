from django.conf import settings
from qdrant_client import QdrantClient
from qdrant_client.http import models as rest

def _client() -> QdrantClient:
    if settings.QDRANT_API_KEY:
        return QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY)
    return QdrantClient(url=settings.QDRANT_URL)

def qdrant_upsert(collection: str, point_id: int, vector, payload: dict):
    c = _client()
    c.upsert(
        collection_name=collection,
        points=[
            rest.PointStruct(id=point_id, vector=vector, payload=payload),
        ],
    )

def qdrant_search(collection: str, vector, limit: int = 5):
    c = _client()
    return c.search(collection_name=collection, query_vector=vector, limit=limit)
