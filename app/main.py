from fastapi import FastAPI

from app.api.ingestion import router as ingestion_router
from app.api.chat import router as chat_router

from app.services.vector_store import VectorStoreService
from app.core.config import settings
from app.core.database import Base, engine

from app.models import document, booking 


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)
VectorStoreService.create_collection()

app.include_router(ingestion_router)
app.include_router(chat_router)


@app.get("/")
def root() -> dict[str, str]:
    return {
        "message": "RAG Backend Running"
    }