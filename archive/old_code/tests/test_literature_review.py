"""Checks of the literature review deck against the slide plan."""

import re
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path

import pytest

from thesis.slides.literature_review.check import TERM, audit, slide_texts
from thesis.slides.literature_review.content import GRID_OURS, GRID_ROWS, SLIDES
from thesis.slides.literature_review.facts import (
    CONTEXT,
    PAPERS,
    layout_text,
    missing_numbers,
)
from thesis.slides.literature_review.glossary import GLOSSARY, entries_for
from thesis.slides.literature_review.notes import notes_paragraphs
from thesis.slides.literature_review.pages import MAIN_TOTAL, build_html
from thesis.slides.literature_review.script import ANCHORS, CUES, SCRIPT, spoken
from thesis.slides.literature_review.script_doc import script_markdown

ROOT = Path(__file__).resolve().parents[1]
OBJECTIVE = ROOT / "sources" / "Objective" / "Srimonchaari_FETQuantTopic (1).pdf"
PAPERS_DIR = ROOT / "sources" / "Literature Review"
MAX_CHUNK_WORDS = 32
DASHES = "-–—‑−"
PAPER_KINDS = {"paper", "chart"}
MAX_ROW_WORDS = 28
HEADLINE_WORDS = range(8, 15)
# The task description writes "accuracy-efficiency". We write it in plain words.
SUBSTITUTIONS = {"accuracy and efficiency": "accuracyefficiency"}


class TextOnly(HTMLParser):
    """Collect the visible text of an HTML page."""

    def __init__(self) -> None:
        super().__init__()
        self.skip = False
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        self.skip = tag in {"style", "title"}

    def handle_endtag(self, tag: str) -> None:
        self.skip = False

    def handle_data(self, data: str) -> None:
        if not self.skip:
            self.parts.append(data)


def visible_text() -> str:
    """Return the text of the whole deck as the audience sees it."""
    parser = TextOnly()
    parser.feed(build_html("style.css"))
    return " ".join(parser.parts)


def squash(text: str) -> str:
    """Remove spaces and dashes so a line break cannot hide a match."""
    return re.sub(r"[\s\-–—]", "", text)


def test_ten_main_slides_in_order() -> None:
    assert [s.number for s in SLIDES] == list(range(1, MAIN_TOTAL + 1))
    assert MAIN_TOTAL == 10
    assert len(build_html("style.css").split('<section class="page')) - 1 == 10


def test_headline_is_one_short_sentence() -> None:
    for slide in SLIDES:
        assert len(slide.headline.split()) in HEADLINE_WORDS, slide.number


def test_paper_slides_keep_the_word_budget() -> None:
    for slide in SLIDES:
        if slide.kind in PAPER_KINDS:
            words = sum(len(row.text.split()) for row in slide.rows)
            assert words <= MAX_ROW_WORDS, (slide.number, words)


def test_every_main_slide_names_the_task_description() -> None:
    for slide in SLIDES:
        assert slide.objective, slide.number


def test_no_dash_characters_on_slides_or_in_notes() -> None:
    text = visible_text()
    notes = " ".join(t for n in range(1, 11) for t, _ in notes_paragraphs(n))
    for char in DASHES:
        assert char not in text, repr(char)
        assert char not in notes, repr(char)


def test_the_grid_ends_with_the_thesis_and_uses_known_marks() -> None:
    assert set(GRID_OURS[1]) == {2}
    for _, marks in GRID_ROWS:
        assert len(marks) == len(GRID_OURS[1])
        assert set(marks) <= {0, 1, 2}


@pytest.mark.skipif(
    not OBJECTIVE.exists() or shutil.which("pdftotext") is None,
    reason="task description PDF or pdftotext not available",
)
def test_every_quote_is_in_the_task_description() -> None:
    pdf = subprocess.run(
        ["pdftotext", str(OBJECTIVE), "-"], capture_output=True, text=True, check=True
    ).stdout
    # A page number can sit between two lines of one sentence. Drop it.
    source = squash(re.sub(r"^\s*\d+\s*$", "", pdf, flags=re.MULTILINE))
    for slide in SLIDES:
        for part in slide.objective.split(" ... "):
            for old, new in SUBSTITUTIONS.items():
                part = part.replace(old, new)
            assert squash(part) in source, (slide.number, part)


def test_script_is_about_one_minute_per_slide() -> None:
    assert set(SCRIPT) == {s.number for s in SLIDES} == set(CUES) == set(ANCHORS)
    for number in SCRIPT:
        assert 85 <= len(spoken(number).split()) <= 160, number
    for anchor in ANCHORS.values():
        assert len(anchor.split()) <= 8, anchor


def test_script_is_in_short_chunks_tied_to_the_slide() -> None:
    for slide in SLIDES:
        chunks = SCRIPT[slide.number]
        assert chunks[0].anchor == "headline", slide.number
        assert chunks[-1].anchor == "bridge", slide.number
        anchors = {c.anchor for c in chunks}
        for row in slide.rows:
            assert row.label in anchors, (slide.number, row.label)
        for chunk in chunks:
            assert len(chunk.text.split()) <= MAX_CHUNK_WORDS, chunk
            assert chunk.source, chunk
            assert chunk.text.startswith(chunk.lead)


def test_script_has_no_dashes() -> None:
    text = script_markdown() + " ".join(spoken(n) for n in SCRIPT)
    text = text.replace("- ", "").replace("---", "").replace("\n-", "")
    for char in "\u2013\u2014\u2011\u2212":
        assert char not in text, repr(char)
    for word in re.findall(r"\w+-\w+", " ".join(spoken(n) for n in SCRIPT)):
        raise AssertionError(f"hyphenated word in the script: {word}")


def test_what_is_said_matches_what_is_shown() -> None:
    shown = slide_texts()
    for slide in SLIDES:
        key = " ".join([slide.headline, slide.evidence.replace("||", " ")])
        key += " " + " ".join(row.text for row in slide.rows)
        result = audit(slide.number, spoken(slide.number), shown[slide.number], key)
        problems = {name: sorted(items) for name, items in result.items() if items}
        assert not problems, (slide.number, problems)


@pytest.mark.skipif(
    not PAPERS_DIR.exists() or shutil.which("pdftotext") is None,
    reason="paper PDFs or pdftotext not available",
)
def test_numbers_on_the_slides_are_in_the_papers() -> None:
    for number in PAPERS:
        assert not missing_numbers(number, PAPERS_DIR), number


@pytest.mark.skipif(
    not PAPERS_DIR.exists() or shutil.which("pdftotext") is None,
    reason="paper PDFs or pdftotext not available",
)
def test_key_numbers_stand_in_the_right_table_row() -> None:
    for pdf, pattern, what in CONTEXT:
        text = layout_text(PAPERS_DIR / pdf)
        assert re.search(pattern, text), what


def test_ipad_script_has_every_chunk_and_no_dashes() -> None:
    from html import escape

    from thesis.slides.literature_review.script import SCRIPT
    from thesis.slides.literature_review.script_pdf import script_pdf_html

    html = script_pdf_html()
    for chunks in SCRIPT.values():
        for chunk in chunks:
            assert escape(chunk.text.replace(chunk.lead, "", 1)) in html
    assert "—" not in html and "–" not in html


def test_every_short_form_said_has_a_full_form_in_the_box() -> None:
    names_only = {"Chefer", "Kerkouri", "Rabbi", "ImageNet", "Ours"}
    for number in SCRIPT:
        covered = " ".join(e.name + " " + e.pattern for e in entries_for(number))
        for term in {m for m in TERM.findall(spoken(number))}:
            assert term in covered or term in names_only, (number, term)


def test_glossary_entries_are_complete() -> None:
    for entry in GLOSSARY:
        assert entry.name and entry.full and entry.plain, entry


def test_ipad_script_is_ten_pages_with_full_forms() -> None:
    from thesis.slides.literature_review.script_pdf import script_pdf_html

    html = script_pdf_html()
    assert html.count('<section class="pg">') == 10
    assert "Weighted Average Recall" in html
    assert "Unweighted Average Recall" in html
