from sqlalchemy.orm import Session
from datetime import datetime

from app.models.document import Document


class DocumentService:

    @staticmethod
    def create_document(
        db: Session,
        filename: str,
        chunking_strategy: str
    ) -> Document:

        doc = Document(
            filename=filename,
            chunking_strategy=chunking_strategy, 
        )

        db.add(doc)
        db.commit()
        db.refresh(doc)

        return doc