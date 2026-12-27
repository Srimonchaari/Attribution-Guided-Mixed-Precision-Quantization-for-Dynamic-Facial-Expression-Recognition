"""Speaker notes of the literature review deck, for the PPTX notes pane.

The notes hold the script of the slide, one chunk per line, the cue, and the full
forms of the hard words. They are not shown to the audience.
"""

from thesis.slides.literature_review.glossary import entries_for
from thesis.slides.literature_review.script import CUES, SCRIPT


def notes_paragraphs(number: int) -> list[tuple[str, bool]]:
    """Return the notes of a slide as (text, is_heading) lines for the PPTX."""
    lines: list[tuple[str, bool]] = [
        ("SCRIPT, TOP TO BOTTOM, ONE CHUNK PER LINE", True)
    ]
    lines += [(f"{c.anchor.upper()}: {c.text}", False) for c in SCRIPT[number]]
    lines += [("CUE", True), (CUES[number], False)]
    lines.append(("FULL FORMS, DO NOT READ ALOUD", True))
    lines += [(f"{e.name}: {e.full}. {e.plain}", False) for e in entries_for(number)]
    return lines
