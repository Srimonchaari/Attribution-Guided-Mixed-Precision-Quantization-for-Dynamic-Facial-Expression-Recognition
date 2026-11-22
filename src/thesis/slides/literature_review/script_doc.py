"""Write the printable script of the literature review deck as Markdown."""

from thesis.slides.literature_review.backup import QUESTIONS
from thesis.slides.literature_review.content import SLIDES
from thesis.slides.literature_review.notes import NOTES
from thesis.slides.literature_review.script import ANCHORS, CUES, SCRIPT, spoken

GUIDE = """\
# Script for the literature review, 23 November 2026

## How to use it
1. **Pass 1, tonight, once.** Read the script out loud, slowly, with a timer.
   Each slide is about one minute. The whole talk is about ten minutes.
2. **Pass 2.** Look only at the **bold first words** of each chunk. Say the rest
   in your own words. Your own words are better than the script.
3. **Pass 3.** Look only at the slide. The headline is your cue.
4. **Do not memorize.** Memorizing makes you sound stiff and freezes you when you
   lose a word. The script is a safety net, not a test.

## How this script is built (so it never goes against the slide)
- One chunk is one or two sentences. Each chunk has a tag that says where to
  look: HEADLINE, PICTURE, THEY DID, DATA, WE USE IT, NOT IN PAPER, OPEN,
  EVIDENCE, TASK, BRIDGE. The chunks go from the top of the slide to the bottom.
- Every number and every technical name you say is on the same slide. A test
  checks this for all ten slides.
- Every number on the slides is checked against the paper PDF.
- Facts that are not on the slide are under "If asked". Do not say them
  unless someone asks.
- Every chunk shows its source, in small italic letters.

## While you speak
- Short sentences. Stop at every full stop. Breathe.
- Say the plain word first. Say the paper's word once.
- Point at the picture when the script says "look".
- If you lose your place, read the headline out loud, then say the bridge line.
- It is fine to say: "Let me check the slide."
- If a question is hard, use one of three answers:
  1. "The paper says ... on this table."
  2. "That is outside this paper. Our thesis tests it in step N."
  3. "I do not know yet. I will check and send you the answer."
"""

RECAP = """\
## If you run out of time
Say slides 1, 2, 9 and 10 in full. For slides 3 to 8, read only the headline and the
bridge line.
"""


def chunk_line(anchor: str, text: str, lead: str, source: str) -> str:
    """Return one chunk: the place to look, the words, the first words in bold."""
    body = text.replace(lead, f"**{lead}**", 1)
    return f"`{anchor.upper()}` {body}  \n*Source: {source}*\n"


def slide_block(number: int) -> str:
    """Return the script block of one slide."""
    slide = next(s for s in SLIDES if s.number == number)
    facts = NOTES[number]
    words = len(spoken(number).split())
    asked = "\n".join(f"- {fact}" for fact in facts)
    chunks = "\n".join(
        chunk_line(c.anchor, c.text, c.lead, c.source) for c in SCRIPT[number]
    )
    return (
        f"## Slide {number}. {slide.headline}\n"
        f"**Cue:** {CUES[number]}  \n"
        f"**About one minute, {words} words, {len(SCRIPT[number])} chunks.**\n\n"
        f"{chunks}\n"
        f"**If asked, and only then:**\n{asked}\n"
    )


def cheat_sheet() -> str:
    """Return the one page cheat sheet: headline and memory hook per slide."""
    rows = "\n".join(
        f"| {s.number} | {s.headline} | {ANCHORS[s.number]} |" for s in SLIDES
    )
    return (
        "## One page cheat sheet\n"
        "Print this page. It is all you need next to the slides.\n\n"
        "| # | Headline of the slide | Remember |\n| --- | --- | --- |\n"
        f"{rows}\n"
    )


def questions_block() -> str:
    """Return the hard questions with the short honest answers."""
    items = "\n".join(f"- **{q}** {a}" for q, a in QUESTIONS)
    return f"## Hard questions, short answers\n{items}\n"


def script_markdown() -> str:
    """Return the whole script document."""
    blocks = "\n".join(slide_block(s.number) for s in SLIDES)
    parts = [GUIDE, cheat_sheet(), blocks, RECAP, questions_block()]
    return "\n".join(parts)
