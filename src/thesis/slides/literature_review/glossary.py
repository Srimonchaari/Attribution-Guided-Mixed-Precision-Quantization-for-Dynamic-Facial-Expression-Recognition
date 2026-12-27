"""Full forms and plain meanings of the hard words in the script.

They are printed next to the script so the speaker never gets stuck on a short
form. They are not read aloud.
"""

import re
from typing import NamedTuple

from thesis.slides.literature_review.script import SCRIPT


class Entry(NamedTuple):
    """One hard word: how it appears in the script, its full form, what it means."""

    pattern: str
    name: str
    full: str
    plain: str
    ignore_case: bool = False


GLOSSARY = (
    Entry(
        r"\bDFER\b",
        "DFER",
        "Dynamic Facial Expression Recognition",
        "Reading emotions from face videos.",
    ),
    Entry(
        r"\bMAE DFER\b",
        "MAE DFER",
        "Masked AutoEncoder for DFER",
        "The model we shrink. Say the letters: M A E D F E R.",
    ),
    Entry(
        r"\bDFEW\b",
        "DFEW",
        "Dynamic Facial Expression in the Wild",
        "Do not say the full name. Say the letters: D F E W.",
    ),
    Entry(
        r"\bWAR\b",
        "WAR",
        "Weighted Average Recall",
        "The overall accuracy.",
    ),
    Entry(
        r"\bUAR\b",
        "UAR",
        "Unweighted Average Recall",
        "The average of the recall of each emotion.",
    ),
    Entry(
        r"\bVideoIQ\b",
        "VideoIQ",
        "just a name",
        "Say: Video I Q.",
    ),
    Entry(
        r"\bmAP\b",
        "mAP",
        "mean Average Precision",
        "A score for video recognition. Higher is better.",
    ),
    Entry(
        r"\bCPU\b",
        "CPU",
        "Central Processing Unit",
        "The normal chip of a computer, not the graphics card.",
    ),
    Entry(
        r"\bGrad CAM\b",
        "Grad CAM",
        "Gradient weighted Class Activation Mapping",
        "A method that draws a heat map.",
    ),
    Entry(
        r"\bViT\b|Vision Transformer",
        "Vision Transformer, ViT",
        "an image model type",
        "Built from attention blocks. Say: Vision Transformer.",
    ),
    Entry(
        r"\bmIoU\b",
        "mIoU",
        "mean Intersection over Union",
        "A score for how well a heat map fits the object. Higher is better.",
    ),
    Entry(
        r"\bLeGrad\b",
        "LeGrad",
        "just a name",
        "A newer heat map method. Say: Le Grad.",
    ),
    Entry(
        r"\bCNNs?\b",
        "CNN",
        "Convolutional Neural Network",
        "A common type of image model.",
    ),
    Entry(
        r"\bEfficientNet\b|\bSqueezeNet\b",
        "EfficientNet, SqueezeNet",
        "just names",
        "Two small image models. Say them as written.",
    ),
    Entry(
        r"\bGMPQ\b",
        "GMPQ",
        "Generalizable Mixed Precision Quantization",
        "Do not say the full name. Say the letters: G M P Q.",
    ),
    Entry(
        r"\bARD\b",
        "ARD",
        "Attribution Rank Distance",
        "How far two heat maps are apart. Smaller is closer.",
    ),
    Entry(
        r"\bHAWQ\b",
        "HAWQ",
        "Hessian AWare Quantization",
        "An older method that picks bits by sensitivity. Say the letters: H A W Q.",
    ),
    Entry(
        r"\bGPU\b",
        "GPU",
        "Graphics Processing Unit",
        "The chip used to train big models.",
    ),
    Entry(
        r"\bMix QViT\b",
        "Mix QViT",
        "Mixed Precision Vision Transformer Quantization",
        "Say: Mix Q V I T.",
    ),
    Entry(
        r"\bMix QVLA\b",
        "Mix QVLA",
        "Mixed Precision Quantization of Vision Language Action models",
        "Robot models. Say: Mix Q V L A.",
    ),
    Entry(
        r"shrink|quantiz",
        "shrink, quantization",
        "making the model smaller",
        "Storing its numbers with fewer bits. In the talk, say: shrinking.",
        True,
    ),
    Entry(
        r"calibration",
        "calibration clips",
        "a few training clips",
        "Used to set up the shrinking. They must not come from the test data.",
        True,
    ),
    Entry(
        r"validation split",
        "validation split",
        "extra data kept apart",
        "Used to make choices without touching the test data.",
        True,
    ),
    Entry(
        r"\bfolds?\b",
        "fold",
        "one of five equal parts of the data",
        "Each part is used once for testing.",
        True,
    ),
    Entry(
        r"preprint",
        "preprint",
        "a paper not yet checked by other scientists",
        "Say it plainly: not peer reviewed.",
        True,
    ),
    Entry(
        r"\bheat maps?\b",
        "heat map",
        "attribution map",
        "A picture that shows where the model looks.",
        True,
    ),
    Entry(
        r"\bparameters\b",
        "parameters",
        "the numbers inside the model",
        "About 85 million here.",
        True,
    ),
    Entry(
        r"(?<!Average )\brecall\b",
        "recall",
        "how many clips of one emotion the model finds",
        "Example: 100 happy clips, 80 found, recall 80 percent.",
        True,
    ),
)


def entries_for(number: int) -> list[Entry]:
    """Return the glossary entries for the words said on one slide, in order."""
    spoken = " ".join(chunk.text for chunk in SCRIPT[number])
    found: list[tuple[int, Entry]] = []
    for entry in GLOSSARY:
        flags = re.IGNORECASE if entry.ignore_case else 0
        match = re.search(entry.pattern, spoken, flags)
        if match:
            found.append((match.start(), entry))
    return [entry for _, entry in sorted(found, key=lambda item: item[0])]
