"""Check that the numbers on the slides are in the papers they come from."""

import subprocess
from pathlib import Path

from thesis.slides.literature_review.check import LABELS, numbers
from thesis.slides.literature_review.content import DFEW_COUNTS, SLIDES

# Which paper PDFs (in sources/Literature Review) each slide takes numbers from.
PAPERS: dict[int, tuple[str, ...]] = {
    3: ("D1_DFER_model_MAE-DFER_Sun_ACMMM2023.pdf",),
    4: ("D2_DFER_dataset_DFEW_Jiang_ACMMM2020.pdf",),
    5: ("D3_Quantization_of_video_models_Sun_ICCV2021.pdf",),
    6: ("D4_Attribution_for_transformers_Chefer_CVPR2021.pdf",),
    7: ("D5_Quantization_changes_attribution_Kerkouri_IPTA2024.pdf",),
    8: ("D6_Attribution_guided_mixed_precision_GMPQ_Wang_ICCV2021.pdf",),
}
# Numbers that are only drawn inside a figure picture, so the PDF text has no copy.
IN_FIGURE = {8: {"9.84", "36.78"}}
SMALL = 33  # whole numbers up to here are bit widths, counts or step numbers


def pdf_text(path: Path) -> str:
    """Return the plain text of a PDF."""
    out = subprocess.run(
        ["pdftotext", str(path), "-"], capture_output=True, text=True, check=True
    )
    return out.stdout


def slide_numbers(number: int) -> set[str]:
    """Return the numbers a slide takes from its paper: rows, headline, evidence."""
    slide = next(s for s in SLIDES if s.number == number)
    parts = [slide.headline, slide.evidence.replace("||", " ")]
    parts += [row.text for row in slide.rows]
    if slide.kind == "chart":
        parts += [f"{count:,}" for _, count in DFEW_COUNTS]
    found = numbers(LABELS.sub("", " ".join(parts)))
    return {n for n in found if "." in n or "," in n or int(n) > SMALL}


def missing_numbers(number: int, papers_dir: Path) -> set[str]:
    """Return the slide numbers that the paper text does not contain."""
    text = " ".join(pdf_text(papers_dir / name) for name in PAPERS[number])
    plain = text.replace(",", "")
    wanted = slide_numbers(number) - IN_FIGURE.get(number, set())
    return {n for n in wanted if n not in text and n.replace(",", "") not in plain}


# Key claims: the numbers must stand together in the right row of the right table.
# Each entry: PDF, a regular expression for the layout text, and what it proves.
CONTEXT = (
    (
        "D1_DFER_model_MAE-DFER_Sun_ACMMM2023.pdf",
        r"MAE-DFER[^\n]*63\.41[^\n]*74\.43",
        "Table 5: MAE DFER on DFEW, UAR 63.41 and WAR 74.43",
    ),
    (
        "D2_DFER_dataset_DFEW_Jiang_ACMMM2020.pdf",
        r"Disgust[^\n]*146[^\n]*1\.22",
        "Table 2: Disgust has 146 clips, 1.22%",
    ),
    (
        "D3_Quantization_of_video_models_Sun_ICCV2021.pdf",
        r"Uniform \(32-bit\)\s+69\.7",
        "Table 1: uniform 32 bit, ResNet 18, 69.7 mAP",
    ),
    (
        "D3_Quantization_of_video_models_Sun_ICCV2021.pdf",
        r"Uniform \(2-bit\)\s+65\.2",
        "Table 1: uniform 2 bit, ResNet 18, 65.2 mAP",
    ),
    (
        "D4_Attribution_for_transformers_Chefer_CVPR2021.pdf",
        r"mIoU\s+55\.42\s+46\.37\s+40\.82\s+32\.89\s+57\.94\s+61\.95",
        "Table 2: mIoU, Grad CAM 40.82, ours 61.95",
    ),
    (
        "D5_Quantization_changes_attribution_Kerkouri_IPTA2024.pdf",
        r"int8 v\. f32\s+CC[^\n]*0\.89[^\n]*0\.46",
        "Table 1: int8 against f32, SqueezeNet 0.89, EfficientNet 0.46",
    ),
    (
        "D6_Attribution_guided_mixed_precision_GMPQ_Wang_ICCV2021.pdf",
        r"HAWQ[^\n]*68\.5[^\n]*15\.6",
        "Table 1: HAWQ 68.5 top 1, 15.6 GPU hours",
    ),
    (
        "D6_Attribution_guided_mixed_precision_GMPQ_Wang_ICCV2021.pdf",
        r"GMPQ[^\n]*70\.2[^\n]*0\.5",
        "Table 1: GMPQ 70.2 top 1, 0.5 GPU hours",
    ),
)


def layout_text(path: Path) -> str:
    """Return the text of a PDF with the table layout kept."""
    out = subprocess.run(
        ["pdftotext", "-layout", str(path), "-"],
        capture_output=True,
        text=True,
        check=True,
    )
    return out.stdout
