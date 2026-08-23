import io
import re
from typing import Union
from pypdf import PdfReader


class ResumeParserService:
    """Service to extract and clean raw text from PDF and TXT documents."""

    @staticmethod
    def clean_text(text: str) -> str:
        """Cleans extracted text by normalizing whitespaces and non-printable characters."""
        if not text:
            return ""
        
        # Replace multiple horizontal spaces/tabs with a single space
        text = re.sub(r"[ \t]+", " ", text)
        
        # Replace 3 or more newlines with double newlines
        text = re.sub(r"\n\s*\n\s*\n+", "\n\n", text)
        
        # Strip leading/trailing whitespaces
        return text.strip()

    @classmethod
    def extract_from_pdf(cls, file_source: Union[str, bytes, io.BytesIO]) -> str:
        """Extracts text content from a PDF file path or bytes buffer."""
        try:
            if isinstance(file_source, (bytes, bytearray)):
                stream = io.BytesIO(file_source)
            elif isinstance(file_source, io.BytesIO):
                stream = file_source
            else:
                stream = open(file_source, "rb")

            reader = PdfReader(stream)
            extracted_pages = []

            for page_idx, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    extracted_pages.append(page_text)

            if not isinstance(file_source, (bytes, bytearray, io.BytesIO)):
                stream.close()

            full_text = "\n".join(extracted_pages)
            return cls.clean_text(full_text)
        except Exception as e:
            raise ValueError(f"Failed to parse PDF file: {str(e)}")

    @classmethod
    def extract_from_txt(cls, file_source: Union[str, bytes, io.BytesIO]) -> str:
        """Extracts text content from a plain text file path or bytes buffer."""
        try:
            if isinstance(file_source, (bytes, bytearray)):
                raw_bytes = file_source
            elif isinstance(file_source, io.BytesIO):
                raw_bytes = file_source.getvalue()
            else:
                with open(file_source, "rb") as f:
                    raw_bytes = f.read()

            # Try UTF-8 first, fallback to Latin-1
            try:
                text = raw_bytes.decode("utf-8")
            except UnicodeDecodeError:
                text = raw_bytes.decode("latin-1", errors="ignore")

            return cls.clean_text(text)
        except Exception as e:
            raise ValueError(f"Failed to parse TXT file: {str(e)}")

    @classmethod
    def parse_file(cls, filename: str, content: bytes) -> str:
        """Determines file type and delegates to the appropriate extractor."""
        lower_name = filename.lower()
        if lower_name.endswith(".pdf"):
            return cls.extract_from_pdf(content)
        elif lower_name.endswith(".txt"):
            return cls.extract_from_txt(content)
        else:
            # Attempt plain text parse as fallback
            return cls.extract_from_txt(content)


parser_service = ResumeParserService()
