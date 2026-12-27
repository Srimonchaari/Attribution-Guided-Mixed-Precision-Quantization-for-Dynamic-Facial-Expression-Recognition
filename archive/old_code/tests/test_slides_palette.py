from pathlib import Path

from thesis.slides.palette import load_palette

STYLE = Path(__file__).resolve().parents[1] / "docs" / "slides" / "style.css"


def test_palette_has_core_colours() -> None:
    palette = load_palette(STYLE)
    assert palette["accent"].startswith("#")
    assert {"dark", "bar", "bar-light", "tint", "haze"} <= set(palette)
