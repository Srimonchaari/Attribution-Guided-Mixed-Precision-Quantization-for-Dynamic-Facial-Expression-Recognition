"""Backup slides of the literature review deck. They are not presented.

They answer the usual questions: what does each paper say, where does each
number come from, what are the hard questions, and what was not checked.
"""

from typing import NamedTuple

BACKUP_FIRST = 11


class Glance(NamedTuple):
    """One paper in one line, with its limit."""

    paper: str
    idea: str
    data: str
    number: str
    limit: str


AT_A_GLANCE = (
    Glance(
        "MAE DFER [1]",
        "Learns from unlabeled face videos, then fine tunes",
        "DFEW, FERV39k, MAFW",
        "DFEW UAR 63.41, WAR 74.43",
        "No quantization, heat map, CPU time or per class recall",
    ),
    Glance(
        "DFEW [2]",
        "Movie face clips with seven emotions",
        "12,059 single label clips",
        "Disgust: 146 clips",
        "No validation split",
    ),
    Glance(
        "VideoIQ [3]",
        "Chooses the bits for each frame",
        "Four action video datasets",
        "74.8 mAP at 28.1 GFLOPs, against 72.5 at 65.8",
        "CNN, trained, memory not smaller, no CPU time",
    ),
    Glance(
        "Chefer [4]",
        "Class specific heat maps for ViT",
        "ImageNet, movie reviews",
        "mIoU 61.95, Grad CAM 40.82",
        "Images and text, needs a CLS token",
    ),
    Glance(
        "Kerkouri [5]",
        "Heat maps at 32, 16 and 8 bit",
        "6 CNNs, 10,000 images",
        "Map similarity 0.46 to 0.89 at 8 bit",
        "Whole model, no accuracy reported",
    ),
    Glance(
        "GMPQ [6]",
        "Grad CAM ranking inside the bit search",
        "ImageNet, VOC",
        "70.2 top 1 in 0.5 GPU hours, HAWQ 68.5 in 15.6",
        "CNN, images, trained",
    ),
    Glance(
        "Mix QViT [7]",
        "Layer relevance and sensitivity pick the bits",
        "ImageNet, COCO",
        "Hessian version: 394.6 minutes, against 56.2",
        "Images, workshop paper",
    ),
    Glance(
        "Mix QVLA [10]",
        "Full precision against quantized evidence maps",
        "LIBERO robot tasks",
        "W4A4: 76.3 against 76.5, 4.0 against 15.2 GB",
        "Robot models, preprint",
    ),
)


class Fact(NamedTuple):
    """One number on a slide, with the paper and the place where it is."""

    claim: str
    number: str
    source: str
    where: str


FACTS = (
    Fact("MAE DFER scores on DFEW", "UAR 63.41, WAR 74.43", "[1]", "Table 5"),
    Fact("MAE DFER size", "85 M parameters, 50 GFLOPs", "[1]", "Table 5, abstract"),
    Fact(
        "DFEW size", "16,372 clips, 12,059 with one label", "[2]", "Section 2, Table 2"
    ),
    Fact("DFEW Disgust", "146 clips, 1.22%", "[2]", "Table 2"),
    Fact(
        "VideoIQ 2 bit baseline", "65.2 against 69.7 mAP", "[3]", "Table 1, ResNet 18"
    ),
    Fact("Chefer, Grad CAM and new method", "mIoU 40.82 and 61.95", "[4]", "Table 2"),
    Fact("Kerkouri, 8 bit against 32 bit", "0.46 and 0.89", "[5]", "Table 1"),
    Fact("GMPQ against HAWQ", "70.2 in 0.5 h, 68.5 in 15.6 h", "[6]", "Table 1"),
    Fact(
        "Mix QViT, Hessian variant",
        "75.11 on DeiT S, 394.6 and 56.2 minutes",
        "[7]",
        "Ablation text",
    ),
    Fact("Mix QVLA, W4A4", "76.3 against 76.5, 4.0 against 15.2 GB", "[10]", "Table 1"),
    Fact("DOIs of [1] to [6]", "checked", "publisher pages", "22 November 2026"),
)

QUESTIONS = (
    (
        "Has attribution guided mixed precision not been done already?",
        "It has for images (GMPQ), Vision Transformers (Mix QViT) and robot "
        "models (Mix QVLA, preprint). Among the papers we read, none does it "
        "for a video model of faces.",
    ),
    (
        "Why DFEW, and is it public?",
        "It is the first benchmark of our model, trained weights exist for it, "
        "and it defines WAR and UAR. It is not an open download. University "
        "researchers can request it, for research only. The request is sent. We "
        "wait for the answer.",
    ),
    (
        "Why FERV39k as the backup, and not another dataset?",
        "Same seven emotions and same scores, and our model has trained weights "
        "for it (38,935 clips, one train and test split). It needs the same kind "
        "of email request. MAFW has 11 emotions with rare ones. AFEW and CAER are "
        "not in the paper of our model.",
    ),
    (
        "Why DFEW when Disgust has only 146 clips?",
        "It is the standard benchmark of our model. We report per class recall "
        "and say that Disgust scores will move a lot.",
    ),
    (
        "How do you get a heat map from a video Transformer?",
        "Open. MAE DFER uses mean pooling, so the CLS method of Chefer needs "
        "changes. LeGrad averages tokens. We will test options.",
    ),
    (
        "Why not a newer model such as S4D?",
        "MAE DFER has public fine tuned weights and size numbers. For S4D the "
        "fine tuned weights are not confirmed.",
    ),
    (
        "Does a heat map change really show sensitivity?",
        "We do not know. It is our research question. Mix QVLA found the "
        "evidence signal alone was not better than the action signal. A "
        "negative result is valid.",
    ),
    (
        "Where does the validation data come from?",
        "DFEW has no validation split. We propose calibration clips from the "
        "training part of each fold. This is not decided.",
    ),
)

REFERENCES = (
    (
        "[1]",
        "Sun, Lian, Liu, Tao. MAE DFER. ACM Multimedia 2023.",
        "10.1145/3581783.3612365",
    ),
    ("[2]", "Jiang et al. DFEW. ACM Multimedia 2020.", "10.1145/3394171.3413620"),
    (
        "[3]",
        "Sun et al. Dynamic Network Quantization for Efficient Video Inference. ICCV "
        "2021.",
        "10.1109/ICCV48922.2021.00728",
    ),
    (
        "[4]",
        "Chefer, Gur, Wolf. Transformer Interpretability Beyond Attention "
        "Visualization. CVPR 2021.",
        "10.1109/CVPR46437.2021.00084",
    ),
    (
        "[5]",
        "Kerkouri et al. Quantization Effects on Neural Networks Perception. IEEE "
        "IPTA 2024.",
        "10.1109/IPTA62886.2024.10755934",
    ),
    (
        "[6]",
        "Wang et al. Generalizable Mixed Precision Quantization via Attribution Rank "
        "Preservation. ICCV 2021.",
        "10.1109/ICCV48922.2021.00524",
    ),
    (
        "[7]",
        "Ranjan, Savakis. Mix QViT. CVPR 2026 Workshops, Efficient Computer Vision.",
        "CVF open access",
    ),
    ("[8]", "Bousselham et al. LeGrad. ICCV 2025.", "CVF open access"),
    (
        "[9]",
        "Rabbi, Farabe, Rahman. Same Predictions, Different Reasons. Preprint, 2026.",
        "arXiv 2607.22872",
    ),
    ("[10]", "Ranjan, Savakis. Mix QVLA. Preprint, 2026.", "arXiv 2606.19565"),
)

NOT_CHECKED = (
    "The IEEE version of [5]. We read the arXiv version.",
    "The code of [7], [8] and [10].",
    "[8] was read only in part (its method section).",
    "The DFEW access terms come from its download page. The request is sent.",
)
