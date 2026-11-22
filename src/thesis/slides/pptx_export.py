"""Turn the deck PDF into a PowerPoint file with speaker notes."""

import subprocess
from collections.abc import Callable
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt

SLIDE_WIDTH_IN = 13.333
SLIDE_HEIGHT_IN = 7.5
DPI = 150
NOTES_FONT_PT = 20


def pdf_to_pngs(pdf_path: Path, out_dir: Path) -> list[Path]:
    """Render each PDF page to a PNG with pdftoppm and return the sorted paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["pdftoppm", "-r", str(DPI), "-png", str(pdf_path), str(out_dir / "slide")],
        check=True,
    )
    return sorted(out_dir.glob("slide-*.png"))


def write_notes(frame, lines: list[tuple[str, bool]]) -> None:
    """Write the note lines in a large font. Headings are bold."""
    frame.clear()
    for index, (text, is_heading) in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        run = paragraph.add_run()
        run.text = text
        run.font.size = Pt(NOTES_FONT_PT)
        run.font.bold = is_heading


def build_pptx(
    pages: list[Path],
    pptx_path: Path,
    notes_for: Callable[[int], list[tuple[str, bool]]],
    total: int,
) -> None:
    """Write one full slide picture per page and add the notes of that slide."""
    if len(pages) != total:
        raise ValueError(f"{len(pages)} pages but {total} note entries")
    deck = Presentation()
    deck.slide_width = Inches(SLIDE_WIDTH_IN)
    deck.slide_height = Inches(SLIDE_HEIGHT_IN)
    blank = deck.slide_layouts[6]
    for number, page in enumerate(pages, start=1):
        slide = deck.slides.add_slide(blank)
        slide.shapes.add_picture(
            str(page), Inches(0), Inches(0), deck.slide_width, deck.slide_height
        )
        frame = slide.notes_slide.notes_text_frame
        if frame is None:
            raise ValueError(f"Slide {number} has no notes text frame")
        write_notes(frame, notes_for(number))
    deck.save(str(pptx_path))
