"""Write the speaker script of the literature review deck as Markdown."""

from thesis.slides.literature_review.content import SLIDES
from thesis.slides.literature_review.glossary import entries_for
from thesis.slides.literature_review.script import CUES, SCRIPT, spoken


def slide_block(number: int) -> str:
    """Return the script block of one slide."""
    slide = next(s for s in SLIDES if s.number == number)
    words = len(spoken(number).split())
    chunks = "\n".join(f"`{c.anchor.upper()}` {c.text}  " for c in SCRIPT[number])
    forms = "\n".join(
        f"- **{e.name}**: {e.full}. {e.plain}" for e in entries_for(number)
    )
    return (
        f"## Slide {number}. {slide.headline}\n"
        f"**Cue:** {CUES[number]}  \n"
        f"**About {words} words.**\n\n"
        f"{chunks}\n\n"
        f"**Full forms, do not read aloud:**\n{forms}\n"
    )


def script_markdown() -> str:
    """Return the whole script document."""
    title = "# Script for the literature review, 23 November 2026\n"
    return "\n".join([title] + [slide_block(s.number) for s in SLIDES])
