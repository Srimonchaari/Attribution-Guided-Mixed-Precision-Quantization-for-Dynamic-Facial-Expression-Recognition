"""Check 6: does the thesis text follow our writing rules and the BTU checklist?

Draft: only the writing rules. Ready (see thesis/checklist.md): also the hand in rules.
"""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEXT = ROOT / "thesis/text"
CHECKLIST = (ROOT / "thesis/checklist.md").read_text()
READY = re.search(r"^Status: ready$", CHECKLIST, re.MULTILINE) is not None
PARTS = [
    "abstract",
    "introduction",
    "background",
    "related_work",
    "method",
    "results",
    "discussion",
    "conclusion",
    "ai_use",
    "declaration",
]
QUESTION = (
    "Can quantization-induced attribution changes guide the selection of "
    "higher-precision model components to improve the accuracy–efficiency trade-off "
    "in Dynamic Facial Expression Recognition?"
)
DEFENSIVE = r"\b(honestly|deliberate|deliberately|not an oversight)\b"
UNFINISHED = r"TODO|FIXME|\?\?|\[citation needed\]"
MOST_WORDS, MOST_BACKGROUND = 30, 0.20  # our own targets, not from BTU

only_ready = pytest.mark.skipif(not READY, reason="status is draft")


def read_parts() -> dict[str, str]:
    """Return the text of every part that is written so far."""
    files = [f for f in sorted(TEXT.glob("*")) if f.suffix in (".tex", ".md")]
    return {f.stem: f.read_text() for f in files}


def plain(text: str) -> str:
    """Remove comments, tables, formulas and commands, keep the sentences."""
    text = re.sub(r"(?<!\\)%.*|<!--.*?-->", "", text)
    blocks = r"\\begin\{(table|tabular|equation|align|figure)\*?\}.*?\\end\{\1\*?\}"
    text = re.sub(blocks, "\n\n", text, flags=re.DOTALL)
    text = re.sub(r"\\(cite\w*|ref|label|begin|end)(\[.*?\])*\{.*?\}", "", text)
    text = re.sub(r"^(#|\||\\(chapter|(sub)*section)).*$", "\n", text, flags=re.M)
    text = re.sub(r"\\\w+\*?(\[.*?\])?|[{}~]", " ", text)
    return text.replace("--", "–")


def same_line(text: str) -> str:
    """Put the text on one line with single spaces."""
    return " ".join(plain(text).split())


def find(pattern: str) -> list[str]:
    """Return every place where a pattern appears, with the name of the part."""
    return [
        f"{part}: {match.group()}"
        for part, text in read_parts().items()
        for match in re.finditer(pattern, text, re.IGNORECASE)
    ]


def test_no_long_dashes() -> None:
    """No long dashes. The short one inside accuracy–efficiency is fine."""
    assert find(r".{0,20}(—|---(?!-)| –|– ).{0,20}") == []


def test_no_defensive_words() -> None:
    """State the limit and move on."""
    assert find(DEFENSIVE) == []


def test_nothing_unfinished() -> None:
    """No open notes in the text. Keep them in the to do list."""
    assert find(UNFINISHED) == []


def test_sentences_are_short() -> None:
    """No sentence is longer than 30 words. The research question is allowed."""
    long = []
    for part, text in read_parts().items():
        if part == "declaration":  # the words of BTU
            continue
        for paragraph in re.split(r"\n\s*\n", plain(text)):
            for sentence in re.split(r"(?<=[.?!])\s+", " ".join(paragraph.split())):
                if len(sentence.split()) > MOST_WORDS and QUESTION not in sentence:
                    long.append(f"{part}: {sentence}")
    assert long == []


def test_every_citation_is_in_the_list() -> None:
    """Every cited key exists in thesis/text/references.bib."""
    file = TEXT / "references.bib"
    known = set(
        re.findall(r"@\w+\{([^,\s]+),", file.read_text() if file.exists() else "")
    )
    groups = re.findall(
        r"\\cite\w*(?:\[.*?\])*\{(.*?)\}", "".join(read_parts().values())
    )
    used = {key.strip() for group in groups for key in group.split(",")}
    assert used - known == set()


@only_ready
def test_every_part_is_written() -> None:
    """Every chapter, the AI use list and the declaration exist and have text."""
    parts = read_parts()
    assert [p for p in PARTS if not parts.get(p, "").strip()] == []


@only_ready
@pytest.mark.parametrize("part", ["introduction", "conclusion"])
def test_question_is_word_for_word(part: str) -> None:
    """The research question is the one from the task sheet."""
    assert QUESTION in same_line(read_parts().get(part, ""))


@only_ready
def test_background_is_not_too_long() -> None:
    """Background has at most 20 percent of the words."""
    words = {part: len(plain(text).split()) for part, text in read_parts().items()}
    assert words.get("background", 0) <= MOST_BACKGROUND * sum(words.values())


@only_ready
def test_every_box_is_ticked() -> None:
    """I ticked every box in thesis/checklist.md myself."""
    assert re.findall(r"- \[ \] .*", CHECKLIST) == []
