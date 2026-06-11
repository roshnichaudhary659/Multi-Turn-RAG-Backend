from pathlib import Path

import fitz


class DocumentParser:

    @staticmethod
    def extract_text(file_path: str) -> str:
        suffix = Path(file_path).suffix.lower()

        if suffix == ".pdf":
            return DocumentParser._extract_pdf(file_path)

        if suffix == ".txt":
            return DocumentParser._extract_txt(file_path)

        raise ValueError("Unsupported file type")

    @staticmethod
    def _extract_pdf(file_path: str) -> str:
        document = fitz.open(file_path)

        text = ""

        for page in document:
            text += page.get_text()

        return text

    @staticmethod
    def _extract_txt(file_path: str) -> str:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()