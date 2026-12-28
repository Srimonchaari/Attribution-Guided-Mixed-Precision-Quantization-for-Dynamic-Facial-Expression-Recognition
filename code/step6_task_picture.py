"""Step 6: make a picture of page 1 of the task sheet with the research question marked.

Needs pdftoppm and pdftotext (poppler).
"""

import re
import subprocess

from PIL import Image, ImageChops, ImageDraw

from step1_baseline import ROOT

PDF = ROOT / "docs/task_sheet.pdf"
DPI = 150
FIRST, LAST = "Can", "Recognition?"  # first and last word of the research question
RED, YELLOW = (122, 31, 61), (255, 236, 150)


def words() -> list[tuple]:
    """Return every word on page 1 with its place in pixels."""
    done = subprocess.run(
        ["pdftotext", "-bbox", "-f", "1", "-l", "1", str(PDF), "-"],
        capture_output=True,
        text=True,
        check=True,
    )
    pattern = r'xMin="(.+?)" yMin="(.+?)" xMax="(.+?)" yMax="(.+?)">(.*?)</word>'
    found = re.findall(pattern, done.stdout)
    return [(*(float(v) * DPI / 72 for v in row[:4]), row[4]) for row in found]


def main() -> None:
    """Mark the question in yellow, draw a box around its lines, cut the margins."""
    done = subprocess.run(
        ["pdftoppm", "-r", str(DPI), "-f", "1", "-l", "1", "-png", str(PDF)],
        capture_output=True,
        check=True,
    )
    place = ROOT / "docs/task_sheet_page_1.png"
    place.write_bytes(done.stdout)
    page = Image.open(place).convert("RGB")
    every = words()
    texts = [word[4] for word in every]
    start = texts.index(FIRST)
    end = texts.index(LAST, start)
    question = every[start : end + 1]
    paper = Image.new("RGB", page.size, "white")
    draw = ImageDraw.Draw(paper)
    for top in sorted({round(word[1]) for word in question}):
        line = [word for word in question if round(word[1]) == top]
        left, right = min(w[0] for w in line), max(w[2] for w in line)
        draw.rectangle((left - 3, top - 1, right + 3, line[0][3] + 1), fill=YELLOW)
    # the darker of both: yellow below, black letters on top
    page = ImageChops.darker(paper, page)
    left, right = min(word[0] for word in every), max(word[2] for word in every)
    box = (left - 14, question[0][1] - 4, right + 14, question[-1][3] + 9)
    ImageDraw.Draw(page).rectangle(box, outline=RED, width=5)
    text = [word for word in every if word[4] != "1"]  # without the page number
    top, bottom = min(word[1] for word in text), max(word[3] for word in text)
    page.crop(
        (round(left - 45), round(top - 45), round(right + 45), round(bottom + 14))
    ).save(place, optimize=True)


if __name__ == "__main__":
    main()
