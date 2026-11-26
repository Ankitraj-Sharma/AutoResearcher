import logging
from typing import List, Dict
from pypdf import PdfReader
from io import BytesIO

logger = logging.getLogger(__name__)

class PDFExtractorTool:
    @staticmethod
    def extract_from_path(file_path: str, max_pages: int = 25) -> str:
        """Extract text from a local PDF file path."""
        try:
            reader = PdfReader(file_path)
            pages_text = []
            total_pages = min(len(reader.pages), max_pages)
            for i in range(total_pages):
                page = reader.pages[i]
                text = page.extract_text() or ""
                if text.strip():
                    pages_text.append(f"--- Page {i+1} ---\n{text.strip()}")
            return "\n\n".join(pages_text)
        except Exception as e:
            logger.error(f"Error reading PDF from path {file_path}: {e}")
            return ""

    @staticmethod
    def extract_from_bytes(file_bytes: bytes, filename: str = "Uploaded_Document.pdf", max_pages: int = 25) -> str:
        """Extract text from PDF byte stream (e.g. from Streamlit file uploader)."""
        try:
            stream = BytesIO(file_bytes)
            reader = PdfReader(stream)
            pages_text = []
            total_pages = min(len(reader.pages), max_pages)
            for i in range(total_pages):
                page = reader.pages[i]
                text = page.extract_text() or ""
                if text.strip():
                    pages_text.append(f"--- Page {i+1} ---\n{text.strip()}")
            return "\n\n".join(pages_text)
        except Exception as e:
            logger.error(f"Error reading PDF {filename}: {e}")
            return ""
