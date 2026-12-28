# Attribution Guided Mixed Precision Quantization for Dynamic Facial Expression Recognition

![Python 3.10+, PyTorch, Ruff, Pyright, status testing](thesis/labels.svg)
[![Checks](https://github.com/Srimonchaari/Attribution-Guided-Mixed-Precision-Quantization-for-Dynamic-Facial-Expression-Recognition/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/Srimonchaari/Attribution-Guided-Mixed-Precision-Quantization-for-Dynamic-Facial-Expression-Recognition/actions/workflows/checks.yml)

**In one line:** make a face emotion video model smaller, and test if heatmaps can show which parts must stay precise.

![Method in three panels: test every block alone, give the 4 most sensitive blocks more bits, compare on unseen clips](thesis/method_picture.svg)

**Figure 1. The method.** (a) We shrink one block to 2 bit and measure how much the heatmap changes and how much the score drops.
(b) The 4 blocks with the largest change get 4 bit, the other 12 get 3 bit. (c) All models are tested on clips that were not used to choose.
Blue is the heatmap way, orange is the usual way. UAR is the mean recall of the 7 emotions. T1 to T7 are the points of the task sheet.

![The model MAE DFER from face video to 7 emotion scores, and the four steps inside one block](thesis/model_picture.svg)

**Figure 2. The model.** (a) A face video is cut into tokens, goes through 16 blocks and ends in 7 scores. The heatmap is read after block 15.
(b) The four steps inside every block. The cube, the regions and the summary tokens follow MAE DFER (Sun et al., 2023). Skip connections and normalization are left out.

The frames and heatmaps in both figures are real. The clip is not from DFEW, because DFEW videos may not be published, and it is not used for any score.
The full model says happy (85 %). With only block 1 at 2 bit it says disgust, and the heatmap changes by 0.96. This is one example, not a test result.
Clip: [Smiling](https://commons.wikimedia.org/wiki/File:20140529_-_Smiling.webm) by Clément Bucco-Lechat, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), cut to the face, heatmap added. Figures 1 and 2 have the same licence.

## Where we are

| Step | What we do | Task sheet | Status |
| --- | --- | --- | --- |
| 0 | Get the data | | Done |
| 1 | Run the full model, score and heatmaps | T1, T2 | Done. Scores: 5 folds, heatmap check: fold 1 |
| 2 | Shrink everything the same way, compare scores and heatmaps | T2 | Done. Scores: 5 folds, heatmaps: fold 1 |
| 3 | Shrink selected blocks one at a time, compare heatmap change with sensitivity | T3 | Done for 5 folds |
| 4 | Keep the important blocks precise | T4 | Done for 5 folds |
| 5 | Compare the three small models at comparable budgets | T5 | Done for 5 folds |
| 6 | Report scores, size and CPU latency, then write | T6 | Scores, size and CPU time done. Writing is next |

T1 to T7 also stand in Figure 1. T7 (choose without test data) holds for steps 3 and 4.

**Result so far:** choosing blocks by heatmap change works as well as choosing by score drop, but not better.
Both keep more of the score than 3 bit in all blocks. We did not test a random choice of blocks yet.

<!-- five folds -->
All five folds, 11,697 test clips, mean of the folds. The rules were fixed
before folds 2 to 5 were tested. In the small models the first and last
layer and the activations have 8 bit. Simulated, sizes are calculated.

| Model | Size | WAR | UAR | UAR in folds 1 to 5 |
| --- | --- | --- | --- | --- |
| Full model, authors |  | 74.43 | 63.41 | 62.59, 61.96, 64.00, 63.07, 65.42 |
| Full model | 339.5 MB | 74.45 | 63.31 | 62.20, 62.05, 63.91, 62.95, 65.42 |
| All blocks 8 bit | 86.0 MB | 74.53 | 63.23 | 61.65, 61.83, 63.96, 62.88, 65.82 |
| All blocks 4 bit | 44.1 MB | 73.87 | 62.46 | 61.77, 61.07, 62.67, 62.19, 64.62 |
| All blocks 3 bit | 33.6 MB | 67.70 | 57.42 | 57.58, 55.69, 56.64, 58.24, 58.93 |
| 4 blocks at 4 bit, chosen by heatmap change | 36.2 MB | 71.25 | 60.17 | 59.98, 58.19, 59.78, 60.79, 62.11 |
| 4 blocks at 4 bit, chosen by score drop | 36.2 MB | 71.40 | 60.17 | 60.80, 58.64, 59.14, 60.26, 62.00 |

UAR by heatmap change minus UAR by score drop: 0.00 points
(95 percent range -0.45 to 0.47). The range contains 0, so there is no clear winner.

![Score and size of every model, five folds](thesis/graph_five_folds.svg)
<!-- end of five folds -->

The recall for each emotion is in [results/step5_all_folds.json](results/step5_all_folds.json).

<details>
<summary><b>Fold 1 in detail</b></summary>

Full model on the 2,341 test clips of fold 1:

| | WAR | UAR |
| --- | --- | --- |
| Our run | 74.97 | 62.20 |
| Authors | 74.88 | 62.59 |

The small models on the same test clips. The first and last layer and the
activations have 8 bit. The shrinking is simulated and the sizes are calculated.

| Model | Size | WAR | UAR |
| --- | --- | --- | --- |
| All blocks 8 bit | 86.0 MB | 74.93 | 61.65 |
| All blocks 4 bit | 44.1 MB | 74.20 | 61.77 |
| All blocks 3 bit | 33.6 MB | 69.16 | 57.58 |
| 4 blocks at 4 bit, chosen by heatmap change | 36.2 MB | 72.32 | 59.98 |
| 4 blocks at 4 bit, chosen by score drop | 36.2 MB | 73.09 | 60.80 |

In fold 1 alone the choice by score drop is slightly better. Over all five folds this is gone.

</details>

Heatmap check on 100 training clips: hiding the red places lowers the model's confidence by
22 points, hiding random places by 7. So the heatmap marks places the model uses.

**Is the small model faster?** It depends on the computer.

![Seconds for one video clip on six computers, full model and our model](thesis/graph_cpu_time.svg)

All models on my Mac: CPU time and size of really shrunk models (Apple M5, one thread, one clip, median of 12 rounds):

| Model | Real size | CPU time |
| --- | --- | --- |
| Full model | 339.5 MB | 229 ms |
| All blocks 8 bit | 89.0 MB | 989 ms |
| All blocks 4 bit | 47.0 MB | 1272 ms |
| All blocks 3 bit | 36.5 MB | 1576 ms |
| 4 blocks at 4 bit, chosen by heatmap change | 39.2 MB | 1499 ms |
| 4 blocks at 4 bit, chosen by score drop | 39.2 MB | 1500 ms |

The small models need much less memory but are slower on this Mac. The tool is
[torchao](https://github.com/pytorch/ao) 0.18.0, built from source for its ARM parts.
The first layer stays at 32 bit in all CPU tests.

The same test on GitHub's computers, in ms for one clip:

| Computer | Tool | Full | 8 bit | 4 bit | 3 bit | By heatmap | By score drop |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Apple M1, shared | torchao | 2318 | 2608 | 3239 | 3734 | 3616 | 3364 |
| ARM Neoverse V3 | torchao | 4288 | 2122 | 4408 | 4843 | 4736 | 4736 |
| AMD EPYC 7763 | OpenVINO | 2324 | 2511 | 2518 | 2489 | 2482 | 2483 |
| AMD EPYC 7763, second run | OpenVINO | 2352 | 2506 | 2517 | 2520 | 2516 | 2509 |
| AMD EPYC 9V74 | OpenVINO | 1954 | 979 | 971 | 944 | 950 | 954 |
| AMD EPYC 9V45 | OpenVINO | 1120 | 677 | 674 | 644 | 656 | 651 |

On the two newer AMD processors and [OpenVINO](https://github.com/openvinotoolkit/openvino) 2026.5.1 the
mixed models are about 1.7 to 2.1 times faster than the full model. On the older AMD 7763 they are a little slower.
So the speed depends on the processor and the tool. These runs use random weights and a random clip, so no DFEW data
leaves my computer. No Intel processor was tested yet.

**How did we find the important blocks?** We shrink one block at a time and measure the damage.
Shrinking block 1 breaks the model. Both ways protect blocks 1 and 14. Their other two blocks differ.

![Heatmap change and lost score points for each of the 16 blocks](thesis/graph_two_tests.svg)

**How much does protecting help?** Half of the lost score comes back with block 1 alone.

![Score when 0, 1, 4 or 16 blocks are protected](thesis/graph_healing.svg)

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
