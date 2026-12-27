"""Read the deck colours from the shared stylesheet."""

import re
from pathlib import Path

COLOUR_PATTERN = re.compile(r"--([a-z-]+):\s*(#[0-9A-Fa-f]{6})")


def load_palette(css_path: Path) -> dict[str, str]:
    """Return the colour variables defined in the stylesheet root."""
    return dict(COLOUR_PATTERN.findall(css_path.read_text()))
