# Attribution Guided Mixed Precision Quantization for Dynamic Facial Expression Recognition

We make a model smaller that watches a face video and says which of 7 emotions it sees.
This page is for everyone who wants to know if heatmaps can show which parts of such a model must stay precise.

![Python 3.10+, PyTorch, Ruff, Pyright, status writing](thesis/labels.svg)
[![Checks](https://github.com/Srimonchaari/Attribution-Guided-Mixed-Precision-Quantization-for-Dynamic-Facial-Expression-Recognition/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/Srimonchaari/Attribution-Guided-Mixed-Precision-Quantization-for-Dynamic-Facial-Expression-Recognition/actions/workflows/checks.yml)

**Master's thesis** by Srimonchaari Padmanabhan Babu, BTU Cottbus-Senftenberg.
**Status, December 2026:** the main tests are done, the writing starts now.

## The answer in 30 seconds

**Partly. Heatmaps choose as well as the usual way, but not better.** Three reasons:

1. **Same score.** The difference is 0.00 points, with the same model size.
2. **Same key part.** Both ways find block 1, which brings most of the gain. This explains the same score: the other 3 blocks differ, but make [no clear difference](docs/results.md#different-blocks-but-the-same-score-why). Both ways score 1.35 points higher than 4 random blocks.
3. **Smaller model.** The model gets about 9 times smaller: from 339.5 MB to 36.2 MB. It loses 3.14 points: UAR goes from 63.31 to 60.17.

Points are UAR: the average share of correct answers over the 7 emotions. 100 is best.

## Contents

| On this page | More detail |
| --- | --- |
| [The task](#the-task) | [Task sheet (PDF)](docs/task_sheet.pdf) and [every point with its result](docs/results.md#does-it-fit-the-task) |
| [How it works](#how-it-works) | [Questions people asked](docs/questions.md) |
| [Results](#results) | [All results, tables and graphs](docs/results.md) |
| [Limits](#limits) | [All limits](docs/results.md#limits) |
| [Papers](#papers) | [All 16 papers and what we took](docs/papers.md) |
| [Feedback](#feedback) | [Run and check it yourself](docs/run.md) |

## The task

The research question is in the box:

<a href="docs/task_sheet.pdf"><img src="docs/task_sheet_page_1.png" width="620" alt="Page 1 of the task sheet. In the box: Can quantization-induced attribution changes guide the selection of higher-precision model components to improve the accuracy–efficiency trade-off in Dynamic Facial Expression Recognition?"></a>

**In simple words:** when we give one part of the model fewer bits, other places in the video may count most for its answer. Can this change tell us which parts need more bits?

## How it works

* **Block:** the model has 16 blocks. The video goes through them one after the other.
* **Bits:** the space for each number in the model. Fewer bits make the model smaller, but less exact.
* **Heatmap:** it shows which places in the video count most for the model's answer.

The method has three steps:

1. **Test.** Shrink one block at a time. Measure how much the heatmap changes (our way) and how much the score drops (usual way).
2. **Choose.** The 4 blocks with the largest change get 4 bit, the other 12 get 3 bit. ([Why 4?](docs/results.md#why-4-blocks))
3. **Compare.** Test every model on clips that were not used to choose the blocks.

![Method in three panels: test every block alone, give the 4 most sensitive blocks more bits, compare on unseen clips](thesis/method_picture.svg)

**Figure 1. The method.** Blue is the heatmap way, orange is the usual way. T1 to T7 are the [points of the task sheet](docs/results.md#does-it-fit-the-task).
The face is from a [free clip](docs/results.md#what-we-use), not from the dataset.

## Results

**Table 1. Score and size.** Mean of 5 folds (test rounds), 11,697 test clips. WAR is the share of all clips that are correct.

| Model | Size in MB | WAR | UAR |
| --- | ---: | ---: | ---: |
| Full model, 32 bit | 339.5 | 74.45 | 63.31 |
| 8 bit in every block | 86.0 | 74.53 | 63.23 |
| 4 bit in every block | 44.1 | 73.87 | 62.46 |
| **Heatmap way** | **36.2** | **71.25** | **60.17** |
| **Usual way (score drop)** | **36.2** | **71.40** | **60.17** |
| 3 bit in every block | 33.6 | 67.70 | 57.42 |

**What does this mean?**

* **Protecting 4 blocks helps.** It wins back 2.75 points compared with 3 bit in every block, for 2.6 MB more.
* **It makes sense only if 44.1 MB is too large.** With 44.1 MB, 4 bit in every block is the better choice (UAR 62.46).
  And if 86.0 MB is small enough, 8 bit keeps almost the full score (UAR 63.23).
* **Smaller does not always mean faster.** Fewer bits save memory. The speed depends on the processor: 1.7 to 2.1 times faster on two newer AMD processors, but 6.5 times slower on my Mac. [Why?](docs/results.md#why-can-a-smaller-model-be-slower)

![Score and model size when 0 to 16 blocks have 4 bit](thesis/graph_healing.svg)

**Figure 2. How many blocks?** The first block helps most. Fold 1, 350 validation clips. The model saw these clips in its training, so the scores are higher than in the real test. The score axis starts at 68.

![Points won by our way, the usual way and random blocks, with and without block 1](thesis/graph_random_blocks.svg)

**Figure 3. Is it better than chance?** Yes, because of block 1. Mean of 5 folds, 11,697 test clips, 50 random sets. All these models have 36.2 MB.

Make Table 1 with `python code/step5_all_folds.py` and the figures with `python code/step6_graphs.py`. [All commands](docs/run.md)

## Limits

* We tested one model ([MAE DFER](https://github.com/sunlicai/MAE-DFER)) and one dataset ([DFEW](https://dfew-dataset.github.io/)). So the result is true for this case. We do not know yet if it is the same for other models or data.
* The scores come from simulated shrinking: the numbers are rounded, but still stored with 32 bit.
* The usual way is the score drop. We did not run HAWQ, a known method that finds sensitive parts with a mathematical measure. [What is HAWQ?](docs/questions.md#what-is-hawq-and-did-you-use-it)
* The task sheet does not name the model, the dataset, the bits or how to measure sensitivity. These are our choices, not yet confirmed.

## Papers

**Table 2. The most important papers.** [All 16 papers](docs/papers.md)

| Title | Year | What we took from it |
| --- | --- | --- |
| [MAE-DFER: Efficient Masked Autoencoder for Self-supervised Dynamic Facial Expression Recognition](https://arxiv.org/abs/2307.02227) | 2023 | The model and its weights |
| [DFEW: A Large-Scale Database for Recognizing Dynamic Facial Expressions in the Wild](https://arxiv.org/abs/2008.05924) | 2020 | The videos and the 5 folds |
| [Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization](https://arxiv.org/abs/1610.02391) | 2017 | How we make the heatmap |
| [HAWQ: Hessian AWare Quantization of Neural Networks with Mixed-Precision](https://arxiv.org/abs/1905.03696) | 2019 | Sensitive parts get more bits |
| [Generalizable Mixed-Precision Quantization via Attribution Rank Preservation](https://arxiv.org/abs/2108.02720) (GMPQ) | 2021 | Heatmaps can help to choose the bits |

## Feedback

Your feedback helps me. Please [open an issue](https://github.com/Srimonchaari/Attribution-Guided-Mixed-Precision-Quantization-for-Dynamic-Facial-Expression-Recognition/issues/new), one for each point:

1. Is the answer clear, and do the numbers support it?
2. Is the comparison between the two ways fair?
3. Which limit is the most serious one, and is one missing?
4. What did you not understand?

## Licence

The code has no licence yet. You may read and review it, but please ask before you use it in your own work.
The DFEW data and the MAE DFER model belong to their authors and have their own rules. Figure 1 is [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
