"""Build the initial thesis presentation. Run: PYTHONPATH=src python3 <this file>."""

from datetime import date
from pathlib import Path

from thesis.slides import visuals
from thesis.slides.palette import load_palette
from thesis.slides.render import html_to_pdf

SLIDES = Path(__file__).resolve().parents[1] / "docs" / "slides"
NAME = "Srimonchaari Padmanabhan Babu, initial thesis presentation, October 2026"
TITLE = (
    "Attribution Guided Mixed Precision Quantization "
    "for Dynamic Facial Expression Recognition"
)
PLAN_ROWS = [
    ("Setup: model, data, baseline", 1, 4, "main"),
    ("Uniform quantization", 5, 7, "main"),
    ("Component analysis", 8, 11, "main"),
    ("Attribution guided mixed precision", 12, 15, "main"),
    ("Evaluation and comparison", 16, 17, "main"),
    ("Writing and defense", 8, 20, "light"),
    ("Optional research paper", 18, 24, "optional"),
]
STEPS = [
    ("Model", "Start from an established DFER model", "1, 5"),
    ("Quantize", "Uniformly, then one component at a time", "3, 4"),
    ("Measure", "Attribution change versus sensitivity", "7"),
    ("Compare", "Mixed precision versus the baselines", "2, 6"),
]
REFERENCES = [
    (
        "1",
        "DFER CLIP",
        "Zhao and Patras, arXiv 2023",
        "A transformer based DFER model",
        "1",
    ),
    ("2", "HAWQ", "Dong et al., ICCV 2019", "More bits for sensitive layers", "4"),
    (
        "3",
        "Quantization survey",
        "Li et al., IJCNN 2024",
        "Overview of the methods",
        "2",
    ),
    (
        "4",
        "PTQ4ViT",
        "Yuan et al., ECCV 2022",
        "Quantizing transformers after training",
        "2",
    ),
    (
        "5",
        "Pruning and quantization for FER",
        "Sun et al., Converged Netw. 2023",
        "Compresses facial expression models",
        "1",
    ),
    (
        "6",
        "HAWQ V2",
        "Dong et al., NeurIPS 2020",
        "Sensitivity guided choice of precision",
        "4",
    ),
    (
        "7",
        "Grad CAM",
        "Selvaraju et al., ICCV 2017",
        "Highlights the regions behind a prediction",
        "3",
    ),
]
GLOSSARY_1 = (
    "DFER: dynamic facial expression recognition. CPU: central processing unit. "
    "Numbers in brackets refer to the references on page 3."
)
GLOSSARY_3 = (
    "DFER: dynamic facial expression recognition. FER: facial expression recognition. "
    "CLIP: Contrastive Language Image Pre training. PTQ4ViT: Post Training "
    "Quantization for Vision Transformers. Grad CAM: Gradient weighted Class "
    "Activation Mapping. HAWQ: Hessian Aware Quantization. ICCV, ECCV: International "
    "and European Conference on Computer Vision. IJCNN: International Joint Conference "
    "on Neural Networks. NeurIPS: Neural Information Processing Systems."
)


def cite(numbers: str) -> str:
    """Return a superscript citation such as [1] or [2, 3]."""
    return f'<sup class="cite">[{numbers}]</sup>'


def footer(page: int) -> str:
    """Return the footer with the author line and the page number."""
    return f'<div class="foot"><span>{NAME}</span><span>{page} / 3</span></div>'


def page_one(p: dict[str, str]) -> str:
    """Return page one: understanding, question, evaluation and objectives."""
    return f"""
<section class="page">
  <h1 class="long">{TITLE}</h1>
  <div class="hook">Quantization makes a model smaller. Which parts can take it?</div>
  <div class="grid">
    <div class="quad">
      <div class="eyebrow"><b>1</b>Understanding</div>
      <div class="st">DFER models need much computation and memory{cite("1")}.</div>
      {visuals.layers_visual(p)}
      <div class="prob"><b>Problem.</b> Which components are most sensitive? Whether
        attribution changes can show it is not yet investigated.</div>
    </div>
    <div class="quad">
      <div class="eyebrow"><b>2</b>Research question</div>
      <div class="st q">Can quantization induced attribution changes guide the
        selection of higher precision model components to improve the accuracy and
        efficiency trade off in DFER?</div>
      <div class="row">{visuals.heatmap_visual(p)}
        <div class="note">Attribution map{cite("7")}</div></div>
    </div>
    <div class="quad">
      <div class="eyebrow"><b>3</b>Evaluation</div>
      <div class="spec">
        <div class="k">Compared with</div>
        <div>Uniform quantization{cite("2, 3")}<br>
          Sensitivity guided allocation{cite("6")}</div>
        <div class="k">Measured by</div>
        <div>Recall (weighted, unweighted, per class), model size, CPU latency</div>
        <div class="k">Rules</div>
        <div>Comparable precision budget. Components chosen on calibration or
          validation data, not test data.</div>
      </div>
    </div>
    <div class="quad">
      <div class="eyebrow"><b>4</b>Main objectives and limits</div>
      <div class="two">
        <div><div class="sm">Objectives</div><ol>
          <li>Full precision versus uniform</li>
          <li>Quantize each component</li>
          <li>Link attribution to sensitivity</li>
          <li>Build and compare mixed precision</li></ol></div>
        <div><div class="sm">Limits</div><ul>
          <li>One DFER model</li>
          <li>Size, CPU latency</li>
          <li>May not help</li></ul></div>
      </div>
    </div>
  </div>
  <div class="gloss">{GLOSSARY_1}</div>{footer(1)}
</section>"""


def page_two(p: dict[str, str]) -> str:
    """Return page two: the tentative work plan."""
    plan = visuals.gantt(p, PLAN_ROWS, date(2026, 10, 26), 26, 20)
    return f"""
<section class="page">
  <h1>Tentative work plan</h1>
  <div class="sub">Start 26 October 2026. 20 weeks planned inside the
    6 month thesis period.</div>
  <div style="margin-top:0.3in">{plan}</div>
  {footer(2)}
</section>"""


def page_three() -> str:
    """Return page three: how the thesis uses the references, then the list."""
    steps = "".join(
        f'<div class="step"><b>{i}</b><div class="w">{word}</div>'
        f'<div>{helper}</div><div class="r">References [{refs}]</div></div>'
        for i, (word, helper, refs) in enumerate(STEPS, start=1)
    )
    rows = "".join(
        f'<div class="n">[{n}]</div>'
        f'<div><span class="name">{name}</span> <span class="src">{src}</span></div>'
        f'<div>{lesson}</div><div class="u">{step}</div>'
        for n, name, src, lesson, step in REFERENCES
    )
    return f"""
<section class="page">
  <h1>Research background</h1>
  <div class="eyebrow" style="margin-top:0.12in">
    How the thesis uses the references</div>
  <div class="steps">{steps}</div>
  <div class="eyebrow" style="margin-top:0.2in">References</div>
  <div class="reftable">
    <div class="h">No.</div><div class="h">Reference</div>
    <div class="h">What it taught us</div><div class="h">Step</div>{rows}
  </div>
  <div class="gloss">{GLOSSARY_3}</div>{footer(3)}
</section>"""


def build() -> None:
    """Write the HTML deck and print it to a PDF."""
    palette = load_palette(SLIDES / "style.css")
    body = page_one(palette) + page_two(palette) + page_three()
    html = (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        "<title>Initial presentation</title>"
        '<link rel="stylesheet" href="style.css"></head>'
        f"<body>{body}</body></html>"
    )
    target = SLIDES / "initial_presentation.html"
    target.write_text(html)
    html_to_pdf(target, SLIDES / "initial_presentation.pdf")


if __name__ == "__main__":
    build()
