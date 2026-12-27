"""Build the literature review deck of 23 November 2026.

Run: PYTHONPATH=src python3 scripts/build_literature_review.py
It cuts the figures from the paper PDFs, then writes the PDF, the PowerPoint with
the speaker notes, and the printable script.
"""

from pathlib import Path

from thesis.slides.literature_review.build import build_all

ROOT = Path(__file__).resolve().parents[1]


if __name__ == "__main__":
    print(build_all(ROOT))
