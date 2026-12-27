"""Content of the ten main slides of the literature review deck.

Rules (docs/slides/STYLE_GUIDE.md and the slide plan):
1. One idea per slide. The headline is one sentence, 8 to 14 words.
2. A paper slide has about 20 words of body text in short rows.
3. Every slide shows the words of the task description it follows.
4. No dashes. Names are written "MAE DFER", "Grad CAM", "Mix QViT".
5. The label of a row says whose idea it is: the paper, our plan, or open.
"""

from typing import NamedTuple

THREAD = "Which parts of the model need more bits? Can heat maps tell us?"
TITLE = (
    "Attribution Guided Mixed Precision Quantization for Dynamic Facial "
    "Expression Recognition"
)
NAME_LINE = "Srimonchaari Padmanabhan Babu, literature review, 23 November 2026"

# Labels of the rows. They tell the audience whose idea a row is.
DID = "They did"
DATA = "Data"
USE = "We use it"
MISSING = "Not in paper"
OPEN = "Open"
WHY = "Why DFEW"
ACCESS = "Access"


class Row(NamedTuple):
    """One short row of a slide: a grey label and a line of plain words."""

    label: str
    text: str


class Slide(NamedTuple):
    """One main slide."""

    number: int
    step: int | None  # which of the six thesis steps, None for the frame slides
    kind: str
    headline: str
    rows: tuple[Row, ...]
    figure: str
    evidence: str
    source: str
    objective: str
    gloss: str


QUESTION = (
    "Can quantization induced attribution changes guide the selection of higher "
    "precision model components to improve the accuracy and efficiency trade off "
    "in Dynamic Facial Expression Recognition?"
)

SLIDES = (
    Slide(
        1,
        None,
        "title",
        THREAD,
        (),
        "",
        "",
        "",
        QUESTION,
        "DFER: Dynamic Facial Expression Recognition. Quantization: storing the "
        "numbers of a model with fewer bits. Heat map: where the model looks.",
    ),
    Slide(
        2,
        None,
        "chain",
        "Six steps, and one paper for each step.",
        (),
        "",
        "",
        "",
        "This thesis will investigate attribution guided mixed precision "
        "quantization using an established DFER architecture.",
        "Bit: one binary digit. Fewer bits per number make a smaller model. The "
        "numbers in brackets are on the references page.",
    ),
    Slide(
        3,
        1,
        "paper",
        "We shrink MAE DFER, an established model with public weights.",
        (
            Row(DID, "Learned from over 1 million unlabeled face videos"),
            Row(DATA, "DFEW, FERV39k, MAFW"),
            Row(USE, "Its blocks are the parts we shrink"),
            Row(MISSING, "CPU speed, quantization, heat maps"),
        ),
        "d1_fig1.png",
        "Table 5: DFEW UAR 63.41, WAR 74.43. About 85 million parameters.",
        "[1] Sun et al., ACM MM 2023, Figure 1 and Table 5.",
        "using an established DFER architecture",
        "UAR, WAR: unweighted and weighted average recall, see slide 4. DFEW, "
        "FERV39k, MAFW: three datasets of face videos. ACM MM: ACM Multimedia "
        "conference.",
    ),
    Slide(
        4,
        2,
        "chart",
        "We chose DFEW: the benchmark of our model, available on request.",
        (
            Row(WHY, "Our model's own benchmark, with trained weights"),
            Row(ACCESS, "On request, for research. Not an open download."),
            Row(USE, "Scores: WAR, UAR, recall of each emotion"),
            Row(OPEN, "Request sent. Calibration clips undecided."),
        ),
        "",
        "12,059 single label clips from over 1,500 movies, 7 emotions, 5 folds. "
        "Disgust has only 146 clips (1.22%).",
        "[2] Jiang et al., ACM MM 2020, Table 2.",
        "Evaluation will include Weighted Average Recall (WAR), Unweighted Average "
        "Recall (UAR), per class recall ... Component selection will be performed "
        "using calibration or validation data, independently of the test set.",
        "DFEW: Dynamic Facial Expression in the Wild, face video clips. WAR: "
        "weighted average recall, the overall accuracy. UAR: the mean of the "
        "recall of each emotion. Fold: one of five parts, each used once for "
        "testing. Calibration: a small sample used to set the rounding. ACM MM: "
        "ACM Multimedia conference.",
    ),
    Slide(
        5,
        3,
        "paper",
        "Shrinking a video model evenly to 2 bit costs accuracy.",
        (
            Row(DID, "Picks the bits for each frame"),
            Row(DATA, "Four video recognition datasets"),
            Row(USE, "The evenly shrunk model is our baseline"),
            Row(MISSING, "Transformers, faces, CPU time"),
        ),
        "d3_fig1.png",
        "Table 1 (ResNet 18, ActivityNet): all frames at 2 bit give 65.2 mAP, "
        "against 69.7 at 32 bit.",
        "[3] Sun et al., ICCV 2021, Figure 1 and Table 1.",
        "The original full precision model will be compared with a uniformly "
        "quantized version",
        "bit: the size of a number. 32 bit is full precision. mAP: mean average "
        "precision, a score for video recognition. CNN: convolutional neural "
        "network.",
    ),
    Slide(
        6,
        4,
        "paper",
        "A heat map made for Transformers beat Grad CAM in the tests.",
        (
            Row(DID, "Builds heat maps for Vision Transformers"),
            Row(DATA, "ImageNet photos, movie reviews"),
            Row(USE, "How to make and test our heat maps"),
            Row(OPEN, "Which method fits our video model"),
        ),
        "d4_fig2.png",
        "Table 2: mIoU of Grad CAM 40.82, new method 61.95.",
        "[4] Chefer et al., CVPR 2021, Figure 2 and Table 2. Newer work: LeGrad "
        "[8], ICCV 2025.",
        "attribution methods, such as Grad CAM",
        "Heat map: where the model looks (attribution). Grad CAM: a heat map "
        "method made for CNNs. mIoU: how well a map matches the object outline.",
    ),
    Slide(
        7,
        5,
        "paper",
        "Shrinking changes where a model looks, and models differ.",
        (
            Row(DID, "Compared heat maps at three bit widths"),
            Row(DATA, "6 CNNs, 10,000 ImageNet images"),
            Row(USE, "We measure the change part by part"),
            Row(MISSING, "Accuracy, Transformers, video"),
        ),
        "d5_fig2_0.png|d5_fig2_1.png|d5_fig2_4.png",
        "Table 1: at 8 bit, map similarity to 32 bit is 0.46 (EfficientNet) and "
        "0.89 (SqueezeNet). Rows shown: DenseNet, EfficientNet, SqueezeNet.",
        "[5] Kerkouri et al., IEEE IPTA 2024, Figure 2 and Table 1. Newer: Rabbi "
        "et al. [9], 2026 preprint.",
        "the resulting attribution changes will be quantified to investigate "
        "their relationship with quantization sensitivity",
        "float32, int16, int8: numbers stored with 32, 16 and 8 bit. CNN: "
        "convolutional neural network. Map similarity: Pearson correlation, 1 "
        "means the same map.",
    ),
    Slide(
        8,
        6,
        "paper",
        "Heat maps already help choose bits, for CNNs and Transformers.",
        (
            Row(
                DID,
                "GMPQ uses Grad CAM ranks. Mix QViT uses relevance and accuracy loss.",
            ),
            Row(DATA, "ImageNet, COCO, VOC"),
            Row(USE, "We test it on video faces"),
            Row(MISSING, "Video, faces, CPU time"),
        ),
        "d6_fig1_1.png",
        "Figure 1b: searched bits keep the map close to full precision (ARD 9.84). "
        "Random bits do not (36.78).||Table 1 (ResNet 18, ImageNet): GMPQ 70.2 top 1 "
        "in 0.5 GPU hours. HAWQ 68.5 in 15.6.",
        "[6] Wang et al., ICCV 2021, Figure 1b, Table 1. [7] Mix QViT, CVPR 2026 "
        "Workshops. Related: Mix QVLA [10], preprint.",
        "a mixed precision strategy will be developed to retain higher precision "
        "in selected components ... compared with uniform quantization and "
        "conventional sensitivity guided precision allocation",
        "GMPQ: generalizable mixed precision quantization. ARD: attribution rank "
        "distance, smaller means a closer map. HAWQ: a sensitivity method. CNN: "
        "convolutional neural network. COCO, VOC: object datasets.",
    ),
    Slide(
        9,
        None,
        "grid",
        "Among the papers we read, none covers all six steps.",
        (),
        "",
        "",
        "",
        "However, the extent to which quantization induced attribution changes can "
        "serve as reliable indicators of component sensitivity in DFER models "
        "remains to be investigated.",
        "Marks come from the full text of each paper. Mix QVLA [10] is a preprint "
        "on robot models. This is what we found, not proof that nobody did it.",
    ),
    Slide(
        10,
        None,
        "plan",
        "Next: measure, compare, then choose bits. First we need the data.",
        (),
        "",
        "",
        "",
        "The objective is to determine whether attribution changes provide a "
        "useful criterion for improving the accuracy and efficiency trade off of "
        "mixed precision DFER models.",
        "CPU: central processing unit. WAR, UAR: see slide 4. Same bit budget: both "
        "methods may use the same number of bits in total.",
    ),
)

# The six thesis steps for slide 2: (short name, paper).
CHAIN = (
    ("Model", "MAE DFER [1]"),
    ("Data", "DFEW [2]"),
    ("Shrink evenly", "VideoIQ [3]"),
    ("Heat map", "Chefer [4]"),
    ("Does shrinking change it?", "Kerkouri [5]"),
    ("Pick the bits", "GMPQ [6], Mix QViT [7]"),
)

# Slide 4: single label clips per emotion, Table 2 of the DFEW paper.
DFEW_COUNTS = (
    ("Neutral", 2709),
    ("Happy", 2488),
    ("Angry", 2229),
    ("Sad", 2008),
    ("Surprise", 1498),
    ("Fear", 981),
    ("Disgust", 146),
)

# Slide 9: what each paper covers. 2 = does it, 1 = partly, 0 = not.
GRID_HEAD = (
    "Video faces",
    "Transformer",
    "Shrinks model",
    "Heat map",
    "Change after shrinking",
    "Heat map picks bits",
)
GRID_ROWS = (
    ("MAE DFER [1]", (2, 2, 0, 0, 0, 0)),
    ("DFEW [2]", (2, 0, 0, 0, 0, 0)),
    ("VideoIQ [3]", (1, 0, 2, 0, 0, 0)),
    ("Chefer [4]", (0, 2, 0, 2, 0, 0)),
    ("Kerkouri [5]", (0, 0, 2, 2, 2, 0)),
    ("GMPQ [6]", (0, 0, 2, 2, 1, 2)),
    ("Mix QViT [7]", (0, 2, 2, 2, 0, 2)),
    ("Mix QVLA [10]", (0, 2, 2, 2, 2, 2)),
)
GRID_OURS = ("Our thesis", (2, 2, 2, 2, 2, 2))

# Slide 10: the plan in the order of the task description, and what is open.
PLAN = (
    "Measure the full model and the evenly shrunk model",
    "Shrink one part at a time and track the heat map change",
    "Build a mixed rule from those changes",
    "Compare at the same budget. Report WAR, UAR, per class recall, size, CPU time",
)
OPEN_ITEMS = (
    "Wait for the DFEW access answer",
    "Confirm the dataset with the supervisor",
    "Choose the heat map method for video",
    "Decide where calibration clips come from",
)
