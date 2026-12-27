"""Build one simple JPG with the thesis timeline and on site plan for the employer."""

from datetime import date, timedelta
from pathlib import Path

from thesis.slides import visuals
from thesis.slides.palette import load_palette
from thesis.slides.plan import PLAN_ROWS
from thesis.slides.render import html_to_jpg

ROOT = Path(__file__).resolve().parents[1]
SLIDES = ROOT / "docs" / "slides"
OUT = ROOT / "docs" / "notes" / "initial_presentation"
START = date(2026, 10, 26)
WEEKS = 26
THESIS_WEEK = 20
WIDTH, HEIGHT = 1280, 640
# Rows 0 to 4 of the plan run the model. They need the GPUs in Cottbus.
FIRST_GPU, LAST_GPU = 0, 4


def day(d: date) -> str:
    """Return a date such as '26 Oct'."""
    return f"{day_number(d)} {d:%b}"


def day_number(d: date) -> str:
    """Return the day of the month without a leading zero."""
    return str(d.day)


def week_range(first: int, last: int) -> str:
    """Return the date range of plan weeks first to last, ending on a Friday."""
    begin = START + timedelta(days=7 * (first - 1))
    end = START + timedelta(days=7 * last - 3)
    return f"{day(begin)} to {day(end)}"


def simple_rows() -> list[tuple]:
    """Return three bars: setup, experiments and writing."""
    return [
        ("Setup", PLAN_ROWS[0][1], PLAN_ROWS[0][2], "main"),
        ("Experiments", PLAN_ROWS[1][1], PLAN_ROWS[LAST_GPU][2], "main"),
        ("Writing", PLAN_ROWS[5][1], PLAN_ROWS[5][2], "light"),
    ]


def presence() -> str:
    """Return the short list of where the work happens."""
    gpu_dates = week_range(PLAN_ROWS[FIRST_GPU][1], PLAN_ROWS[LAST_GPU][2])
    return f"""
<div class="cols">
  <div>
    <div class="eyebrow">In Cottbus</div>
    <ul>
      <li>Once a month: I present my progress.</li>
      <li>{gpu_dates}: setup and experiments.
        The GPUs are only there.</li>
    </ul>
  </div>
  <div>
    <div class="eyebrow">From anywhere</div>
    <ul><li>Writing the thesis. No GPU needed.</li></ul>
  </div>
</div>"""


STYLE = """
<style>
.tl { height: 6.65in; }
.tl h1 { font-size: 34pt; }
.tl .sub { font-size: 14pt; }
.plan svg { width: 100%; height: auto; }
.cols { display: grid; grid-template-columns: 1.4fr 1fr; column-gap: 0.5in;
  border-top: 1px solid var(--rule); margin-top: 0.1in; padding-top: 0.12in; }
.cols ul { margin-left: 0.2in; font-size: 17pt; }
.cols li { margin-bottom: 0.07in; }
.gloss { position: absolute; left: 0.8in; right: 0.8in; bottom: 0.2in;
  font-size: 11pt; color: var(--muted); }
</style>"""


def page(palette: dict[str, str]) -> str:
    """Return the full timeline page as HTML."""
    plan = visuals.gantt(palette, simple_rows(), START, WEEKS, THESIS_WEEK)
    return f"""
<section class="page tl">
  <div class="eyebrow">Master thesis</div>
  <h1>My thesis plan</h1>
  <div class="sub">Attribution guided mixed precision quantization for dynamic
    facial expression recognition. Srimonchaari Padmanabhan Babu.</div>
  <div class="plan" style="margin-top:0.15in">{plan}</div>
  {presence()}
  <div class="gloss">GPU: graphics processing unit, the chip that runs the model.
    The days in Cottbus each week are agreed with the company.</div>
</section>"""


def build() -> None:
    """Write the HTML page and save it as a JPG."""
    palette = load_palette(SLIDES / "style.css")
    html = (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        "<title>Thesis timeline</title>"
        f'<link rel="stylesheet" href="{SLIDES / "style.css"}">{STYLE}</head>'
        f"<body>{page(palette)}</body></html>"
    )
    target = OUT / "thesis_timeline.html"
    target.write_text(html)
    html_to_jpg(target, OUT / "thesis_timeline.jpg", WIDTH, HEIGHT)


if __name__ == "__main__":
    build()
