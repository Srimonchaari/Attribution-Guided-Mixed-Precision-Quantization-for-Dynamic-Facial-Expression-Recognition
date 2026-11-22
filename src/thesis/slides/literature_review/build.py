"""Build every file of the literature review deck in one run.

Output folder: docs/notes/literature_review_2026-11-23 (local, not in git).
"""

import tempfile
from pathlib import Path

from thesis.slides.figures import build_all as cut_figures
from thesis.slides.literature_review.notes import notes_paragraphs
from thesis.slides.literature_review.pages import (
    BACKUP_TOTAL,
    MAIN_TOTAL,
    build_html,
)
from thesis.slides.literature_review.script_doc import script_markdown
from thesis.slides.literature_review.script_pdf import script_pdf_html
from thesis.slides.pptx_export import build_pptx, pdf_to_pngs
from thesis.slides.render import html_to_pdf

FOLDER = "literature_review_2026-11-23"


def build_all(root: Path) -> Path:
    """Cut the figures, write the HTML, PDF, PPTX and script, return the folder."""
    out = root / "docs" / "notes" / FOLDER
    cut_figures(root / "sources" / "Literature Review", out / "figures")
    html = out / "literature_review.html"
    html.write_text(build_html(str(root / "docs" / "slides" / "style.css")))
    pdf = out / "literature_review.pdf"
    html_to_pdf(html, pdf)
    with tempfile.TemporaryDirectory() as tmp:
        pages = pdf_to_pngs(pdf, Path(tmp))
        total = MAIN_TOTAL + BACKUP_TOTAL
        build_pptx(pages, out / "literature_review.pptx", notes_paragraphs, total)
    (out / "presentation_script.md").write_text(script_markdown())
    script_html = out / "presentation_script_ipad.html"
    script_html.write_text(script_pdf_html())
    html_to_pdf(script_html, out / "presentation_script_ipad.pdf")
    script_html.unlink()
    return out
