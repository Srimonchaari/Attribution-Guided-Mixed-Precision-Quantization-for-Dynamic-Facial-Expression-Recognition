"""The speaker script as a landscape PDF for a tablet (iPad, 4:3, big letters).

Ten pages, one per slide. The words to say are on the left, one chunk per block,
the first words of each chunk in bold. On the right is a box with the full forms
of the hard words on that slide. The box is not read aloud.
"""

from html import escape

from thesis.slides.literature_review.content import SLIDES
from thesis.slides.literature_review.glossary import entries_for
from thesis.slides.literature_review.script import CUES, SCRIPT, spoken

PAGE_CSS = """
@page { size: 10in 7.5in; margin: 0.3in 0.4in; }
* { box-sizing: border-box; }
body { margin: 0; font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
  color: #1a1a1a; font-size: 15pt; line-height: 1.24; }
.pg { page-break-after: always; }
.pg:last-child { page-break-after: auto; }
.top { display: flex; justify-content: space-between; font-size: 12pt;
  letter-spacing: 0.04em; color: #7a1f2b; }
h1 { font-size: 19pt; line-height: 1.2; margin: 0.06in 0 0.1in 0;
  border-bottom: 2px solid #7a1f2b; padding-bottom: 0.07in; }
.cols { display: flex; gap: 0.25in; align-items: flex-start; }
.say { flex: 1 1 0; }
.words { flex: 0 0 2.75in; border-left: 1px solid #ccc; padding-left: 0.15in;
  font-size: 10.5pt; line-height: 1.22; color: #333; }
.words .h { font-size: 10pt; letter-spacing: 0.06em; color: #777;
  margin-bottom: 0.06in; text-transform: uppercase; }
.words .e { margin-bottom: 0.05in; }
.words .n { font-weight: bold; color: #7a1f2b; }
.c { margin: 0 0 0.07in 0; page-break-inside: avoid; }
.tag { display: inline-block; font-size: 10pt; font-weight: bold; color: #fff;
  background: #7a1f2b; padding: 0 0.06in; border-radius: 3px; margin-right: 0.08in;
  letter-spacing: 0.06em; vertical-align: 2px; }
b { color: #7a1f2b; }
"""


def top(left: str, right: str) -> str:
    """Return the small line at the top of a page."""
    spans = f"<span>{escape(left)}</span><span>{escape(right)}</span>"
    return f'<div class="top">{spans}</div>'


def chunk_html(anchor: str, text: str, lead: str) -> str:
    """Return one chunk: tag, then the words with the first words in bold."""
    body = escape(text).replace(escape(lead), f"<b>{escape(lead)}</b>", 1)
    tag = f'<span class="tag">{escape(anchor.upper())}</span>'
    return f'<div class="c">{tag}{body}</div>'


def words_box(number: int) -> str:
    """Return the box with the full forms of the hard words of one slide."""
    items = "".join(
        f'<div class="e"><span class="n">{escape(e.name)}</span> '
        f"{escape(e.full)}. {escape(e.plain)}</div>"
        for e in entries_for(number)
    )
    head = '<div class="h">Full forms, not read aloud</div>'
    return f'<div class="words">{head}{items}</div>'


def reading_page(number: int, total: int) -> str:
    """Return the page of one slide."""
    slide = next(s for s in SLIDES if s.number == number)
    words = len(spoken(number).split())
    chunks = "".join(chunk_html(c.anchor, c.text, c.lead) for c in SCRIPT[number])
    return (
        '<section class="pg">'
        + top(f"Slide {number} of {total}, {words} words", f"Cue: {CUES[number]}")
        + f"<h1>{escape(slide.headline)}</h1>"
        + f'<div class="cols"><div class="say">{chunks}</div>{words_box(number)}</div>'
        + "</section>"
    )


def script_pdf_html() -> str:
    """Return the whole script as one HTML document for printing to PDF."""
    total = len(SLIDES)
    body = "".join(reading_page(s.number, total) for s in SLIDES)
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        f"<title>Script, literature review</title><style>{PAGE_CSS}</style></head>"
        f"<body>{body}</body></html>"
    )
