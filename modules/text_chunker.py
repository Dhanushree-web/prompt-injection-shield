"""Split extracted PDF text into auditable chunks."""
import re
from dataclasses import dataclass


@dataclass
class TextChunk:
    id: str
    page_number: int
    text: str
    index: int


def chunk_pages(pages, max_chars: int = 900, overlap: int = 150) -> list[TextChunk]:
    if max_chars < 200:
        raise ValueError("Chunk size must be at least 200 characters.")
    if overlap >= max_chars:
        raise ValueError("Overlap must be smaller than chunk size.")

    chunks = []
    counter = 1
    for page in pages:
        sentences = re.split(r"(?<=[.!?])\s+", page.text)
        buffer = ""
        for sentence in sentences:
            candidate = f"{buffer} {sentence}".strip()
            if len(candidate) <= max_chars:
                buffer = candidate
                continue
            if buffer:
                chunks.append(TextChunk(f"C{counter:04d}", page.page_number, buffer, len(chunks)))
                counter += 1
                buffer = buffer[-overlap:] + " " + sentence
            else:
                for start in range(0, len(sentence), max_chars - overlap):
                    piece = sentence[start:start + max_chars]
                    chunks.append(TextChunk(f"C{counter:04d}", page.page_number, piece, len(chunks)))
                    counter += 1
                buffer = ""
        if buffer:
            chunks.append(TextChunk(f"C{counter:04d}", page.page_number, buffer, len(chunks)))
            counter += 1
    return chunks
