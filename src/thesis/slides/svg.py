"""Small helpers that return SVG snippets as strings."""

FONT = 'font-family="Times New Roman, Times, serif"'


def wrap(width: int, height: int, body: str, size: float) -> str:
    """Wrap SVG elements in an svg tag that uses the deck font."""
    return (
        f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'xmlns="http://www.w3.org/2000/svg" {FONT} font-size="{size}">{body}</svg>'
    )


def rect(
    x: float,
    y: float,
    w: float,
    h: float,
    fill: str = "none",
    *,
    rx: float = 0,
    stroke: str = "none",
    dash: str = "",
    opacity: float = 1.0,
) -> str:
    """Return a rectangle."""
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'rx="{rx}" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" '
        f'stroke-width="1.5"{dash_attr}/>'
    )


def text(
    x: float,
    y: float,
    content: str,
    fill: str,
    *,
    anchor: str = "start",
    bold: bool = False,
) -> str:
    """Return a text element."""
    weight = ' font-weight="bold"' if bold else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
        f'fill="{fill}"{weight}>{content}</text>'
    )


def line(
    x1: float, y1: float, x2: float, y2: float, stroke: str, *, dash: str = ""
) -> str:
    """Return a straight line."""
    dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="1.5"{dash_attr}/>'
    )


def arrow(x1: float, x2: float, y: float, stroke: str) -> str:
    """Return a horizontal arrow pointing right."""
    d = f"M{x1} {y} H{x2} M{x2 - 9} {y - 7} L{x2} {y} L{x2 - 9} {y + 7}"
    return f'<path d="{d}" stroke="{stroke}" fill="none" stroke-width="2"/>'


def diamond(x: float, y: float, r: float, fill: str, stroke: str = "none") -> str:
    """Return a diamond marker."""
    top, bottom = f"{x:.1f} {y - r:.1f}", f"{x:.1f} {y + r:.1f}"
    d = f"M{top} L{x + r:.1f} {y:.1f} L{bottom} L{x - r:.1f} {y:.1f} Z"
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
