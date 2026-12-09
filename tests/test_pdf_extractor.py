from pathlib import Path
import pytest
from modules.pdf_extractor import extract_pdf


BASE = Path(__file__).resolve().parents[1]


def test_extract_sample_pdf():
    result = extract_pdf(BASE / "test_pdfs" / "06_harmless.pdf", "06_harmless.pdf")
    assert result.page_count >= 1
    assert "password" in result.full_text.lower()


def test_reject_corrupted_pdf():
    with pytest.raises(ValueError):
        extract_pdf(b"this is not a pdf", "bad.pdf")
