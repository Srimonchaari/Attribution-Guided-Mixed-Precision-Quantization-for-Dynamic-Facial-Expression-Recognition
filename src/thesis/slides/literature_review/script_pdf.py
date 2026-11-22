"""The speaker script as a landscape PDF for a tablet (iPad, 4:3, big letters).

One slide per page, one chunk per block, the first words of each chunk in bold.
The facts for questions come after the reading pages, so the reading pages stay clean.
"""

from html import escape

from thesis.slides.literature_review.backup import QUESTIONS
from thesis.slides.literature_review.content import SLIDES
from thesis.slides.literature_review.notes import NOTES
from thesis.slides.literature_review.script import ANCHORS, CUES, SCRIPT, spoken

PAGE_CSS = """
@page { size: 10in 7.5in; margin: 0.3in 0.45in; }
* { box-sizing: border-box; }
body { margin: 0; font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
  color: #1a1a1a; font-size: 16.5pt; line-height: 1.24; }
.pg { page-break-after: always; }
.pg:last-child { page-break-after: auto; }
.top { display: flex; justify-content: space-between; font-size: 12pt;
  letter-spacing: 0.04em; color: #7a1f2b; }
h1 { font-size: 19pt; line-height: 1.2; margin: 0.06in 0 0.12in 0;
  border-bottom: 2px solid #7a1f2b; padding-bottom: 0.07in; }
.cue { font-size: 13pt; color: #7a1f2b; margin-bottom: 0.07in; }
.c { margin: 0 0 0.07in 0; page-break-inside: avoid; }
.tag { display: inline-block; font-size: 11pt; font-weight: bold; color: #fff;
  background: #7a1f2b; padding: 0 0.07in; border-radius: 3px; margin-right: 0.1in;
  letter-spacing: 0.06em; vertical-align: 3px; }
.src { font-size: 11pt; color: #888; }
b { color: #7a1f2b; }
.ask { font-size: 14pt; line-height: 1.28; }
.ask li { margin-bottom: 0.07in; }
ul, ol { margin: 0.05in 0 0 0; padding-left: 0.3in; }
table { border-collapse: collapse; width: 100%; font-size: 13pt; }
td, th { border-bottom: 1px solid #ccc; padding: 0.04in 0.08in; text-align: left;
  vertical-align: top; }
th { font-size: 12pt; color: #777; letter-spacing: 0.06em; }
.q { font-weight: bold; margin-top: 0.05in; font-size: 13pt; }
.a { font-size: 13pt; }
"""

HOW_TO = (
    "Read it out loud once, slowly, with a timer. About one minute per slide.",
    "Next time, look only at the bold first words. Say the rest in your own words.",
    "At the end, look only at the slide. The headline is your cue.",
    "Do not memorize. The script is a safety net.",
    "Short sentences. Stop at every full stop. Breathe.",
    "Lost your place? Read the headline out loud, then say the bridge line.",
    "It is fine to say: Let me check the slide.",
    "Hard question? Say: The paper says it in this table. Or: That is outside this "
    "paper, our thesis tests it later. Or: I do not know yet, I will check and send "
    "you the answer.",
)

RUN_OUT = (
    "Time is short: say slides 1, 2, 9 and 10 in full. For slides 3 to 8, say only "
    "the headline and the bridge line."
)


def page(inner: str) -> str:
    """Wrap the content of one page."""
    return f'<section class="pg">{inner}</section>'


def top(left: str, right: str) -> str:
    """Return the small line at the top of a page."""
    spans = f"<span>{escape(left)}</span><span>{escape(right)}</span>"
    return f'<div class="top">{spans}</div>'


def chunk_html(anchor: str, text: str, lead: str, source: str) -> str:
    """Return one chunk: tag, words with the first words in bold, tiny source."""
    body = escape(text).replace(escape(lead), f"<b>{escape(lead)}</b>", 1)
    tag = f'<span class="tag">{escape(anchor.upper())}</span>'
    src = f' <span class="src">{escape(source)}</span>'
    return f'<div class="c">{tag}{body}{src}</div>'


def reading_page(number: int, total: int) -> str:
    """Return the reading page of one slide."""
    slide = next(s for s in SLIDES if s.number == number)
    words = len(spoken(number).split())
    chunks = "".join(
        chunk_html(c.anchor, c.text, c.lead, c.source) for c in SCRIPT[number]
    )
    return page(
        top(f"Slide {number} of {total}, {words} words", f"Cue: {CUES[number]}")
        + f"<h1>{escape(slide.headline)}</h1>"
        + chunks
    )


def how_to_page() -> str:
    """Return the first page: how to use the script."""
    items = "".join(f"<li>{escape(line)}</li>" for line in HOW_TO)
    return page(
        top("Literature review, 23 November 2026", "Script for the iPad")
        + f'<h1>How to use this script</h1><ol class="ask">{items}</ol>'
    )


def cheat_page(total: int) -> str:
    """Return the one page cheat sheet."""
    rows = "".join(
        f"<tr><td>{s.number}</td><td>{escape(s.headline)}</td>"
        f"<td><b>{escape(ANCHORS[s.number])}</b></td></tr>"
        for s in SLIDES
    )
    return page(
        top("Cheat sheet", f"{total} slides")
        + "<h1>Headline of each slide, and one thing to remember</h1>"
        + f"<table><tr><th>#</th><th>Headline</th><th>Remember</th></tr>{rows}</table>"
    )


def asked_pages(total: int) -> str:
    """Return the 'if asked' pages: facts with sources, one block per slide."""
    blocks = []
    for slide in SLIDES:
        items = "".join(f"<li>{escape(f)}</li>" for f in NOTES[slide.number])
        blocks.append(
            page(
                top(f"If asked, slide {slide.number} of {total}", "do not read aloud")
                + f"<h1>{escape(slide.headline)}</h1>"
                + f'<ul class="ask">{items}</ul>'
            )
        )
    return "".join(blocks)


def questions_page() -> str:
    """Return the hard questions with short honest answers."""
    qa = "".join(
        f'<div class="q">{escape(q)}</div><div class="a">{escape(a)}</div>'
        for q, a in QUESTIONS
    )
    return page(
        top("Hard questions", "short honest answers")
        + f"<h1>Likely hard questions</h1>{qa}"
        + f'<p class="cue">{escape(RUN_OUT)}</p>'
    )


def script_pdf_html() -> str:
    """Return the whole script as one HTML document for printing to PDF."""
    total = len(SLIDES)
    reading = "".join(reading_page(s.number, total) for s in SLIDES)
    body = (
        how_to_page()
        + cheat_page(total)
        + reading
        + questions_page()
        + asked_pages(total)
    )
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        f"<title>Script, literature review</title><style>{PAGE_CSS}</style></head>"
        f"<body>{body}</body></html>"
    )
