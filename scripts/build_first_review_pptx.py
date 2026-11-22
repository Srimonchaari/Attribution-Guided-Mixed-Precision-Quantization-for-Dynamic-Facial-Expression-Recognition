"""Build the literature review PowerPoint. Run: PYTHONPATH=src python3 <this file>.

Run build_literature_deck.py first. It makes the PDF that this script uses.
"""

import tempfile
from pathlib import Path

from thesis.slides.first_review.notes import NOTES, notes_paragraphs
from thesis.slides.pptx_export import build_pptx, pdf_to_pngs

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "docs" / "notes" / "first_seven_papers" / "literature_review.pdf"
PPTX = ROOT / "docs" / "notes" / "first_seven_papers" / "literature_review.pptx"


def build() -> None:
    """Render the PDF pages and write the PPTX with speaker notes."""
    with tempfile.TemporaryDirectory() as tmp:
        build_pptx(pdf_to_pngs(PDF, Path(tmp)), PPTX, notes_paragraphs, len(NOTES))


if __name__ == "__main__":
    build()
