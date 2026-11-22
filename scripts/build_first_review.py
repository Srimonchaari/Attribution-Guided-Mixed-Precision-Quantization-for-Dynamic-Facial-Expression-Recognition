"""Build the literature review deck. Run: PYTHONPATH=src python3 <this file>."""

import re
from pathlib import Path

from thesis.slides.first_review.papers import (
    COVERAGE_HEAD,
    COVERAGE_ROWS,
    COVERAGE_TAKEAWAYS,
    FIGURE_GUIDES,
    GAPS,
    OBJECTIVE,
    PAPERS,
    QUESTION,
    REFERENCES,
    SHORT_ROWS,
    STEPS,
    STILL_OPEN,
    TASK_EVALUATION,
    THEMES,
    THESIS_HOOK,
    TITLE,
    Paper,
)
from thesis.slides.render import html_to_pdf

ROOT = Path(__file__).resolve().parents[1]
CSS = ROOT / "docs" / "slides" / "style.css"
OUT = ROOT / "docs" / "notes" / "first_seven_papers"
NAME = "Srimonchaari Padmanabhan Babu, literature review, 16 November 2026"
TOTAL = 2 + len(PAPERS) + 4
STYLE = """
<style>
.pp { display: grid; grid-template-columns: 5.8in 1fr; column-gap: 0.4in;
  margin-top: 0.12in; align-items: start; }
.pp .spec { grid-template-columns: 1.25in 1fr; font-size: 16pt; }
.pp .spec > div { padding: 0.06in 0; }
.pp .spec .k { text-transform: uppercase; font-size: 11pt; letter-spacing: 0.08em;
  padding-top: 0.06in; }
.pp .spec.big { font-size: 27pt; }
.pp .spec.big > div { padding: 0.14in 0; }
.pp .spec.big .k { font-size: 12pt; padding-top: 0.22in; }
.pp .spec.dense { font-size: 19.5pt; }
.pp .spec.dense > div { padding: 0.05in 0; }
.pp .spec.dense .k { padding-top: 0.1in; }
.pp .spec.tight { font-size: 23pt; }
.pp .spec.tight > div { padding: 0.08in 0; }
.pp .spec.tight .k { padding-top: 0.15in; }
.fig.guided img { max-height: 2.9in; width: auto; max-width: 100%; margin: 0 auto; }
.org { color: #D66E14; font-weight: bold; }
.grn { color: #2E7D32; font-weight: bold; }
.obj { font-size: 25pt; line-height: 1.25; margin-top: 0.15in; max-width: 11.6in; }
.obj .k { font-size: 12pt; letter-spacing: 0.1em; text-transform: uppercase;
  color: var(--accent); font-weight: bold; margin-bottom: 0.04in; }
.src { font-size: 11pt; color: var(--muted); margin-top: 0.04in; }
.lead { font-size: 17pt; margin-top: 0.3in; }
.step.new { background: #F3E6EA; padding: 0.08in 0.12in; }
.step .st { font-size: 13pt; color: var(--muted); margin-top: 0.05in; }
.steps.big .step { font-size: 17pt; }
.steps.big .step .w { font-size: 22pt; }
.steps.big .step .r { font-size: 13pt; margin-top: 0.08in; }
.open { margin-top: 0.08in; font-size: 13pt; color: var(--muted); }
.blue { color: #1F5FA8; font-weight: bold; }
.mar { color: var(--accent); font-weight: bold; }
.read .big { font-size: 24pt; }
.read > div { margin-bottom: 0.02in; }
.read { margin-top: 0.12in; border-left: 4px solid var(--accent);
  padding-left: 0.15in; font-size: 15.5pt; }
.read > div { margin-bottom: 0.05in; }
.fig img { width: 100%; max-height: 4.8in; object-fit: contain; display: block; }
.fig .cap { font-size: 11pt; color: var(--muted); margin-top: 0.05in; }
.cov { display: grid; grid-template-columns: 2.6in repeat(4, 1fr); font-size: 18pt;
  margin-top: 0.1in; }
.cov > div { border-bottom: 1px solid var(--rule); padding: 0.05in 0.08in; }
.cov .h:not(:first-child) { text-align: center; }
.cov .h { font-size: 11pt; letter-spacing: 0.1em; text-transform: uppercase;
  color: var(--muted); }
.cov .n { font-weight: bold; }
.cov .m { text-align: center; font-size: 20pt; }
.cov .m.yes { color: var(--accent); }
.cov .m.part { color: var(--muted); }
.cov .mine { background: #F3E6EA; color: var(--accent); font-weight: bold; }
.take { margin-top: 0.15in; font-size: 17pt; border-left: 4px solid var(--accent);
  padding-left: 0.15in; }
.take > div { margin-bottom: 0.04in; }
.gap { display: grid; grid-template-columns: 0.5in 1fr 1in; font-size: 21pt;
  margin-top: 0.1in; }
.gap > div { border-bottom: 1px solid var(--rule); padding: 0.17in 0.1in 0.17in 0; }
.gap .g { font-size: 21pt; }
.gap .ev { font-size: 14pt; color: var(--muted); margin-top: 0.03in; }
.gap .n { color: var(--accent); font-weight: bold; }
.gap .r { color: var(--accent); font-weight: bold; font-size: 15pt; }
.note2 { font-size: 16pt; color: var(--muted); margin-top: 0.15in; }
</style>"""


def footer(page: int) -> str:
    """Return the footer with the author line and the page number."""
    return f'<div class="foot"><span>{NAME}</span><span>{page} / {TOTAL}</span></div>'


def gloss(text: str) -> str:
    """Return the grey line that spells out the short forms of a page."""
    return f'<div class="gloss">{text}</div>'


def title_page() -> str:
    """Return page one: the title, the research question and the author."""
    return f"""
<section class="page">
  <div class="eyebrow" style="margin-top:0.5in">Master thesis</div>
  <h1 style="font-size:44pt">Literature review</h1>
  <div class="sub" style="font-size:18pt">{TITLE}</div>
  <div class="obj" style="margin-top:0.45in"><div class="k">Research question</div>
    {QUESTION}</div>
  <div class="src">Quoted from the task description.</div>
  <div class="sub" style="margin-top:0.6in">Srimonchaari Padmanabhan Babu.
    16 November 2026.</div>
  {
        gloss(
            "DFER: Dynamic Facial Expression Recognition. It aims to recognize "
            "human emotions from video sequences. Quantization: a compression "
            "technique that reduces numerical precision to decrease model size "
            "and potentially improve inference efficiency. Attribution methods, "
            "such as Grad-CAM, provide visual explanations highlighting image "
            "regions that contribute to model predictions. All three: task "
            "description."
        )
    }{footer(1)}
</section>"""


def map_page() -> str:
    """Return page two: the objective and the four blocks the papers cover."""
    cards = "".join(
        f'<div class="step{" new" if theme == "Attribution" else ""}">'
        f'<b>{i}</b><div class="w">{theme}</div><div>{what}</div>'
        f'<div class="r">Papers {refs}</div><div class="st">{step}</div></div>'
        for i, (theme, what, refs, step) in enumerate(THEMES, start=1)
    )
    return f"""
<section class="page">
  <h1>Objective and plan</h1>
  <div class="obj"><div class="k">Objective</div>{OBJECTIVE}</div>
  <div class="src">Source: the task description.</div>
  <div class="lead">The seven papers cited in the task description cover four
    topics:</div>
  <div class="steps big" style="margin-top:0.12in">{cards}</div>
  <div class="note2" style="margin-top:0.3in">Then: how the papers compare, the
    gaps, and how the thesis follows the task description.</div>
  {
        gloss(
            "DFER: Dynamic Facial Expression Recognition. Mixed precision: "
            "higher precision is allocated to selected layers or components "
            "(task description). Attribution: visual explanations, for "
            "example Grad-CAM. The thesis steps are on slide 12."
        )
    }{footer(2)}
</section>"""


def side_figure(paper: Paper) -> str:
    """Return the right side of a paper slide: the paper figure and a guide."""
    ending, lines = FIGURE_GUIDES.get(paper["num"], ("Figure from the paper.", []))
    guide = "".join(f"<div>{line}</div>" for line in lines)
    return (
        f'<div class="fig guided"><img src="{paper["figure"]}">'
        f'<div class="cap">{paper["source"]}. {ending}</div>'
        f'<div class="read">{guide}</div></div>'
    )


def paper_page(paper: Paper, page: int) -> str:
    """Return one paper slide: the short rows and the figure with its guide."""
    rows = SHORT_ROWS[paper["num"]]
    spec = "".join(f'<div class="k">{k}</div><div>{v}</div>' for k, v in rows)
    chars = sum(len(re.sub(r"<[^>]+>", "", text)) for _, text in rows)
    if chars > 265:
        size = "big dense"
    elif len(rows) >= 3:
        size = "big tight"
    else:
        size = "big"
    return f"""
<section class="page">
  <h1>{paper["name"]} [{paper["num"]}]</h1>
  <div class="hook">{paper["hook"]}</div>
  <div class="pp">
    <div class="spec {size}">{spec}</div>
    {side_figure(paper)}
  </div>
  {gloss(paper["gloss"])}{footer(page)}
</section>"""


MARKS = {"yes": "&#9679;", "part": "&#9675;", "": ""}


def compare_page(page: int) -> str:
    """Return the coverage grid of the seven papers and what it shows."""
    head = "".join(f'<div class="h">{h}</div>' for h in COVERAGE_HEAD)
    body = "".join(
        f'<div class="n">{name}</div>'
        + "".join(f'<div class="m {mark}">{MARKS[mark]}</div>' for mark in marks)
        for name, marks in COVERAGE_ROWS
    )
    mine = (
        '<div class="n mine">My thesis</div>'
        + '<div class="m yes mine">&#9679;</div>' * 4
    )
    takeaways = "".join(f"<div>{line}</div>" for line in COVERAGE_TAKEAWAYS)
    return f"""
<section class="page">
  <h1>How the papers compare</h1>
  <div class="cov">{head}{body}{mine}</div>
  <div class="take">{takeaways}</div>
  {
        gloss(
            "Quantization: reducing numerical precision. Precision per part: "
            "mixed precision. Attribution: visual explanations of regions that "
            "contribute to a prediction. Filled dot: the paper does it. Empty "
            "dot: it only reviews or mentions it. Counted by searching the "
            "full text of each paper."
        )
    }
  {footer(page)}
</section>"""


def gaps_page(page: int) -> str:
    """Return the research gaps, each with its evidence and its papers."""
    rows = "".join(
        f'<div class="n">{i}</div>'
        f'<div><div class="g">{text}</div><div class="ev">{evidence}</div></div>'
        f'<div class="r">{refs}</div>'
        for i, (text, evidence, refs) in enumerate(GAPS, start=1)
    )
    return f"""
<section class="page">
  <h1>Research gaps</h1>
  <div class="gap">{rows}</div>
  <div class="note2">Limited to the seven papers. It is not proof that nobody
    has done it.</div>
  {
        gloss(
            "CNN: Convolutional Neural Network. PTQ: post training "
            "quantization. COCO: the object detection dataset of [6]. FPS: "
            "frames per second, as in Table 1 of [5]. Per class recall: the "
            "recall of each class, as in the task description."
        )
    }{footer(page)}
</section>"""


def thesis_page(page: int) -> str:
    """Return how the thesis follows the task description, in four steps."""
    steps = "".join(
        f'<div class="step"><b>{i}</b><div class="w">{word}</div>'
        f'<div>{text}</div><div class="r">{tag}</div></div>'
        for i, (word, text, tag) in enumerate(STEPS, start=1)
    )
    return f"""
<section class="page">
  <h1>How the thesis follows the task description</h1>
  <div class="hook" style="max-width:11in">{THESIS_HOOK}</div>
  <div class="steps" style="margin-top:0.2in; font-size:15pt">{steps}</div>
  <div class="note2" style="margin-top:0.25in; font-size:14pt">{TASK_EVALUATION}</div>
  <div class="open">{STILL_OPEN}</div>
  {
        gloss(
            "WAR, UAR: Weighted Average Recall, Unweighted Average Recall. CPU: "
            "central processing unit. The gap numbers refer to slide 11. The "
            "steps are quoted from the method paragraph of the task description."
        )
    }{footer(page)}
</section>"""


def reference_page(page: int) -> str:
    """Return the reference list in the order of the task description."""
    rows = "".join(
        f'<div class="n">[{n}]</div><div>{text}</div><div>{link}</div>'
        for n, text, link in sorted(REFERENCES)
    )
    return f"""
<section class="page">
  <h1>References</h1>
  <div class="reftable" style="grid-template-columns:0.5in 6.6in 1fr">{rows}</div>
  {
        gloss(
            "ICCV, ECCV: International and European Conference on Computer Vision. "
            "IJCNN: International Joint Conference on Neural Networks. NeurIPS: "
            "Neural Information Processing Systems."
        )
    }{footer(page)}
</section>"""


def build() -> None:
    """Write the HTML deck and print it to a PDF in the local notes folder."""
    pages = [title_page(), map_page()]
    pages += [paper_page(p, 3 + i) for i, p in enumerate(PAPERS)]
    first = 3 + len(PAPERS)
    pages += [compare_page(first), gaps_page(first + 1), thesis_page(first + 2)]
    pages.append(reference_page(first + 3))
    html = (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        f'<title>Literature review</title><link rel="stylesheet" href="{CSS}">'
        f"{STYLE}</head><body>{''.join(pages)}</body></html>"
    )
    target = OUT / "literature_review.html"
    target.write_text(html)
    html_to_pdf(target, OUT / "literature_review.pdf")


if __name__ == "__main__":
    build()
