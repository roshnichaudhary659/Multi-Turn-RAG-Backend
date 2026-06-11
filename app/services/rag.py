import httpx
import logging
from datetime import datetime
from sqlalchemy.orm import Session

from app.core.config import settings
from app.services.embeddings import EmbeddingService
from app.services.vector_store import VectorStoreService
from app.services.memory import MemoryService
from app.services.booking_service import BookingService
from app.models.booking import InterviewBooking

logger = logging.getLogger(__name__)


class RAGService:

    @classmethod
    async def answer(
        cls,
        session_id: str,
        document_id: int,
        question: str,
        db: Session
    ) -> str:

        message_lower = question.lower()

        booking_keywords = [
            "book", "interview", "schedule",
            "appointment", "slot", "meeting", "call"
        ]

        if any(k in message_lower for k in booking_keywords):

            logger.info("Booking intent detected")

            try:
                data = await BookingService.extract(question)
            except Exception as e:
                logger.exception("Booking extraction failed")
                return (
                    "Could not extract booking details. "
                    "Please provide name, email, date (YYYY-MM-DD), and time (HH:MM)."
                )

            required_keys = ["name", "email", "date", "time"]
            if not all(k in data for k in required_keys):
                return "Missing booking details. Please provide full information."

            try:
                booking = InterviewBooking(
                    name=data["name"],
                    email=data["email"],
                    interview_date=datetime.strptime(data["date"], "%Y-%m-%d").date(),
                    interview_time=datetime.strptime(data["time"], "%H:%M").time()
                )

                db.add(booking)
                db.commit()
                db.refresh(booking)

                logger.info("Booking stored successfully for %s", booking.email)

                return (
                    "Interview booked successfully!\n\n"
                    f"Name: {booking.name}\n"
                    f"Email: {booking.email}\n"
                    f"Date: {booking.interview_date}\n"
                    f"Time: {booking.interview_time}"
                )

            except Exception as e:
                logger.error("DB error in booking: %s", str(e))
                db.rollback()
                return "Failed to store booking. Please try again."


        logger.info("RAG flow triggered")

        query_embedding = await EmbeddingService.generate_embedding(question)

        chunks = VectorStoreService.search(
            document_id=document_id,
            embedding=query_embedding
        )

        context = "\n\n".join(chunks)

        history = MemoryService.get(f"{session_id}:{document_id}")

        history_text = "\n".join(
            f"{h['role']}: {h['content']}" for h in history
        )

        prompt = f"""
You are a helpful assistant.

Conversation History:
{history_text}

Context:
{context}

User Question:
{question}
"""

        try:
            async with httpx.AsyncClient(timeout=settings.LLM_TIMEOUT) as client:
                response = await client.post(
                    f"{settings.OLLAMA_HOST}/api/generate",
                    json={
                        "model": settings.LLM_MODEL,
                        "prompt": prompt,
                        "stream": False
                    }
                )
                response.raise_for_status()

            answer = response.json()["response"]

        except Exception as e:
            logger.error("LLM request failed: %s", str(e))
            return "LLM service is currently unavailable."


        MemoryService.save(f"{session_id}:{document_id}", "user", question)
        MemoryService.save(f"{session_id}:{document_id}", "assistant", answer)

        return answer