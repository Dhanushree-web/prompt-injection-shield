"""PDF extraction helpers."""
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Union
import fitz


@dataclass
class ExtractedPage:
    page_number: int
    text: str


@dataclass
class ExtractedDocument:
    filename: str
    pages: list[ExtractedPage]

    @property
    def page_count(self) -> int:
        return len(self.pages)

    @property
    def full_text(self) -> str:
        return "\n\n".join(page.text for page in self.pages)


def extract_pdf(source: Union[bytes, BytesIO, str, Path], filename: str = "document.pdf") -> ExtractedDocument:
    """Extract text with PyMuPDF while returning clear errors for invalid PDFs."""
    try:
        if isinstance(source, (str, Path)):
            pdf_bytes = Path(source).read_bytes()
        elif isinstance(source, BytesIO):
            pdf_bytes = source.getvalue()
        else:
            pdf_bytes = bytes(source)

        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        if doc.needs_pass:
            doc.close()
            raise ValueError("The PDF is password-protected.")

        pages = [
            ExtractedPage(page_number=index + 1, text=page.get_text("text").strip())
            for index, page in enumerate(doc)
        ]
        doc.close()
        if not pages:
            raise ValueError("The PDF contains no readable pages.")
        if not any(page.text for page in pages):
            raise ValueError("The PDF contains no extractable text.")
        return ExtractedDocument(filename=filename, pages=pages)
    except (ValueError, fitz.FileDataError) as exc:
        raise ValueError(str(exc)) from exc
