"""Cut single figures out of the paper PDFs so the deck can show them.

Each figure sits just above its caption. The caption position comes from the
PDF text boxes. The code scans upward from it until a blank band ends the figure.
"""

import subprocess
import tempfile
from pathlib import Path
from typing import NamedTuple

POINT_DPI = 72  # one pixel is one PDF point at this resolution
OUTPUT_DPI = 220
WHITE = 250  # a pixel at or above this grey level counts as blank
BLANK_GAP = 14  # this many blank rows above a figure end the search
PADDING = 4
BAND_GAP = 5  # this many blank rows split a figure into bands (its sub rows)


class Crop(NamedTuple):
    """One figure: the PDF, the page, the caption top, the columns and a name.

    With bands, only those sub rows (counted from 0) are cut, one file each.
    """

    pdf: str
    page: int
    caption_y: float
    columns: tuple[int, int]
    name: str
    bands: tuple[int, ...] = ()


CROPS = (
    Crop("D1_DFER_model_MAE-DFER_Sun_ACMMM2023.pdf", 2, 308.8, (50, 300), "d1_fig1"),
    Crop(
        "D3_Quantization_of_video_models_Sun_ICCV2021.pdf",
        1,
        357.4,
        (300, 555),
        "d3_fig1",
    ),
    Crop(
        "D4_Attribution_for_transformers_Chefer_CVPR2021.pdf",
        7,
        347.4,
        (40, 570),
        "d4_fig2",
    ),
    Crop(
        "D5_Quantization_changes_attribution_Kerkouri_IPTA2024.pdf",
        4,
        655.6,
        (40, 570),
        "d5_fig2",
        (0, 1, 4),
    ),
    Crop(
        "D6_Attribution_guided_mixed_precision_GMPQ_Wang_ICCV2021.pdf",
        1,
        561.2,
        (300, 555),
        "d6_fig1",
        (1,),
    ),
)


class Page(NamedTuple):
    """A page drawn in grey levels, one byte per pixel."""

    width: int
    height: int
    pixels: bytes

    def blank_row(self, y: int, columns: tuple[int, int]) -> bool:
        """Return True when the row has no dark pixel inside the columns."""
        start = y * self.width
        row = self.pixels[start + columns[0] : start + columns[1]]
        return min(row) >= WHITE

    def blank_column(self, x: int, rows: tuple[int, int]) -> bool:
        """Return True when the column has no dark pixel inside the rows."""
        column = self.pixels[
            rows[0] * self.width + x : rows[1] * self.width : self.width
        ]
        return min(column) >= WHITE


def read_pgm(data: bytes) -> Page:
    """Parse a binary grey picture (PGM, type P5) written by pdftoppm."""
    parts = data.split(maxsplit=4)
    width, height = int(parts[1]), int(parts[2])
    return Page(width, height, parts[4][-width * height :])


def draw_page(pdf: Path, page: int) -> Page:
    """Draw one PDF page at one pixel per point."""
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / "page"
        command = ["pdftoppm", "-r", str(POINT_DPI), "-f", str(page), "-l", str(page)]
        command += ["-gray", "-singlefile", str(pdf), str(target)]
        subprocess.run(command, check=True)
        return read_pgm(target.with_suffix(".pgm").read_bytes())


def figure_rows(
    page: Page, caption_y: float, columns: tuple[int, int]
) -> tuple[int, int]:
    """Return the first and last row of the figure that ends above the caption."""
    row = int(caption_y) - 2
    while row > 0 and page.blank_row(row, columns):
        row -= 1
    bottom, top, gap = row, row, 0
    while row > 0 and gap <= BLANK_GAP:
        if page.blank_row(row, columns):
            gap += 1
        else:
            gap, top = 0, row
        row -= 1
    return top, bottom


def figure_columns(
    page: Page, rows: tuple[int, int], columns: tuple[int, int]
) -> tuple[int, int]:
    """Return the first and last column that holds figure pixels."""
    inside = [x for x in range(*columns) if not page.blank_column(x, rows)]
    return inside[0], inside[-1]


def figure_bands(
    page: Page, rows: tuple[int, int], columns: tuple[int, int]
) -> list[tuple[int, int]]:
    """Split the figure rows into bands wherever a blank gap is found."""
    bands: list[tuple[int, int]] = []
    start, blank = None, 0
    for y in range(rows[0], rows[1] + 1):
        if not page.blank_row(y, columns):
            blank = 0
            start = y if start is None else start
        elif start is not None:
            blank += 1
            if blank >= BAND_GAP:
                bands.append((start, y - blank))
                start = None
    if start is not None:
        bands.append((start, rows[1]))
    return bands


def cut(pdf: Path, page: int, box: tuple[int, int, int, int], target: Path) -> Path:
    """Draw the box (left, top, right, bottom in points) of a page as a PNG."""
    left, top, right, bottom = box
    scale = OUTPUT_DPI / POINT_DPI
    x, y = round((left - PADDING) * scale), round((top - PADDING) * scale)
    width = round((right - left + 2 * PADDING) * scale)
    height = round((bottom - top + 2 * PADDING) * scale)
    target.parent.mkdir(parents=True, exist_ok=True)
    command = ["pdftoppm", "-r", str(OUTPUT_DPI), "-f", str(page), "-l", str(page)]
    command += ["-x", str(x), "-y", str(y), "-W", str(width), "-H", str(height)]
    command += ["-png", "-singlefile", str(pdf), str(target)]
    subprocess.run(command, check=True)
    return target.with_suffix(".png")


def crop_figure(papers_dir: Path, crop: Crop, out_dir: Path) -> list[Path]:
    """Cut one figure, or its chosen bands, and return the PNG file paths."""
    pdf = papers_dir / crop.pdf
    page = draw_page(pdf, crop.page)
    top, bottom = figure_rows(page, crop.caption_y, crop.columns)
    left, right = figure_columns(page, (top, bottom + 1), crop.columns)
    if not crop.bands:
        return [cut(pdf, crop.page, (left, top, right, bottom), out_dir / crop.name)]
    found = figure_bands(page, (top, bottom), (left, right + 1))
    return [
        cut(
            pdf,
            crop.page,
            (left, found[i][0], right, found[i][1]),
            out_dir / f"{crop.name}_{i}",
        )
        for i in crop.bands
    ]


def build_all(papers_dir: Path, out_dir: Path) -> list[Path]:
    """Cut every figure of the review deck and return the PNG paths."""
    return [path for crop in CROPS for path in crop_figure(papers_dir, crop, out_dir)]
