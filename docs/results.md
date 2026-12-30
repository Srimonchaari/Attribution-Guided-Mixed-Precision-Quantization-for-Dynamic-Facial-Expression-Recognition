# Results

[Back to the README](../README.md)

All tests and all numbers. The short version is in the README.

| Click | What you find there |
| --- | --- |
| [What we use](#what-we-use) | The model, the data and the heatmap |
| [1. Same score](#1-both-ways-end-with-the-same-score) | The main result on all test clips |
| [2. Block 1](#2-block-1-matters-most) | Which block is the most important one |
| [3. How many blocks](#3-protecting-block-1-alone-brings-back-half-of-the-lost-score) | Score, size and why we chose 4 blocks |
| [4. Better than chance](#4-choosing-is-better-than-chance-because-of-block-1) | Our choice against random blocks |
| [5. Speed](#5-smaller-does-not-always-mean-faster) | Six computers |
| [6. Heatmap check](#6-the-heatmaps-show-places-the-model-uses) | Are the heatmaps right? |
| [Limits](#limits) | What we did not test |
| [Does it fit the task?](#does-it-fit-the-task) | Every point of the task sheet |

## What we use

![The model MAE DFER from face video to 7 emotion scores, and the four steps inside one block](../thesis/model_picture.svg)

**Figure R1. The model.** (a) A face video is cut into small pieces (tokens), goes through 16 blocks and ends in 7 scores.
(b) The four steps inside every block, drawn after MAE DFER (Sun et al., 2023). Skip connections and normalization are left out.

**Table R1. What we use.**

| Item | Choice |
| --- | --- |
| Model | [MAE DFER](https://github.com/sunlicai/MAE-DFER), a published video Transformer. We use it as it is and do not train it. |
| Input | 16 face frames, 160 x 160 |
| Data | [DFEW](https://dfew-dataset.github.io/), 11,697 clips, 7 emotions, 5 folds |
| Heatmap | Grad CAM, read after block 15 |

### The face in Figure 1 of the README and Figure R1

The frames and heatmaps are real. The full model says happy (85 %). With only block 1 at 2 bit it says disgust, and the heatmap changes by 0.96.
This is one example, not a test result. The clip is not from DFEW, because DFEW videos may not be published.

Clip: [Smiling](https://commons.wikimedia.org/wiki/File:20140529_-_Smiling.webm) by Clément Bucco-Lechat, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), cut to the face, heatmap added. Figure 1 of the README and Figure R1 have the same licence.

## 1. Both ways end with the same score

<!-- five folds -->
Heatmap way minus score drop way: 0.00 UAR points
(95 percent range -0.45 to 0.47). The range contains 0, so there is no clear winner.

![Score and size of every model, five folds](../thesis/graph_five_folds.svg)

**Figure R2. Score and size.** Mean of 5 folds, 11,697 test clips. The shrinking is simulated.

**Table R2. All scores.** Mean of all five folds, 11,697 test clips.

| Model | Size | WAR | UAR | UAR in folds 1 to 5 |
| --- | --- | --- | --- | --- |
| Full model, authors |  | 74.43 | 63.41 | 62.59, 61.96, 64.00, 63.07, 65.42 |
| Full model | 339.5 MB | 74.45 | 63.31 | 62.20, 62.05, 63.91, 62.95, 65.42 |
| Uniform 8 bit | 86.0 MB | 74.53 | 63.23 | 61.65, 61.83, 63.96, 62.88, 65.82 |
| Uniform 4 bit | 44.1 MB | 73.87 | 62.46 | 61.77, 61.07, 62.67, 62.19, 64.62 |
| Uniform 3 bit | 33.6 MB | 67.70 | 57.42 | 57.58, 55.69, 56.64, 58.24, 58.93 |
| Heatmap way | 36.2 MB | 71.25 | 60.17 | 59.98, 58.19, 59.78, 60.79, 62.11 |
| Score drop way | 36.2 MB | 71.40 | 60.17 | 60.80, 58.64, 59.14, 60.26, 62.00 |

The first and last layer and the activations have 8 bit in every small model.
The sizes are calculated. We fixed the rules before we tested folds 2 to 5.

**Table R3. Recall:** correct clips of each emotion in percent, 5 folds.

| Model | Happy | Sad | Neutral | Angry | Surprise | Disgust | Fear |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Full model | 92.97 | 77.62 | 74.75 | 76.85 | 60.79 | 17.93 | 42.24 |
| Uniform 8 bit | 92.80 | 77.35 | 75.05 | 77.03 | 61.13 | 16.55 | 42.69 |
| Uniform 4 bit | 91.74 | 77.77 | 71.60 | 78.65 | 59.63 | 12.41 | 45.45 |
| Uniform 3 bit | 81.68 | 81.73 | 61.49 | 76.99 | 37.03 | 6.90 | 56.10 |
| Heatmap way | 86.18 | 82.63 | 66.02 | 78.00 | 53.03 | 9.65 | 45.68 |
| Score drop way | 87.12 | 81.52 | 68.30 | 77.45 | 49.69 | 9.65 | 47.45 |
<!-- end of five folds -->

## 2. Block 1 matters most

With block 1 at 2 bit the heatmap changes almost completely (0.98 of 1) and the UAR drops by 72 points.
(Fold 1, 350 validation clips.) Both ways protect block 1 in all five folds. They only partly agree on the other three blocks.

![Heatmap change and lost score points for each of the 16 blocks](../thesis/graph_two_tests.svg)

**Figure R3. One block at 2 bit, the other 15 normal.** Fold 1, 350 validation clips. Blue and orange: the 4 blocks each way protects.
Heatmap change: 0 is the same picture, 1 a completely different one. Blocks 11 and 12 lose the same number of points, so the drop in confidence decides between them.

**Table R4. The 4 blocks each way chooses.**

| Fold | Heatmap way | Score drop way | Blocks in both |
| --- | --- | --- | --- |
| 1 | 1, 3, 14, 15 | 1, 12, 14, 16 | 2 |
| 2 | 1, 3, 14, 15 | 1, 12, 14, 16 | 2 |
| 3 | 1, 3, 14, 15 | 1, 12, 14, 16 | 2 |
| 4 | 1, 3, 14, 15 | 1, 12, 13, 16 | 1 |
| 5 | 1, 3, 14, 15 | 1, 12, 14, 15 | 3 |

### Different blocks, but the same score. Why?

Both ways choose block 1, and block 1 brings most of the gain.
Random sets with block 1 score almost the same as our choice ([result 4](#4-choosing-is-better-than-chance-because-of-block-1)). So the other three blocks make no clear difference.

### Does each way have only one solution?

With the same clips, yes: each way always gives the same 4 blocks. With other clips the choice can change.
So we drew the 350 validation clips again, 2,000 times in each fold, and let each way choose again.

**Table R5. How often is the choice the same with other clips?** Mean of 5 folds.

| Way | Same 4 blocks again | Same 4 blocks as the heatmap way | With block 1 |
| --- | --- | --- | --- |
| Heatmap way | 99.9 % | | 100.0 % |
| Score drop way | 25.8 % | 2.3 % | 100.0 % |
| Confidence drop only | 65.4 % | 0.0 % | 100.0 % |

The heatmap way is more stable. This does not make it better: the score is the same.
One likely reason: the score only counts right and wrong clips, and the heatmap change is a finer measure.
We added this check after a review, when we already knew the results.

### Is a large heatmap change also a large score drop?

Mostly yes at 2 bit, the setting we use to choose.
We put the 16 blocks in order by heatmap change and by score drop and compare the two orders (Spearman, 1 = same order, 0 = no relation).
The mean of the five folds is 0.69 (0.48 to 0.87). At 3 and 4 bit we only tested fold 1. There the match is weaker: 0.20 and 0.45.

## 3. Protecting block 1 alone brings back half of the lost score

![Score and model size when 0 to 16 blocks have 4 bit](../thesis/graph_healing.svg)

**Figure R4. Score and size when 0 to 16 blocks have 4 bit.** The other blocks have 3 bit. The block with the largest heatmap change comes first.
Fold 1, 350 validation clips. The model saw these clips in its training, so the scores are higher than in the real test. The score axis starts at 68.

### Why 4 blocks?

It is our own choice. We fixed it before the test. It makes sense for three reasons:

* **Much gain for little space.** 4 blocks need a quarter of the extra space between 3 and 4 bit, and bring back two thirds of the score between them (fold 1, validation clips).
* **We can compare.** With only 1 block both ways choose block 1, so both models would be the same.
* **It is fair.** Both ways protect 4 blocks, so both models have the same size.

4 is not the best number. More blocks give a better score, but a larger model.

### Why does the score sometimes fall when more blocks are protected?

The steps are small. From 10 to 12 blocks we lose 7 of 350 clips, and this can be chance.
More bits bring the model closer to the original, but a close answer can still flip from right to wrong.
So we trust the trend, not a single step.

## 4. Choosing is better than chance, because of block 1

We also protected 4 random blocks: 50 random sets, 10 in each fold, all 36.2 MB.

![Points won by our way, the usual way and random blocks, with and without block 1](../thesis/graph_random_blocks.svg)

**Figure R5. Points won compared with 3 bit in every block.** Mean of 5 folds, 11,697 test clips, 50 random sets. All these models have 36.2 MB.

**Table R6. Our choice against random blocks, in UAR points.**

| Heatmap way compared with | Difference in UAR | 95 percent range | What it means |
| --- | --- | --- | --- |
| All random sets | +1.35 | 0.76 to 1.97 | Better than chance |
| Only random sets with block 1 | +0.06 | -0.47 to 0.63 | No clear difference |

The score drop way gives the same picture (+1.35 and +0.06).
We added the second comparison after we saw the result.

### More about the random sets

9 of the 50 random sets score as high as the heatmap way or higher. All 9 contain block 1.
We see no clear gain from how the other three blocks are chosen.

## 5. Smaller does not always mean faster

The speed depends on the processor and on the software.

![Seconds for one video clip on six computers, full model and our model](../thesis/graph_cpu_time.svg)

**Figure R6. Time for one video clip.** One processor thread, median of 12 rounds. AMD: OpenVINO, the others: torchao.
All computers except the M5 use random weights.

### Why can a smaller model be slower?

Size is the space the numbers need. Speed is how fast the processor can calculate with them. These are two different things.
The likely reasons for our times, which we did not test directly:

* **Unpacking.** The small numbers must be unpacked before the processor can use them. This costs time.
* **Newer AMD processors** have [special commands for 8 bit numbers](https://hc2023.hotchips.org/assets/program/conference/day1/CPU1/HC_Zen4_Epyc_Final_20230825%20-%20Embargoed%20until%20Aug%2029%202023.pdf) (VNNI). The older AMD 7763 does not have them.
* **My Mac** is already very fast with 32 bit numbers, so the small model has little to win and still pays for the unpacking.

Compare the full and the small model on the same computer only, because the computers use different tools.

### All CPU times

**Table R7. My Mac (Apple M5).** One thread, one clip, median of 12 rounds. The models are really shrunk here.

| Model | Real size | CPU time |
| --- | --- | --- |
| Full model | 339.5 MB | 229 ms |
| Uniform 8 bit | 89.0 MB | 989 ms |
| Uniform 4 bit | 47.0 MB | 1272 ms |
| Uniform 3 bit | 36.5 MB | 1576 ms |
| Heatmap way | 39.2 MB | 1499 ms |
| Score drop way | 39.2 MB | 1500 ms |

These sizes are a little larger than in result 1, mainly because the first layer stays at 32 bit in all CPU tests.
The tool is [torchao](https://github.com/pytorch/ao) 0.18.0, built from source for its ARM parts.

**Table R8. The same test on GitHub's computers,** in ms for one clip.

| Computer | Tool | Full | Uniform 8 bit | Uniform 4 bit | Uniform 3 bit | Heatmap way | Score drop way |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Apple M1, shared | torchao | 2318 | 2608 | 3239 | 3734 | 3616 | 3364 |
| ARM Neoverse V3 | torchao | 4288 | 2122 | 4408 | 4843 | 4736 | 4736 |
| AMD EPYC 7763 | OpenVINO | 2324 | 2511 | 2518 | 2489 | 2482 | 2483 |
| AMD EPYC 7763, second run | OpenVINO | 2352 | 2506 | 2517 | 2520 | 2516 | 2509 |
| AMD EPYC 9V74 | OpenVINO | 1954 | 979 | 971 | 944 | 950 | 954 |
| AMD EPYC 9V45 | OpenVINO | 1120 | 677 | 674 | 644 | 656 | 651 |

OpenVINO is version [2026.5.1](https://github.com/openvinotoolkit/openvino). On the older AMD 7763 the small models are a little slower.
These runs use random weights and a random clip, so no DFEW data leaves my computer.

## 6. The heatmaps show places the model uses

We hid parts of the face in 100 training clips. Hiding the places the heatmap marks lowers the model's
confidence by 22 points, hiding random places by 7. So the marked places matter more to the model.

The heatmaps also react when we shrink all blocks (350 validation clips, fold 1).
The mean change is 0.00 at 8 bit, 0.11 at 4 bit and 0.45 at 3 bit.

## Limits

* 4 bit in every block scores 2.29 points higher than the heatmap way, but it needs 44.1 MB, not 36.2 MB.
* The scores come from simulated shrinking: the numbers are rounded, but still stored with 32 bit.
* The published model has already seen our validation clips in its training. The test clips are new to it.
* The random test came after we knew the scores of the two ways. Only 17 of the 50 random sets contain block 1.
* The heatmap is read after block 15. So block 16 can change it only through the gradients, and the heatmap way may rate block 16 too low.
* The usual way is the score drop. We did not compare with HAWQ.
* We tested one model and one dataset, and no Intel processor.

## Does it fit the task?

This is the [task sheet](task_sheet.pdf).

Yes, every point of the task sheet (T1 to T7) has a result. The writing is still open.
The task sheet does not name the model, the dataset, the numbers of bits or how to measure sensitivity. These choices are ours. They are proposed and not yet confirmed.

### Every point and where to find the result

**Table R9. The task sheet, point by point.**

| Step | Task sheet | What the task asks | What we did | Status |
| --- | --- | --- | --- | --- |
| 1 | T1 | Use an established model | MAE DFER, unchanged. Our score is close to the authors' ([result 1](#1-both-ways-end-with-the-same-score)) | Done. Scores: 5 folds, heatmap check: fold 1 |
| 2 | T2 | Compare the full model with a uniformly shrunk one, score and heatmaps | 8, 4 and 3 bit ([result 1](#1-both-ways-end-with-the-same-score), [result 6](#6-the-heatmaps-show-places-the-model-uses)) | Done. Scores: 5 folds, heatmaps: fold 1 |
| 3 | T3 | Shrink parts one at a time, compare heatmap change with sensitivity | All 16 blocks ([result 2](#2-block-1-matters-most)) | Done for 5 folds |
| 4 | T4 | Keep selected parts more precise | 4 blocks at 4 bit, 12 at 3 bit | Done for 5 folds |
| 5 | T5 | Compare with uniform and sensitivity guided at comparable budgets | 36.2 MB for both ways, 33.6 MB for uniform 3 bit ([result 1](#1-both-ways-end-with-the-same-score)) | Done for 5 folds. Extra check with random blocks done |
| 6 | T6 | Report WAR, UAR, recall for each emotion, size and CPU time | All five ([result 1](#1-both-ways-end-with-the-same-score), [result 5](#5-smaller-does-not-always-mean-faster)) | Scores, size and CPU time done. Writing is next |
| all | T7 | Choose the parts without test data | 350 validation clips in each fold | Done |

**Extra:** the test with random blocks ([result 4](#4-choosing-is-better-than-chance-because-of-block-1)) is not in the task sheet. It checks if choosing helps at all.

## Fold 1 in detail

**Table R10. Full model** on the 2,341 test clips of fold 1.

| | WAR | UAR |
| --- | --- | --- |
| Our run | 74.97 | 62.20 |
| Authors | 74.88 | 62.59 |

**Table R11. The small models** on the same clips.

| Model | Size | WAR | UAR |
| --- | --- | --- | --- |
| Uniform 8 bit | 86.0 MB | 74.93 | 61.65 |
| Uniform 4 bit | 44.1 MB | 74.20 | 61.77 |
| Uniform 3 bit | 33.6 MB | 69.16 | 57.58 |
| Heatmap way | 36.2 MB | 72.32 | 59.98 |
| Score drop way | 36.2 MB | 73.09 | 60.80 |

In fold 1 alone the score drop way is slightly better. Over all five folds this is gone.
