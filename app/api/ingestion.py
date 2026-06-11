from pathlib import Path
from typing import Literal

from fastapi import APIRouter
from fastapi import Depends
from fastapi import File
from fastapi import Form
from fastapi import HTTPException
from fastapi import UploadFile

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.document import Document
from app.schemas.document import DocumentResponse
from app.services.chunking import ChunkingService
from app.services.parser import DocumentParser
from app.services.embeddings import EmbeddingService
from app.services.vector_store import VectorStoreService

router = APIRouter(
    prefix="/ingestion",
    tags=["Document Ingestion"]
)

UPLOAD_DIR = "uploads"


@router.post(
    "/upload",
    response_model=DocumentResponse
)
async def upload_document(
    file: UploadFile = File(...),
    chunk_strategy: Literal["recursive", "fixed"] = Form(...),
    db: Session = Depends(get_db)
) -> Document:

    Path(UPLOAD_DIR).mkdir(
        parents=True,
        exist_ok=True
    )

    file_path = f"{UPLOAD_DIR}/{file.filename}"

    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)

    text = DocumentParser.extract_text(file_path)

    if chunk_strategy == "recursive":
        chunks = ChunkingService.recursive_chunking(text)
    else:
        chunks = ChunkingService.fixed_chunking(text)

    document = Document(
        filename=file.filename,
        file_type=file.content_type,
        chunking_strategy=chunk_strategy
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    for chunk in chunks:
        embedding = await EmbeddingService.generate_embedding(
            chunk
        )
        VectorStoreService.store_chunk(
            document_id=document.id,
            filename=document.filename,
            chunk_text=chunk,
            embedding=embedding
        )

    return document