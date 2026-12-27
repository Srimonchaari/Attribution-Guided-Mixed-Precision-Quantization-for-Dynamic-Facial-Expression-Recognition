"""Check that what is said matches what is shown, slide by slide.

The audience only knows what is on the slide. So every number and every
technical name in the script must be visible on the same slide.
"""

import re
from html.parser import HTMLParser

from thesis.slides.literature_review.pages import main_pages

NUMBER = re.compile(r"(?<![A-Za-z0-9])\d+(?:[,.]\d+)*")
# Acronyms (UAR, CNN) and joined names (LeGrad, EfficientNet).
TERM = re.compile(r"\b(?:[A-Z]{2,}[A-Za-z0-9]*|[A-Z][a-z]+[A-Z][A-Za-z0-9]*)\b")
SKIP_CLASSES = {"foot", "prog"}
WORDS = {
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
    "ten": "10",
    "half": "0.5",
}
LABELS = re.compile(r"\b(?:Table|Figure|ResNet|top) \d+[a-z]?")


class PageText(HTMLParser):
    """Collect the visible text of one page, without the footer and counters."""

    def __init__(self) -> None:
        """Start with no text and no skipped element."""
        super().__init__()
        self.parts: list[str] = []
        self.skip_depth = 0
        self.skip_tag = False

    def handle_starttag(self, tag: str, attrs: list) -> None:
        """Start skipping the footer and the step marker."""
        classes = set((dict(attrs).get("class") or "").split())
        if tag in {"style", "title"}:
            self.skip_tag = True
        if self.skip_depth or (tag == "div" and classes & SKIP_CLASSES):
            self.skip_depth += tag == "div"

    def handle_endtag(self, tag: str) -> None:
        """Stop skipping when the skipped element ends."""
        self.skip_tag = False
        if self.skip_depth and tag == "div":
            self.skip_depth -= 1

    def handle_data(self, data: str) -> None:
        """Keep the text that the audience can see."""
        if not self.skip_depth and not self.skip_tag:
            self.parts.append(data)


# Words printed inside the pictures. The speaker may point at them.
FIGURE_TEXT: dict[int, str] = {
    3: "Supervised Learning Self-supervised Learning VideoMAE MAE DFER ViT "
    "LGI-Former Decoder FC Unlabeled video >1M Labeled video ~10K "
    "Computation-expensive Computation-efficient Joint appearance and motion "
    "reconstruction",
    5: "Traditional Video Recognition VideoIQ Ours 32 bit 4 bit 2 bit Skip",
    6: "Input rollout raw-attention GradCAM LRP partial LRP Ours",
    7: "Original Image Salient Map float32 int16 int8 densenet121 "
    "efficientnet_b0 squeeze",
    8: "Full-precision Optimal Quantization Random Quantization ARD",
}


def slide_texts() -> dict[int, str]:
    """Return the visible text of each main slide, picture words included."""
    texts: dict[int, str] = {}
    for number, page in enumerate(main_pages(), start=1):
        parser = PageText()
        parser.feed(page)
        texts[number] = " ".join(parser.parts) + " " + FIGURE_TEXT.get(number, "")
    return texts


def spoken_numbers(text: str) -> str:
    """Turn spoken number words into digits, so 'five' counts as 5."""
    return " ".join(
        WORDS.get(word.lower().strip(".,?:"), word) for word in text.split()
    )


def numbers(text: str) -> set[str]:
    """Return the numbers of a text, without a trailing full stop or comma."""
    return {n.rstrip(".,") for n in NUMBER.findall(text)}


def terms(text: str) -> set[str]:
    """Return the acronyms and joined names of a text."""
    return set(TERM.findall(text))


def audit(number: int, said: str, shown: str, key_parts: str) -> dict[str, set[str]]:
    """Compare one slide with its script.

    extra_numbers: said but not shown. extra_terms: names said but not shown.
    unsaid_numbers: numbers in the key parts of the slide that are never said.
    """
    said_numbers = numbers(spoken_numbers(said))
    key_numbers = numbers(spoken_numbers(LABELS.sub("", key_parts)))
    return {
        "extra_numbers": numbers(said) - numbers(shown),
        "extra_terms": {t for t in terms(said) if t not in shown},
        "unsaid_numbers": key_numbers - said_numbers,
    }
