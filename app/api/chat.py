from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag import RAGService

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):

    answer = await RAGService.answer(
        session_id=request.session_id,
        document_id=request.document_id,
        question=request.message,
        db=db
    )

    return ChatResponse(
        answer=answer,
        session_id=request.session_id,
        document_id=request.document_id
    )