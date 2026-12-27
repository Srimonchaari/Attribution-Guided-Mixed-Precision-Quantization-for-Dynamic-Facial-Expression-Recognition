"""Visuals shared by the thesis presentations: model, heatmaps, plan, steps."""

import math
from collections.abc import Callable
from datetime import date, timedelta

from thesis.slides import svg

SIZE = 20  # 15 point text in SVG pixels
Palette = dict[str, str]


def _defs(p: Palette) -> str:
    """Return the soft red gradient used for solid blocks."""
    return (
        '<defs><linearGradient id="redsoft" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{p["accent-light"]}"/>'
        f'<stop offset="1" stop-color="{p["accent"]}"/></linearGradient></defs>'
    )


def layers_visual(p: Palette) -> str:
    """Draw a full precision model and its quantized version."""
    parts = [_defs(p)]
    for i in range(8):
        parts.append(svg.rect(i * 28, 4, 21, 62, "url(#redsoft)", rx=4))
        parts.append(
            svg.rect(330 + i * 28, 34, 21, 32, "#ffffff", rx=4, stroke=p["accent"])
        )
    parts.append(svg.text(280, 26, "quantize", p["muted"], anchor="middle"))
    parts.append(svg.arrow(236, 324, 40, p["muted"]))
    parts.append(svg.text(0, 92, "Full precision", p["ink"]))
    parts.append(svg.text(330, 92, "Quantized", p["ink"]))
    return svg.wrap(560, 100, "".join(parts), SIZE)


def _heat(p: Palette, blobs: list[tuple], x0: float) -> str:
    """Return a 5 by 5 grid whose cells follow a few soft blobs."""
    cells = []
    for r in range(5):
        for c in range(5):
            v = sum(
                a * math.exp(-((c - cx) ** 2 + (r - cy) ** 2) / (2 * s * s))
                for cx, cy, a, s in blobs
            )
            cells.append(
                svg.rect(
                    x0 + c * 21,
                    r * 21,
                    19,
                    19,
                    p["accent"],
                    rx=4,
                    opacity=0.1 + 0.85 * min(1.0, v),
                )
            )
    return "".join(cells)


def heatmap_visual(p: Palette) -> str:
    """Draw an attribution map before and after quantization."""
    before = [(1, 1.2, 0.9, 0.8), (3, 1.2, 0.9, 0.8), (2, 3.5, 1.0, 1.0)]
    after = [
        (1, 1.2, 0.35, 0.8),
        (3, 1.2, 0.35, 0.8),
        (2, 3, 0.6, 1.0),
        (0.3, 3.2, 0.6, 0.8),
    ]
    parts = [_heat(p, before, 0), svg.arrow(118, 196, 50, p["muted"])]
    parts.append(svg.text(157, 34, "quantize", p["muted"], anchor="middle"))
    parts.append(_heat(p, after, 222))
    parts.append(svg.text(0, 128, "Full precision", p["ink"]))
    parts.append(svg.text(222, 128, "Quantized", p["ink"]))
    return svg.wrap(330, 136, "".join(parts), SIZE)


def gantt(
    p: Palette,
    rows: list[tuple],
    start: date,
    weeks: int,
    thesis_week: int,
) -> str:
    """Draw the work plan: one bar per phase, month axis and three key dates."""
    left, plot_w, top, row_h = 380, 780, 46, 58
    wk = plot_w / weeks
    bottom = top + len(rows) * row_h

    def x(week: float) -> float:
        """Return the horizontal position of a week offset."""
        return left + week * wk

    months = [start] + [
        date(2026 + (m > 12), (m - 1) % 12 + 1, 1) for m in range(11, 17)
    ]
    ends = months[1:] + [start + timedelta(days=7 * weeks)]
    parts = []
    for m, e in zip(months, ends, strict=True):
        xa, xb = x((m - start).days / 7), x((e - start).days / 7)
        parts.append(svg.line(xa, 34, xa, bottom, p["rule"]))
        label = "Oct" if m.month == 10 else m.strftime("%B")
        parts.append(svg.text((xa + xb) / 2, 22, label, p["muted"], anchor="middle"))
    parts.append(svg.line(x(weeks), 34, x(weeks), bottom, p["rule"]))
    for i, (label, a, b, kind) in enumerate(rows):
        y = top + i * row_h
        parts.append(svg.text(0, y + 31, label, p["ink"]))
        parts.append(_bar(p, x(a - 1), y + 12, (b - a + 1) * wk, kind))
    parts.extend(_key_dates(p, x, bottom, thesis_week, weeks))
    return svg.wrap(1165, bottom + 80, "".join(parts), SIZE)


def _bar(p: Palette, x: float, y: float, w: float, kind: str) -> str:
    """Return one phase bar."""
    if kind == "light":
        return svg.rect(x, y, w, 24, p["bar-light"], rx=12)
    if kind == "optional":
        bar = svg.rect(x, y, w, 24, "none", rx=12, stroke=p["muted"], dash="5 4")
        return bar
    return svg.rect(x, y, w, 24, p["bar"], rx=12)


def _key_dates(
    p: Palette,
    x: Callable[[float], float],
    bottom: float,
    thesis_week: int,
    weeks: int,
) -> list[str]:
    """Return the start, thesis ready and six month markers."""
    ty, tx = bottom + 40, x(thesis_week)
    return [
        svg.line(tx, 34, tx, bottom + 14, p["accent"], dash="2 3"),
        svg.diamond(x(0), ty - 6, 8, p["ink"]),
        svg.text(x(0) + 16, ty, "Start, 26 Oct", p["ink"]),
        svg.diamond(tx, ty - 6, 8, p["accent"]),
        svg.text(tx - 16, ty, "Thesis ready, 14 Mar", p["ink"], anchor="end"),
        svg.diamond(x(weeks), ty - 6, 8, "none", p["muted"]),
        svg.text(
            x(weeks) - 16,
            ty + 28,
            "Six month limit, 26 Apr",
            p["muted"],
            anchor="end",
        ),
    ]
