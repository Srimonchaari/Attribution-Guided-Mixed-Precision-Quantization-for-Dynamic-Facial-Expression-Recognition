# Attribution Guided Mixed Precision Quantization for Dynamic Facial Expression Recognition

![Python 3.10+, PyTorch, Ruff, Pyright, status testing](thesis/labels.svg)
[![Checks](https://github.com/Srimonchaari/Attribution-Guided-Mixed-Precision-Quantization-for-Dynamic-Facial-Expression-Recognition/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/Srimonchaari/Attribution-Guided-Mixed-Precision-Quantization-for-Dynamic-Facial-Expression-Recognition/actions/workflows/checks.yml)

**In one line:** make a face emotion video model smaller, and test if heatmaps can show which parts must stay precise.

![How the thesis works, steps T1 to T7](thesis/method_picture.svg)

## Where we are

| Step | What we do | Task sheet | Status |
| --- | --- | --- | --- |
| 0 | Get the data | | Done |
| 1 | Run the full model, score and heatmaps | T1, T2 | Done for fold 1 |
| 2 | Shrink everything the same way, compare scores and heatmaps | T2 | Done for fold 1 |
| 3 | Shrink selected blocks one at a time, compare heatmap change with sensitivity | T3 | Done for fold 1 |
| 4 | Keep the important blocks precise | T4 | Done for fold 1 |
| 5 | Compare the three small models at comparable budgets | T5 | First result for fold 1 |
| 6 | Report scores, size and CPU latency, then write | T6 | Started |

T1 to T7 are the numbers in the picture. T7 (choose without test data) holds for steps 3 and 4.
Step 1, full model on the 2,341 test clips of fold 1:

| | WAR | UAR |
| --- | --- | --- |
| Our run | 74.97 | 62.20 |
| Authors | 74.88 | 62.59 |

Heatmap check on 100 training clips: hiding the red places lowers the model's confidence by
22 points, hiding random places by 7. So the heatmap marks places the model uses.

First comparison of small models on the same test clips (step 5). The first and last layer and the
activations have 8 bit. The shrinking is simulated and the sizes are calculated.

| Model | Size | WAR | UAR |
| --- | --- | --- | --- |
| All blocks 8 bit | 86.0 MB | 74.93 | 61.65 |
| All blocks 4 bit | 44.1 MB | 74.20 | 61.77 |
| All blocks 3 bit | 33.6 MB | 69.16 | 57.58 |
| 4 blocks at 4 bit, chosen by heatmap change | 36.2 MB | 72.32 | 59.98 |
| 4 blocks at 4 bit, chosen by score drop | 36.2 MB | 73.09 | 60.80 |

One fold only. Here the choice by score drop is slightly better.

CPU time and size of really shrunk models (Apple M5, one thread, one clip, median of 12 rounds):

| Model | Real size | CPU time |
| --- | --- | --- |
| Full model | 339.5 MB | 229 ms |
| All blocks 8 bit | 89.0 MB | 989 ms |
| All blocks 4 bit | 47.0 MB | 1272 ms |
| All blocks 3 bit | 36.5 MB | 1576 ms |
| 4 blocks at 4 bit, chosen by heatmap change | 39.2 MB | 1499 ms |
| 4 blocks at 4 bit, chosen by score drop | 39.2 MB | 1500 ms |

The small models need much less memory but are slower here. This is one computer and one tool
([torchao](https://github.com/pytorch/ao) 0.18.0, built from source for its ARM parts). The first layer stays at 32 bit in this test.

The recall for each emotion is in [results/step5_test.json](results/step5_test.json).

![Size and UAR of the small models on the test clips](thesis/graph_size_and_score.svg)

How the blocks were chosen, with validation clips only:

![Heatmap change and UAR drop for each block at 2 bit](thesis/graph_heatmap_and_score.svg)

![UAR after each block upgraded from 3 to 4 bit](thesis/graph_healing.svg)

The graphs are drawn from the files in results/ by code/step6_graphs.py. No values are estimated by hand.

## Research question

> Can quantization-induced attribution changes guide the selection of higher-precision
> model components to improve the accuracy–efficiency trade-off in Dynamic Facial
> Expression Recognition?

In simple words: after we shrink one block, the model may look at the wrong place.
Can that tell us which blocks to keep precise?

## More detail

<details>
<summary><b>Words</b></summary>

| Word | Meaning |
| --- | --- |
| Quantization | Store the model's numbers with fewer bits |
| Uniform | Every part gets the same number of bits |
| Mixed precision | Some parts get more bits than others |
| Block | One of the 16 repeated parts of the model |
| Heatmap (Grad CAM) | A picture of where the model looked |
| Sensitivity | How much the score drops when one part is shrunk |
| WAR | Share of all clips that are correct |
| UAR | Average over the emotions, so rare emotions count too |

</details>

<details>
<summary><b>Model and data</b></summary>

| Item | Choice |
| --- | --- |
| Model | [MAE DFER](https://github.com/sunlicai/MAE-DFER), a published video Transformer (proposed) |
| Input | 16 face frames, 160 x 160 |
| Data | [DFEW](https://dfew-dataset.github.io/), 11,697 labelled clips, 7 emotions, 5 folds |

The data and the model weights are not in this repository. Ask the DFEW authors for access.

Proposed and not final (marked * in the picture or not named in the task sheet): the model, the dataset, the bit numbers, and score drop as the sensitivity measure. The tests use 4 bit for the chosen blocks, 3 bit for the others and 8 bit for the first and last layer.

</details>

<details>
<summary><b>Rules for a fair result</b></summary>

1. Choose blocks with validation or calibration clips only.
2. Use test clips only for the final numbers.
3. Compare all methods at the same precision budget.
4. Use the same splits, seeds and preprocessing.
5. Report WAR, UAR, per class recall, model size and CPU latency.
6. Every number comes from a saved result file.
7. A negative result is also a result.

</details>

<details>
<summary><b>Open risks</b></summary>

* Grad CAM was made for image models. It must be checked on a video Transformer.
* The published model was trained on the training folds. Validation clips taken from there are not new to it.

</details>

<details>
<summary><b>Folders and setup</b></summary>

```text
code/      one file for each step
data/      the dataset (not in git)
models/    the downloaded model (not in git)
results/   numbers and figures
thesis/    picture, slide style and later the thesis text
archive/   old work
```

```bash
pip install -e ".[dev]"
ruff check . && ruff format . && pyright
```

</details>
