"""Draw the pages of the literature review deck as HTML.

The look follows docs/slides/style.css: Times New Roman, white page, hairline
rules, burgundy only on step numbers and marks.
"""

from html import escape

from thesis.slides.literature_review.backup import (
    AT_A_GLANCE,
    FACTS,
    NOT_CHECKED,
    QUESTIONS,
    REFERENCES,
)
from thesis.slides.literature_review.content import (
    ACCESS,
    CHAIN,
    DFEW_COUNTS,
    GRID_HEAD,
    GRID_OURS,
    GRID_ROWS,
    MISSING,
    NAME_LINE,
    OPEN,
    OPEN_ITEMS,
    PLAN,
    SLIDES,
    THREAD,
    TITLE,
    Slide,
)

MAIN_TOTAL = len(SLIDES)
BACKUP_TOTAL = 4
STEPS = 6
MARKS = {2: "&#9679;", 1: "&#9675;", 0: ""}
LABELS = {2: "Thesis in six steps", 9: "What is missing", 10: "Next steps"}

STYLE = """
<style>
.rv .top { display: flex; justify-content: space-between; align-items: center;
  height: 0.3in; }
.prog { font-size: 12pt; letter-spacing: 0.12em; text-transform: uppercase;
  color: var(--muted); display: flex; align-items: center; }
.prog .dots { margin-left: 0.18in; }
.prog .dots span { display: inline-block; width: 0.15in; height: 0.15in;
  border-radius: 50%; border: 1px solid var(--rule); margin-right: 0.07in; }
.prog .dots span.done { background: var(--rule); }
.prog .dots span.on { background: var(--accent); border-color: var(--accent); }
.hl { font-size: 28pt; line-height: 1.15; margin-top: 0.1in; max-width: 11.8in; }
.body { display: grid; grid-template-columns: 7.0in 1fr; column-gap: 0.4in;
  margin-top: 0.22in; align-items: start; }
.fig img { display: block; max-width: 100%; max-height: 3.55in; margin: 0 auto; }
.fig.stack img { max-height: none; width: 100%; margin-bottom: 0.06in; }
.fig.short img { max-height: 2.7in; }
.fig .ev { font-size: 14pt; margin-top: 0.08in; line-height: 1.25; }
.fig .sl { font-size: 11pt; color: var(--muted); margin-top: 0.04in; }
.rw { border-top: 1px solid var(--rule); padding: 0.07in 0 0.08in; }
.rw .k { font-size: 11pt; letter-spacing: 0.1em; text-transform: uppercase;
  color: var(--muted); }
.rw .t { font-size: 22pt; line-height: 1.18; }
.rw.flag .k { color: var(--ink); font-weight: bold; }
.obj2 { position: absolute; left: 0.8in; right: 0.8in; bottom: 0.98in;
  font-size: 14.5pt; font-style: italic; line-height: 1.25;
  border-left: 3px solid var(--accent); padding-left: 0.14in; }
.obj2 .k { font-style: normal; font-size: 10.5pt; letter-spacing: 0.1em;
  text-transform: uppercase; color: var(--accent); font-weight: bold; }
.ttl { font-size: 17pt; color: var(--muted); margin-top: 0.1in; max-width: 11in; }
.big { font-size: 42pt; line-height: 1.12; margin-top: 0.5in; max-width: 11.6in; }
.who { font-size: 17pt; color: var(--muted); margin-top: 0.4in; }
.chain { display: grid; grid-template-columns: repeat(6, 1fr); column-gap: 0.25in;
  margin-top: 0.5in; }
.chain .c { border-top: 1px solid var(--rule); padding-top: 0.1in; }
.chain .n { font-size: 44pt; color: var(--accent); line-height: 1; }
.chain .w { font-size: 24pt; font-weight: bold; margin-top: 0.06in; line-height: 1.15; }
.chain .p { font-size: 15pt; color: var(--muted); margin-top: 0.06in; }
.thread { font-size: 26pt; font-style: italic; margin-top: 0.8in; }
.chart { margin-top: 0.05in; }
.cr { display: grid; grid-template-columns: 1.1in 1fr 0.8in; align-items: center;
  font-size: 16pt; padding: 0.045in 0; }
.cr .tr { background: transparent; height: 0.22in; }
.cr .bar { height: 0.22in; background: #B8B8BD; }
.cr .bar.hot { background: var(--accent); }
.cr .cv { text-align: right; color: var(--muted); font-size: 14pt; }
.cr.hotrow .cl, .cr.hotrow .cv { color: var(--accent); font-weight: bold; }
.grid6 { display: grid; grid-template-columns: 2.3in repeat(6, 1fr); margin-top: 0.12in;
  font-size: 17pt; }
.grid6 > div { border-bottom: 1px solid var(--rule); padding: 0.04in 0.08in; }
.grid6 .h { font-size: 10.5pt; letter-spacing: 0.08em; text-transform: uppercase;
  color: var(--muted); text-align: center; }
.grid6 .h:first-child { text-align: left; }
.grid6 .m { text-align: center; font-size: 19pt; color: var(--accent); }
.grid6 .mine { font-weight: bold; border-top: 2px solid var(--accent); }
.plan { display: grid; grid-template-columns: 6.6in 1fr; column-gap: 0.6in;
  margin-top: 0.3in; }
.plan .k { font-size: 11pt; letter-spacing: 0.1em; text-transform: uppercase;
  color: var(--muted); margin-bottom: 0.08in; }
.plan .it { border-top: 1px solid var(--rule); padding: 0.09in 0; font-size: 21pt;
  line-height: 1.2; }
.plan .it b { color: var(--accent); margin-right: 0.12in; }
.bk { margin-top: 0.1in; font-size: 13.5pt; }
.bk table { border-collapse: collapse; width: 100%; }
.bk th { text-align: left; font-size: 10.5pt; letter-spacing: 0.08em;
  text-transform: uppercase; color: var(--muted); font-weight: normal;
  border-bottom: 1px solid var(--rule); padding: 0.04in 0.1in 0.04in 0; }
.bk td { border-bottom: 1px solid var(--rule); padding: 0.05in 0.1in 0.05in 0;
  vertical-align: top; line-height: 1.2; }
.bk td.n { font-weight: bold; white-space: nowrap; }
.qa { font-size: 13.5pt; }
.qa .q { font-weight: bold; margin-top: 0.06in; }
.qa .a { margin-bottom: 0.02in; }
.nc { font-size: 13pt; margin-top: 0.12in; }
.nc div { margin-bottom: 0.03in; }
</style>"""


def foot(left: str, right: str) -> str:
    """Return the footer: the author line and the page counter."""
    return f'<div class="foot"><span>{left}</span><span>{right}</span></div>'


def gloss(text: str) -> str:
    """Return the grey line that spells out the short forms of a slide."""
    return f'<div class="gloss">{escape(text)}</div>' if text else ""


def strip(slide: Slide) -> str:
    """Return the words of the task description that the slide follows."""
    if not slide.objective:
        return ""
    label = "Task description"
    if slide.number == 1:
        label = "Research question, quoted from the task description"
    quote = escape(slide.objective).replace(" ... ", " &hellip; ")
    return f'<div class="obj2"><div class="k">{label}</div>&ldquo;{quote}&rdquo;</div>'


def tail(slide: Slide) -> str:
    """Return the objective strip, the grey glossary line and the footer."""
    page = f"{slide.number} / {MAIN_TOTAL}"
    return f"{strip(slide)}{gloss(slide.gloss)}{foot(NAME_LINE, page)}"


def progress(step: int | None, number: int) -> str:
    """Return the step marker: the text and six dots, the current one filled."""
    if step is None:
        return f'<div class="prog">{LABELS.get(number, "")}</div>'
    dots = "".join(
        f'<span class="{"on" if i == step else "done" if i < step else ""}"></span>'
        for i in range(1, STEPS + 1)
    )
    return (
        f'<div class="prog">Step {step} of {STEPS}<div class="dots">{dots}</div></div>'
    )


def head(slide: Slide) -> str:
    """Return the top marker and the headline of a main slide."""
    counter = f'<div class="prog">{slide.number} / {MAIN_TOTAL}</div>'
    marker = progress(slide.step, slide.number)
    title = f'<h1 class="hl">{escape(slide.headline)}</h1>'
    return f'<div class="top">{marker}{counter}</div>{title}'


def rows_html(slide: Slide) -> str:
    """Return the short rows of a slide."""
    rows = []
    for row in slide.rows:
        flag = " flag" if row.label in (OPEN, MISSING, ACCESS) else ""
        rows.append(
            f'<div class="rw{flag}"><div class="k">{escape(row.label)}</div>'
            f'<div class="t">{escape(row.text)}</div></div>'
        )
    return "".join(rows)


def figure_html(slide: Slide) -> str:
    """Return the figure (or stacked figure rows), the evidence and the source."""
    names = slide.figure.split("|")
    images = "".join(f'<img src="figures/{name}">' for name in names)
    lines = "".join(
        f'<div class="ev">{escape(line)}</div>' for line in slide.evidence.split("||")
    )
    stack = " stack" if len(names) > 1 else ""
    stack += " short" if "||" in slide.evidence else ""
    source = f'<div class="sl">{escape(slide.source)}</div>'
    return f'<div class="fig{stack}">{images}{lines}{source}</div>'


def bar_row(name: str, count: int, top: int) -> str:
    """Return one bar of the DFEW chart. The rare class is drawn in burgundy."""
    hot = name == "Disgust"
    return (
        f'<div class="cr{" hotrow" if hot else ""}"><div class="cl">{name}</div>'
        f'<div class="tr"><div class="bar{" hot" if hot else ""}" '
        f'style="width:{count / top * 100:.1f}%"></div></div>'
        f'<div class="cv">{count:,}</div></div>'
    )


def chart_html(slide: Slide) -> str:
    """Return the bar chart of the DFEW clip counts and the source line."""
    top = DFEW_COUNTS[0][1]
    bars = "".join(bar_row(name, count, top) for name, count in DFEW_COUNTS)
    caption = f'<div class="ev">{escape(slide.evidence)}</div>'
    source = f'<div class="sl">{escape(slide.source)}</div>'
    return f'<div class="fig"><div class="chart">{bars}</div>{caption}{source}</div>'


def main_page(slide: Slide) -> str:
    """Return one paper slide, or the DFEW chart slide."""
    left = chart_html(slide) if slide.kind == "chart" else figure_html(slide)
    return (
        f'<section class="page rv">{head(slide)}'
        f'<div class="body">{left}<div>{rows_html(slide)}</div></div>'
        f"{tail(slide)}</section>"
    )


def title_page(slide: Slide) -> str:
    """Return slide 1: the thread question, the research question and the author."""
    return (
        '<section class="page rv"><div class="eyebrow" style="margin-top:0.5in">'
        "Master thesis, literature review</div>"
        f'<div class="ttl">{escape(TITLE)}</div>'
        f'<h1 class="big">{escape(slide.headline)}</h1>'
        f'<div class="who">Srimonchaari Padmanabhan Babu. 23 November 2026.</div>'
        f"{tail(slide)}</section>"
    )


def chain_page(slide: Slide) -> str:
    """Return slide 2: the six steps with one paper behind each."""
    cards = "".join(
        f'<div class="c"><div class="n">{i}</div><div class="w">{escape(name)}</div>'
        f'<div class="p">{escape(paper)}</div></div>'
        for i, (name, paper) in enumerate(CHAIN, start=1)
    )
    return (
        f'<section class="page rv">{head(slide)}<div class="chain">{cards}</div>'
        f'<div class="thread">{escape(THREAD)}</div>'
        f"{tail(slide)}</section>"
    )


def grid_page(slide: Slide) -> str:
    """Return slide 9: which paper covers which step."""
    head_cells = "<div class='h'>Paper</div>" + "".join(
        f"<div class='h'>{escape(h)}</div>" for h in GRID_HEAD
    )

    def line(name: str, marks: tuple[int, ...], mine: bool = False) -> str:
        extra = " mine" if mine else ""
        cells = "".join(f'<div class="m{extra}">{MARKS[m]}</div>' for m in marks)
        return f'<div class="{extra.strip()}">{escape(name)}</div>{cells}'

    body = "".join(line(name, marks) for name, marks in GRID_ROWS)
    body += line(GRID_OURS[0], GRID_OURS[1], mine=True)
    return (
        f'<section class="page rv">{head(slide)}'
        f'<div class="grid6">{head_cells}{body}</div>{tail(slide)}</section>'
    )


def plan_page(slide: Slide) -> str:
    """Return slide 10: the plan and the open items."""
    plan = "".join(
        f'<div class="it"><b>{i}</b>{escape(text)}</div>'
        for i, text in enumerate(PLAN, start=1)
    )
    items = "".join(f'<div class="it">{escape(text)}</div>' for text in OPEN_ITEMS)
    return (
        f'<section class="page rv">{head(slide)}<div class="plan">'
        f'<div><div class="k">What we do, in the order of the task '
        f"description</div>{plan}</div>"
        f'<div><div class="k">Open, we need these first</div>{items}</div></div>'
        '<div class="thread" style="margin-top:0.22in;font-size:22pt">'
        f"{escape(THREAD)}</div>"
        f"{tail(slide)}</section>"
    )


def backup_head(title: str, number: int) -> str:
    """Return the title of a backup slide."""
    label = f"Backup {number} of {BACKUP_TOTAL}, not presented"
    top = f'<div class="top"><div class="prog">{label}</div></div>'
    return f'{top}<h1 class="hl">{escape(title)}</h1>'


def table(head_cells: tuple[str, ...], rows: list[tuple[str, ...]]) -> str:
    """Return a small table for the backup slides."""
    heads = "".join(f"<th>{escape(h)}</th>" for h in head_cells)
    body = "".join(
        "<tr>"
        + "".join(
            f'<td class="{"n" if i == 0 else ""}">{escape(c)}</td>'
            for i, c in enumerate(row)
        )
        + "</tr>"
        for row in rows
    )
    return f'<div class="bk"><table><tr>{heads}</tr>{body}</table></div>'


def backup_pages() -> list[str]:
    """Return the four backup slides."""
    glance = table(
        ("Paper", "Main idea", "Data", "Key number", "Limit"),
        [(g.paper, g.idea, g.data, g.number, g.limit) for g in AT_A_GLANCE],
    )
    facts = table(
        ("Claim", "Number", "Paper", "Where"),
        [(f.claim, f.number, f.source, f.where) for f in FACTS],
    )
    qa = "".join(
        f'<div class="q">{escape(q)}</div><div class="a">{escape(a)}</div>'
        for q, a in QUESTIONS
    )
    refs = table(("", "Paper", "DOI or source"), [(n, t, d) for n, t, d in REFERENCES])
    checks = "".join(f"<div>{escape(line)}</div>" for line in NOT_CHECKED)
    bodies = [
        ("Papers at a glance, with the limit of each", glance),
        ("Where each number on the slides comes from", facts),
        (
            "Likely hard questions, with short honest answers",
            f'<div class="qa">{qa}</div>',
        ),
        (
            "References, and what we did not check",
            f'{refs}<div class="nc"><b>Not checked:</b>{checks}</div>',
        ),
    ]
    return [
        f'<section class="page rv">{backup_head(title, i)}{content}'
        f"{foot(NAME_LINE, f'Backup {i} of {BACKUP_TOTAL}')}</section>"
        for i, (title, content) in enumerate(bodies, start=1)
    ]


def main_pages() -> list[str]:
    """Return the ten main slides in order."""
    makers = {
        "title": title_page,
        "chain": chain_page,
        "grid": grid_page,
        "plan": plan_page,
    }
    return [makers.get(slide.kind, main_page)(slide) for slide in SLIDES]


def build_html(css_path: str) -> str:
    """Return the whole deck as one HTML document."""
    pages = "".join(main_pages() + backup_pages())
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        f'<title>Literature review</title><link rel="stylesheet" href="{css_path}">'
        f"{STYLE}</head><body>{pages}</body></html>"
    )
