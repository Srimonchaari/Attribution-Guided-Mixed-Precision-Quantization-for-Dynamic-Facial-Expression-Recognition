"""Content of the literature review deck.

Rule: every statement comes from the seven papers or from the task description.
Titles and the research question are quoted. Page numbers are PDF pages.
Colored words mean: blue for the starting point or the other methods, maroon
for the method of the paper or the thesis, orange and green mark parts of a
figure. The frames in the figures are ours.
"""

from typing import TypedDict

TITLE = (
    "Attribution-Guided Mixed-Precision Quantization for Dynamic Facial "
    "Expression Recognition"
)
QUESTION = (
    "Can quantization-induced attribution changes guide the selection of "
    "higher-precision model components to improve the accuracy–efficiency "
    "trade-off in Dynamic Facial Expression Recognition?"
)
OBJECTIVE = (
    "The objective is to determine whether attribution changes provide a "
    "useful criterion for improving the accuracy–efficiency trade-off of "
    "mixed-precision DFER models."
)


class Paper(TypedDict):
    """One reviewed paper: what the slide header and the figure need."""

    num: str
    name: str
    source: str
    hook: str
    figure: str
    gloss: str


# Story order: DFER, quantization, mixed precision, attribution.
STORY_ORDER = ["1", "5", "3", "4", "2", "6", "7"]
PAPERS: list[Paper] = [
    {
        "num": "1",
        "name": "DFER CLIP",
        "source": "Zhao and Patras, arXiv 2023",
        "hook": "Prompting Visual-Language Models for Dynamic Facial Expression "
        "Recognition",
        "figure": "p7_fig2_architecture.png",
        "gloss": "DFER: Dynamic Facial Expression Recognition. CLIP: a "
        "vision-language pre-training model, reference 38 of the paper. DFEW, "
        "FERV39k, MAFW: the three in the wild DFER benchmarks of the paper, "
        "with 11,697, 38,935 and 10,045 clips.",
    },
    {
        "num": "5",
        "name": "Pruning then quantization",
        "source": "Sun et al., Intelligent and Converged Networks 2023",
        "hook": "A pruning-then-quantization model compression framework for "
        "facial emotion recognition",
        "figure": "p6_fig4_pipeline.png",
        "gloss": "FER: facial emotion recognition. FER2013, CK+, JAFFE: the "
        "three datasets of the paper. QAT: quantization aware training, which "
        "simulates the error of quantization during training. FP32: 32 bit "
        "floating point. INT8: 8 bit integer. ResNet 18: the backbone of "
        "Table 1. MB: parameter storage in megabytes.",
    },
    {
        "num": "3",
        "name": "Quantization survey",
        "source": "Li et al., IJCNN 2024",
        "hook": "Contemporary Advances in Neural Network Quantization: A Survey",
        "figure": "p2_mixed_precision_groups.png",
        "gloss": "Quantization: replacing 32/64 bit floating point numbers with "
        "lower bit width values, for example 8, 2 or 1 bit. QAT: simulates "
        "quantization during training, with retraining or fine tuning. PTQ: "
        "quantizes an already trained model without additional training. NAS: "
        "Neural Architecture Search. RL: Reinforcement Learning. IJCNN: "
        "International Joint Conference on Neural Networks.",
    },
    {
        "num": "4",
        "name": "PTQ4ViT",
        "source": "Yuan et al., ECCV 2022",
        "hook": "PTQ4ViT: Post-Training Quantization for Vision Transformers with "
        "Twin Uniform Quantization",
        "figure": "p5_table1_vit.png",
        "gloss": "PTQ: post training quantization. Base PTQ: the base PTQ method "
        "of Section 3. ViT, DeiT, Swin: vision transformers. FP32: floating "
        "point. W8A8, W6A6: weights and activations quantized to 8 bit, 6 bit. "
        "ECCV: European Conference on Computer Vision.",
    },
    {
        "num": "2",
        "name": "HAWQ",
        "source": "Dong et al., ICCV 2019",
        "hook": "HAWQ: Hessian AWare Quantization of Neural Networks with "
        "Mixed-Precision",
        "figure": "p3_fig1_eigenvalues.png",
        "gloss": "HAWQ: Hessian AWare Quantization. Block: a single layer or "
        "several layers. Top Hessian eigenvalue: the sensitivity measure of "
        "the paper, a larger value means more sensitive to quantization. "
        "Direct: quantization without second order information. SqueezeNext: "
        "a compact network (Table IV). MB: megabytes. ICCV: International "
        "Conference on Computer Vision.",
    },
    {
        "num": "6",
        "name": "HAWQ V2",
        "source": "Dong et al., NeurIPS 2020",
        "hook": "HAWQ-V2: Hessian Aware trace-Weighted Quantization of Neural Networks",
        "figure": "p4_fig1_bit_choices.png",
        "gloss": "HAWQ V2: Hessian Aware trace Weighted Quantization. Hessian "
        "trace: the sum of the diagonal elements of the Hessian matrix. The "
        "paper uses the average Hessian trace as sensitivity metric. Pareto "
        "frontier: the trade-off between model size and total perturbation "
        "(Figure 4). Direct: quantization without Hessian information. "
        "NeurIPS: Neural Information Processing Systems.",
    },
    {
        "num": "7",
        "name": "Grad CAM",
        "source": "Selvaraju et al., ICCV 2017",
        "hook": "Grad-CAM: Visual Explanations from Deep Networks via "
        "Gradient-based Localization",
        "figure": "p1_fig1_gradcam_cat_dog.png",
        "gloss": "Grad-CAM: Gradient-weighted Class Activation Mapping. CNN: "
        "Convolutional Neural Network. CAM: Class Activation Mapping, the "
        "earlier method. VGG 16: the network of Table 1. Localization error: "
        "top 1 error following ILSVRC 15, lower is better. ICCV: "
        "International Conference on Computer Vision.",
    },
]
PAPERS.sort(key=lambda paper: STORY_ORDER.index(paper["num"]))

# Rows of each paper slide: (label, text). Numbers come from the tables named
# in the captions below.
SHORT_ROWS: dict[str, list[tuple[str, str]]] = {
    "1": [
        ("Task", "Recognize emotions from video"),
        (
            "Idea",
            "Video: CLIP image encoder plus a temporal model. Text: "
            "descriptions of facial behaviour",
        ),
        (
            "Result",
            'State of the art on 3 benchmarks. DFEW: <span class="blue">WAR '
            '71.25</span>, <span class="mar">UAR 59.61</span>',
        ),
        ("Limits", "No model size or speed reported"),
    ],
    "5": [
        ("Task", "Compress models for facial emotion recognition"),
        ("Idea", "Prune filters with the smallest L1 norm, then QAT to 8 bit"),
        (
            "Result",
            'ResNet 18: <span class="blue">44.59 MB</span> to '
            '<span class="mar">2.60 MB</span>, compression ratio 17.5',
        ),
        (
            "Cost",
            'Accuracy <span class="blue">70.18</span> to '
            '<span class="mar">66.02</span> on FER2013',
        ),
        ("Limits", "FP32 to INT8 everywhere. No mixed precision in the paper"),
    ],
    "3": [
        ("Task", "Survey of quantization strategies"),
        (
            "Covers",
            "Uniform or non uniform, symmetric or asymmetric, QAT, PTQ, mixed "
            "precision, and more",
        ),
        (
            "Finding",
            "PTQ: commendable performance at 8 bit, notable degradation "
            "possible at lower bit widths",
        ),
        ("Limits", "No experiments. Attribution and faces are not mentioned"),
    ],
    "4": [
        (
            "Problem",
            '<span class="blue">Base PTQ</span>: more than 1% accuracy drop on '
            "some vision transformers at 8 bit",
        ),
        (
            "Fix",
            '<span class="mar">PTQ4ViT</span>: twin uniform quantization and a '
            "Hessian guided metric for the scaling factors",
        ),
        ("Limits", "4 bit result not good. ImageNet classification only"),
    ],
    "2": [
        (
            "Problem",
            "The search space for the precision of each layer is exponential "
            "in the number of layers",
        ),
        (
            "Idea",
            "Top Hessian eigenvalue per block. Larger eigenvalue: less "
            "aggressive quantization",
        ),
        (
            "Result",
            'SqueezeNext, top 1: <span class="blue">Direct 65.39</span> (1.12 '
            'MB), <span class="mar">HAWQ 68.02</span> (1.09 MB)',
        ),
        ("Limits", "Fine tuning needed. Image classification only"),
    ],
    "6": [
        (
            "Problem",
            "HAWQ: top eigenvalue only, relative sensitivity only, no mixed "
            "precision activations",
        ),
        (
            "Fix",
            "Average Hessian trace. Pareto frontier picks the bits. Activations too",
        ),
        (
            "Result",
            'SqueezeNext, top 1: <span class="blue">Direct 65.39</span>, HAWQ '
            '68.02, <span class="mar">HAWQ V2 68.38</span>',
        ),
        ("Limits", "Gain over HAWQ: 0.36. Fine tuning. ImageNet and COCO images"),
    ],
    "7": [
        ("Task", "Visual explanations for decisions of CNN based models"),
        (
            "Idea",
            "Gradients of the target class flowing into the final "
            "convolutional layer give a coarse localization map",
        ),
        (
            "Result",
            'Top 1 localization error, VGG 16: <span class="mar">56.51%</span>, '
            'other methods <span class="blue">57.20% to 70.92%</span>',
        ),
        ("Limits", "Coarse map. Video applications are listed as future work"),
        ("Thesis", "Compare attribution patterns before and after quantization"),
    ],
}

# Reading guide under a figure: (caption ending, lines that explain it).
FIGURE_GUIDES: dict[str, tuple[str, list[str]]] = {
    "1": (
        "Figure 2, page 3. Table 5, page 9. WAR and UAR: page 7.",
        [
            '<span class="blue">WAR</span> (weighted average recall): the accuracy',
            '<span class="mar">UAR</span> (unweighted average recall): the '
            "accuracy per class divided by the number of classes, without "
            "considering the number of instances per class",
        ],
    ),
    "5": (
        "Figure 4, page 6. Table 1, page 8. Table 2, page 9.",
        [
            'Read left to right: <span class="blue">Original model</span>, '
            'Pruning, Quantization, <span class="mar">Pruning-then-'
            "quantization model</span>",
        ],
    ),
    "3": (
        "Section III E, page 5. The frames are ours.",
        [
            '<span class="blue">Search based</span>: NAS, RL or evolutionary '
            "algorithms explore the bit width of each layer",
            '<span class="mar">Model characteristic based</span>: guided by '
            "the importance or sensitivity of layers",
            '<span class="grn">Learning based</span>: bit width as a '
            "learnable parameter",
        ],
    ),
    "4": (
        "Table 1, page 11. The frames are ours.",
        [
            "Framed row: ViT S/224. Brackets: accuracy drop from floating "
            "point networks",
            '<span class="big">8 bit drop: <span class="blue">0.91</span> to '
            '<span class="mar">0.38</span></span>',
            '<span class="big">6 bit drop: <span class="blue">11.1</span> to '
            '<span class="mar">2.75</span></span>',
        ],
    ),
    "2": (
        "Figure 1, page 2. Table IV, page 6. The frames are ours.",
        [
            "Each dot: top Hessian eigenvalue of one block (ResNet20, CIFAR 10)",
            '<span class="org">Block 9</span>: 18.9. <span class="grn">Block '
            "11</span>, the last: 0.2",
            "Larger eigenvalue, sharper curvature: larger fluctuations in the "
            "loss (page 4)",
        ],
    ),
    "6": (
        "Figure 1, page 2. Table 3, page 9. The frame is ours.",
        [
            'Each layer of ResNet20 can use <span class="org">1, 2, 4 or 8 '
            "bits</span> (framed)",
            "20 layers, 4 choices each: 4^20, about 1 × 10^12 settings",
            "For each model size: the setting with minimal total perturbation (page 7)",
        ],
    ),
    "7": (
        "Figure 1, page 3, text page 2. Table 1, page 6. The frames are ours.",
        [
            '<span class="blue">Guided backprop</span>: highlights all '
            "contributing features. Very similar for cat and dog",
            '<span class="mar">Grad CAM</span>: the cat explanation highlights '
            "the cat regions, not the dog regions, and vice versa. Red: high "
            "score for the class",
        ],
    ),
}

# The four topics of the task description: (name, what the task description
# says, papers, thesis step it relates to).
THEMES: list[tuple[str, str, str, str]] = [
    ("DFER", "Recognizing emotions from faces", "[1] [5]", "Thesis step 1"),
    (
        "Quantization",
        "Reducing numerical precision to decrease model size",
        "[3] [4]",
        "Thesis steps 2, 3",
    ),
    (
        "Mixed precision",
        "Higher precision for selected layers, chosen by a sensitivity measure",
        "[2] [6]",
        "Thesis step 4",
    ),
    (
        "Attribution",
        "Visual explanations of regions that contribute to a prediction",
        "[7]",
        "Thesis steps 2, 3",
    ),
]

# Coverage grid of the seven papers. "yes": the paper does it. "part": it only
# reviews or mentions it. "": it does not. Counted by searching each PDF.
COVERAGE_HEAD: list[str] = [
    "Paper",
    "Emotion task",
    "Quantization",
    "Precision per part",
    "Attribution",
]
COVERAGE_ROWS: list[tuple[str, list[str]]] = [
    ("[1] DFER CLIP", ["yes", "", "", ""]),
    ("[5] Pruning, QAT", ["yes", "yes", "", ""]),
    ("[3] Survey", ["", "part", "part", ""]),
    ("[4] PTQ4ViT", ["", "yes", "part", ""]),
    ("[2] HAWQ", ["", "yes", "yes", ""]),
    ("[6] HAWQ V2", ["", "yes", "yes", ""]),
    ("[7] Grad CAM", ["", "", "", "yes"]),
]
COVERAGE_TAKEAWAYS: list[str] = [
    '<span class="mar">[5]</span> is the only paper here that quantizes an '
    "emotion model: 8 bit, no mixed precision.",
    '<span class="mar">[2]</span> and <span class="mar">[6]</span> choose '
    "precision per part with the Hessian. Attribution does not appear.",
    '<span class="mar">[7]</span> explains decisions with attribution. It has '
    "no quantization.",
]

# Research gaps: (statement, evidence line, paper numbers). Limited to the
# seven papers. Evidence comes from the papers and from searching their text.
GAPS: list[tuple[str, str, str]] = [
    (
        '<span class="mar">None of them</span> uses attribution changes to '
        "choose precision",
        "[7] has no quantization. [2] and [6] use the Hessian, not attribution.",
        "[7] [2] [6]",
    ),
    (
        'Precision per part is <span class="mar">not tested on a video '
        "transformer</span>",
        "[2] and [6]: CIFAR 10, ImageNet and COCO images. The words "
        "transformer and video do not appear.",
        "[2] [6]",
    ),
    (
        'Facial emotion compression: <span class="mar">8 bit only</span>, '
        '<span class="mar">no per class recall</span>',
        "[5]: FP32 to INT8, accuracy, size and FPS. The words recall and "
        "confusion do not appear.",
        "[5]",
    ),
    (
        'Vision transformers: base PTQ loses <span class="mar">over 1% at 8 '
        'bit</span>. DFER CLIP has <span class="mar">no quantization</span>',
        "[4]: on some models. [1]: the word quantization does not appear.",
        "[4] [1]",
    ),
]

# Thesis steps, in the order of the task description: (name, text, papers).
STEPS: list[tuple[str, str, str]] = [
    (
        "Model",
        "An established DFER architecture",
        "Relates to gaps 2, 4",
    ),
    (
        "Uniform",
        "Compare the full-precision model with a uniformly quantized version: "
        "recognition performance and attribution patterns",
        "Relates to gaps 3, 4",
    ),
    (
        "Components",
        "Quantize selected components individually. Quantify the attribution "
        "changes. Relate them to quantization sensitivity",
        "Relates to gap 1",
    ),
    (
        "Compare",
        "Mixed precision that retains higher precision in selected components. "
        "Compare with uniform quantization and sensitivity-guided allocation "
        "under comparable precision budgets",
        "Relates to gaps 1, 2, 3",
    ),
]

TASK_EVALUATION = (
    "Evaluation: WAR, UAR, per-class recall, model size, CPU inference latency. "
    "Component selection: calibration or validation data, independent of the "
    "test set."
)
THESIS_HOOK = (
    "Task description: examining this relationship may provide an alternative "
    "criterion for guiding mixed-precision allocation."
)
STILL_OPEN = (
    "Not yet decided in my project: the DFER model, the dataset, the "
    "sensitivity baseline, the precision levels, what a component is, how "
    "Grad-CAM is applied to video."
)

REFERENCES: list[tuple[str, str, str]] = [
    (
        "1",
        "DFER CLIP. Zhao and Patras, arXiv 2023",
        "arxiv.org/abs/2308.13382",
    ),
    ("2", "HAWQ. Dong et al., ICCV 2019", "arxiv.org/abs/1905.03696"),
    (
        "3",
        "Quantization survey. Li et al., IJCNN 2024",
        "doi.org/10.1109/IJCNN60899.2024.10650109",
    ),
    ("4", "PTQ4ViT. Yuan et al., ECCV 2022", "arxiv.org/abs/2111.12293"),
    (
        "5",
        "Pruning then quantization for FER. Sun et al., Converged Netw. 2023",
        "doi.org/10.23919/ICN.2023.0020",
    ),
    ("6", "HAWQ V2. Dong et al., NeurIPS 2020", "arxiv.org/abs/1911.03852"),
    ("7", "Grad CAM. Selvaraju et al., ICCV 2017", "arxiv.org/abs/1610.02391"),
]
