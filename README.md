# Attribution Guided Mixed Precision Quantization for Dynamic Facial Expression Recognition

![Python 3.10+, PyTorch, Ruff, Pyright, status writing](thesis/labels.svg)
[![Checks](https://github.com/Srimonchaari/Attribution-Guided-Mixed-Precision-Quantization-for-Dynamic-Facial-Expression-Recognition/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/Srimonchaari/Attribution-Guided-Mixed-Precision-Quantization-for-Dynamic-Facial-Expression-Recognition/actions/workflows/checks.yml)

Our model watches a face video and says which of 7 emotions it sees. We make it smaller.
We test if heatmaps can show which parts of the model must stay precise.

**Master's thesis** by Srimonchaari Padmanabhan Babu, BTU Cottbus-Senftenberg.
**Status, December 2026:** the main tests are done, the writing starts now.

## The answer in 30 seconds

**Question:** when we shrink a model, can heatmaps tell us which parts need more bits?

**Answer: partly. Heatmaps choose as well as the usual way, but not better.** Three reasons:

| | Reason | Proof |
| --- | --- | --- |
| 1 | **Same score** | The difference is 0.00 points, with the same model size. ([Result 1](#1-both-ways-end-with-the-same-score)) |
| 2 | **Same key part** | Both ways find block 1, the most important part. Both ways score 1.35 points higher than 4 random blocks. ([Results 2 to 4](#2-block-1-matters-most)) |
| 3 | **Smaller model** | The model gets about 9 times smaller: from 339.5 MB to 36.2 MB. It loses 3.14 points: UAR goes from 63.31 to 60.17. ([Result 1](#1-both-ways-end-with-the-same-score)) |

**Points** are UAR: the average share of correct answers over the 7 emotions. 100 is best. Mean of 5 test rounds (folds), 11,697 clips.
**Usual way** means score drop: shrink a part and see how much the score falls.

**What does this mean in practice?**

* **Protecting 4 blocks helps.** It wins back 2.75 points compared with 3 bit in every block, for 2.6 MB more.
* **It makes sense only if 44.1 MB is too large.** With 44.1 MB, 4 bit in every block is the better choice (UAR 62.46).
  And if 86.0 MB is small enough, 8 bit keeps almost the full score (UAR 63.23).
* **Smaller is not always faster.** The model is 1.7 to 2.1 times faster on two newer AMD processors, but 6.5 times slower on my Mac.

## Contents

| Click | What you find there |
| --- | --- |
| [How it works](#how-it-works) | The method in 3 steps and one picture |
| [Results](#results) | [1. Same score](#1-both-ways-end-with-the-same-score) · [2. Block 1](#2-block-1-matters-most) · [3. How many blocks](#3-protecting-block-1-alone-brings-back-half-of-the-lost-score) · [4. Better than chance](#4-choosing-is-better-than-chance-because-of-block-1) · [5. Speed](#5-smaller-does-not-always-mean-faster) · [6. Heatmap check](#6-the-heatmaps-show-places-the-model-uses) |
| [Questions people asked](#questions-people-asked) | Short answers, for example: does the mouth get more bits? |
| [The model](#the-model) | The model, the data and the heatmap we use |
| [Limits](#limits) | What we did not test |
| [Papers](#papers) | The papers we read and what we took from each |
| [Does it fit the task?](#does-it-fit-the-task) | Every point of the task sheet and its result |
| [For reviewers](#for-reviewers) | 4 questions for you, and how to check the numbers |
| [More detail](#more-detail) | Words, fold 1, run it yourself, folders |

## How it works

Three words you need:

* **Block:** the model has 16 blocks. The video goes through them one after the other.
* **Bits:** the space for each number in the model. The original has 32 bit. Fewer bits make the model smaller, but less exact.
* **Heatmap:** it shows where in the video the model looks.

The method has three steps:

1. **Test.** Shrink one block of the model at a time. See how much the heatmap changes and how much the score drops.
2. **Choose.** The 4 blocks with the largest change get 4 bit. The other 12 blocks get 3 bit. ([Why 4?](#why-4-blocks))
3. **Compare.** Test every model on clips that were not used to choose the blocks.

![Method in three panels: test every block alone, give the 4 most sensitive blocks more bits, compare on unseen clips](thesis/method_picture.svg)

**Figure 1. The method.** Blue is the heatmap way, orange is the usual way (score drop). T1 to T7 are the points of the task sheet.

## Results

### 1. Both ways end with the same score

<!-- five folds -->
Heatmap way minus score drop way: 0.00 UAR points
(95 percent range -0.45 to 0.47). The range contains 0, so there is no clear winner.

![Score and size of every model, five folds](thesis/graph_five_folds.svg)

<details>
<summary><b>All numbers: WAR, UAR and every fold</b></summary>

Mean of all five folds, 11,697 test clips:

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

</details>

<details>
<summary><b>Recall for each emotion</b></summary>

Correct clips of each emotion in percent, mean of the five folds.

| Model | Happy | Sad | Neutral | Angry | Surprise | Disgust | Fear |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Full model | 92.97 | 77.62 | 74.75 | 76.85 | 60.79 | 17.93 | 42.24 |
| Uniform 8 bit | 92.80 | 77.35 | 75.05 | 77.03 | 61.13 | 16.55 | 42.69 |
| Uniform 4 bit | 91.74 | 77.77 | 71.60 | 78.65 | 59.63 | 12.41 | 45.45 |
| Uniform 3 bit | 81.68 | 81.73 | 61.49 | 76.99 | 37.03 | 6.90 | 56.10 |
| Heatmap way | 86.18 | 82.63 | 66.02 | 78.00 | 53.03 | 9.65 | 45.68 |
| Score drop way | 87.12 | 81.52 | 68.30 | 77.45 | 49.69 | 9.65 | 47.45 |

</details>
<!-- end of five folds -->

### 2. Block 1 matters most

With block 1 at 2 bit the heatmap changes almost completely (0.98 of 1) and the UAR drops by 72 points.
(Fold 1, 350 validation clips.) Both ways protect block 1 in all five folds. They only partly agree on the other three blocks.

![Heatmap change and lost score points for each of the 16 blocks](thesis/graph_two_tests.svg)

<details>
<summary><b>Is a large heatmap change also a large score drop?</b></summary>

Mostly yes at 2 bit, the setting we use to choose.
We put the 16 blocks in order by heatmap change and by score drop and compare the two orders (Spearman, 1 = same order, 0 = no relation).
The mean of the five folds is 0.69 (0.48 to 0.87). At 3 and 4 bit we only tested fold 1. There the match is weaker: 0.20 and 0.45.

</details>

### 3. Protecting block 1 alone brings back half of the lost score

![Score and model size when 0 to 16 blocks have 4 bit](thesis/graph_healing.svg)

#### Why 4 blocks?

It is our own choice. We fixed it before the test. It makes sense for three reasons:

* **Much gain for little space.** 4 blocks need a quarter of the extra space between 3 and 4 bit, and bring back two thirds of the score between them (fold 1, validation clips).
* **We can compare.** With only 1 block both ways choose block 1, so both models would be the same.
* **It is fair.** Both ways protect 4 blocks, so both models have the same size.

4 is not the best number. More blocks give a better score, but a larger model.

<details>
<summary><b>Why does the score sometimes fall when more blocks are protected?</b></summary>

The steps are small. From 10 to 12 blocks we lose 7 of 350 clips, and this can be chance.
More bits bring the model closer to the original, but a close answer can still flip from right to wrong.
So we trust the trend, not a single step.

</details>

### 4. Choosing is better than chance, because of block 1

We also protected 4 random blocks: 50 random sets, 10 in each fold, all 36.2 MB.

![Points won by our way, the usual way and random blocks, with and without block 1](thesis/graph_random_blocks.svg)

| Heatmap way compared with | Difference in UAR | 95 percent range | What it means |
| --- | --- | --- | --- |
| All random sets | +1.35 | 0.76 to 1.97 | Better than chance |
| Only random sets with block 1 | +0.06 | -0.47 to 0.63 | No clear difference |

The score drop way gives the same picture (+1.35 and +0.06).
We added the second comparison after we saw the result.

<details>
<summary><b>More about the random sets</b></summary>

9 of the 50 random sets score as high as the heatmap way or higher. All 9 contain block 1.
We see no clear gain from how the other three blocks are chosen.

</details>

### 5. Smaller does not always mean faster

The speed depends on the processor and on the software.

![Seconds for one video clip on six computers, full model and our model](thesis/graph_cpu_time.svg)

<details>
<summary><b>All CPU times</b></summary>

My Mac (Apple M5), one thread, one clip, median of 12 rounds. The models are really shrunk here:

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

The same test on GitHub's computers, in ms for one clip:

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

</details>

### 6. The heatmaps show places the model uses

We hid parts of the face in 100 training clips. Hiding the places the heatmap marks lowers the model's
confidence by 22 points, hiding random places by 7. So the marked places matter more to the model.

The heatmaps also react when we shrink all blocks (350 validation clips, fold 1).
The mean change is 0.00 at 8 bit, 0.11 at 4 bit and 0.45 at 3 bit.

## Questions people asked

<details>
<summary><b>Do the mouth and the eyes get more bits than the hair?</b></summary>

No. The bits belong to a block, not to a place in the face. Every block works on the whole face.
The heatmap only tells us which block matters: if we shrink a block and the model looks somewhere else, this block is important.

</details>

<details>
<summary><b>How does a heatmap become one number?</b></summary>

The video is cut into 800 small pieces, and the heatmap gives each piece a value: how much did it help the answer?
We compare the 800 values before and after we shrink a block. Heatmap change = 1 minus the correlation.
0 means the model looks at the same places. Near 1 means it looks somewhere else.

</details>

<details>
<summary><b>How is the heatmap made? Does it need training?</b></summary>

No training. We use Grad CAM, a known method. It uses the gradient: if a piece changes a little, how much does the score of the emotion change?
The heatmap covers all 16 frames, not only one. We also checked it by hiding parts of the face ([result 6](#6-the-heatmaps-show-places-the-model-uses)).

</details>

<details>
<summary><b>Why do you test with 2 bit, if the final model has 3 and 4 bit?</b></summary>

2 bit is a stress test, like a crash test for a car. The damage is large, so we see clearly which block is weak.
In the final model block 1 has 4 bit. Block 1 alone at 4 bit changes the heatmap by only 0.06 and costs 0.6 points (fold 1, validation clips).

</details>

<details>
<summary><b>Why a mix of 3 and 4 bit?</b></summary>

4 bit in every block costs little, 3 bit in every block costs a lot. So this is the range where it matters which blocks we protect.

</details>

<details>
<summary><b>Why not remove the unimportant blocks?</b></summary>

That is another method, called pruning. The task is quantization, so every block stays and only gets fewer bits.

</details>

## The model

![The model MAE DFER from face video to 7 emotion scores, and the four steps inside one block](thesis/model_picture.svg)

**Figure 2. The model.** (a) A face video is cut into small pieces (tokens), goes through 16 blocks and ends in 7 scores.
(b) The four steps inside every block, drawn after MAE DFER (Sun et al., 2023). Skip connections and normalization are left out.

| Item | Choice |
| --- | --- |
| Model | [MAE DFER](https://github.com/sunlicai/MAE-DFER), a published video Transformer. We use it as it is and do not train it. |
| Input | 16 face frames, 160 x 160 |
| Data | [DFEW](https://dfew-dataset.github.io/), 11,697 clips, 7 emotions, 5 folds |
| Heatmap | Grad CAM, read after block 15 |

<details>
<summary><b>The face in Figures 1 and 2</b></summary>

The frames and heatmaps are real. The full model says happy (85 %). With only block 1 at 2 bit it says disgust, and the heatmap changes by 0.96.
This is one example, not a test result. The clip is not from DFEW, because DFEW videos may not be published.

Clip: [Smiling](https://commons.wikimedia.org/wiki/File:20140529_-_Smiling.webm) by Clément Bucco-Lechat, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), cut to the face, heatmap added. Figures 1 and 2 have the same licence.

</details>

## Limits

* 4 bit in every block scores 2.29 points higher than the heatmap way, but it needs 44.1 MB, not 36.2 MB.
* The scores come from simulated shrinking: the numbers are rounded, but still stored with 32 bit.
* The published model has already seen our validation clips in its training. The test clips are new to it.
* The random test came after we knew the scores of the two ways. Only 17 of the 50 random sets contain block 1.
* The heatmap is read after block 15. So block 16 can change it only through the gradients, and the heatmap way may rate block 16 too low.
* The usual way is the score drop. We did not compare with HAWQ.
* We tested one model and one dataset, and no Intel processor.

## Papers

Other papers use heatmaps or similar maps to choose the bits. We test this on a video model for emotions.

| Title | Year | What we took from it |
| --- | --- | --- |
| [MAE-DFER: Efficient Masked Autoencoder for Self-supervised Dynamic Facial Expression Recognition](https://arxiv.org/abs/2307.02227) | 2023 | The model, its weights and the scores we compare our run with |
| [DFEW: A Large-Scale Database for Recognizing Dynamic Facial Expressions in the Wild](https://arxiv.org/abs/2008.05924) | 2020 | The videos, the 5 folds and the scores WAR and UAR |
| [Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization](https://arxiv.org/abs/1610.02391) | 2017 | How we make the heatmap |
| [HAWQ: Hessian AWare Quantization of Neural Networks with Mixed-Precision](https://arxiv.org/abs/1905.03696) | 2019 | The basic idea: sensitive parts get more bits |
| [HAWQ-V2: Hessian Aware trace-Weighted Quantization of Neural Networks](https://arxiv.org/abs/1911.03852) | 2020 | Keep the first and the last layer at 8 bit |
| [PTQ4ViT: Post-Training Quantization for Vision Transformers with Twin Uniform Quantization](https://arxiv.org/abs/2111.12293) | 2022 | Shrink a finished Transformer without new training |
| [Quantization Effects on Neural Networks Perception](https://arxiv.org/abs/2403.09939) | 2024 | Shrinking changes the heatmap, and correlation can measure the change |
| [Generalizable Mixed-Precision Quantization via Attribution Rank Preservation](https://arxiv.org/abs/2108.02720) (GMPQ) | 2021 | Heatmaps can help to choose the bits |
| [Mix-QViT: Mixed-Precision Vision Transformer Quantization Driven by Layer Importance and Quantization Sensitivity](https://arxiv.org/abs/2501.06357) | 2025 | Low bits such as 2, 3 and 4 make sense to test in a Transformer |

<details>
<summary><b>Papers we also read</b></summary>

| Title | Year | What we learned |
| --- | --- | --- |
| [Dynamic Network Quantization for Efficient Video Inference](https://arxiv.org/abs/2108.10394) (VideoIQ) | 2021 | Shrinking a video model evenly to 2 bit costs accuracy |
| [Transformer Interpretability Beyond Attention Visualization](https://arxiv.org/abs/2012.09838) | 2021 | Another heatmap method, made for Transformers. We did not use it |
| [Prompting Visual-Language Models for Dynamic Facial Expression Recognition](https://arxiv.org/abs/2308.13382) (DFER-CLIP) | 2023 | Another emotion model for video. We chose MAE-DFER |
| Contemporary Advances in Neural Network Quantization: A Survey (Li et al., IJCNN) | 2024 | Without new training, 8 bit works well and fewer bits can cost a lot |
| A Pruning-then-Quantization Model Compression Framework for Facial Emotion Recognition (Sun et al.) | 2023 | Another way to make an emotion model smaller |
| [Mix-QVLA: Task-Evidence-Aware Mixed-Precision Quantization of Vision-Language-Action Models](https://arxiv.org/abs/2606.19565) | 2026 | A similar idea for robot models: the change of such maps can guide the bits |
| [MixFrag: Fragility-Guided Mixed-Precision Post-Training Quantization for Vision Transformers](https://arxiv.org/abs/2607.28589) | 2026 | Read after our tests, in parts. It also shrinks one part at a time and compares with random |

</details>

<details>
<summary><b>How our work is different from the closest papers</b></summary>

| Paper | What it does | How our work is different |
| --- | --- | --- |
| HAWQ, 2019 | Chooses the bits by a mathematical sensitivity (Hessian) | We use the score drop as sensitivity, which is simpler |
| GMPQ, 2021 | Searches for the bits so that the attribution of the small model stays like the original | We measure the heatmap change of one block at a time, without a search |
| Mix-QViT, 2025 | Chooses the bits by layer importance (LRP) and sensitivity together | We keep the two apart, to compare them |
| Mix-QVLA, 2026 | Uses the change of similar maps, for robot models | We use a video model for emotions |

</details>

## Does it fit the task?

The research question from the task sheet:

> Can quantization-induced attribution changes guide the selection of higher-precision
> model components to improve the accuracy–efficiency trade-off in Dynamic Facial
> Expression Recognition?

Yes, every point of the task sheet (T1 to T7) has a result. The writing is still open.
The task sheet does not name the model, the dataset, the numbers of bits or how to measure sensitivity. These choices are ours. They are proposed and not yet confirmed.

<details>
<summary><b>Every point and where to find the result</b></summary>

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

</details>

## For reviewers

Short on time? [The answer in 30 seconds](#the-answer-in-30-seconds) and Figure 1 are enough.

Your feedback on these questions helps me most:

1. Is the answer clear, and do the numbers support it?
2. Is the comparison between the two ways fair?
3. Which limit is the most serious one, and is one missing?
4. What did you not understand?

Please [open an issue](https://github.com/Srimonchaari/Attribution-Guided-Mixed-Precision-Quantization-for-Dynamic-Facial-Expression-Recognition/issues/new), one for each point.

<details>
<summary><b>Check the numbers yourself, without the data</b></summary>

You need no graphics card. The tests compare this page and the charts with the files in `results/`:

```bash
git clone https://github.com/Srimonchaari/Attribution-Guided-Mixed-Precision-Quantization-for-Dynamic-Facial-Expression-Recognition.git thesis
cd thesis
python3 -m venv .venv && source .venv/bin/activate
pip install torch==2.16.0 pytest==9.2.0 einops==0.8.2 numpy==2.5.5 pillow==13.0.0 matplotlib==3.11.2
pytest code
```

This needs Python 3.14, the version we test with. Some tests are skipped, because the thesis text is not in this repository.

</details>

## More detail

<details>
<summary><b>Words</b></summary>

| Word | Meaning |
| --- | --- |
| Quantization | Store the model's numbers with fewer bits |
| Uniform | Every block gets the same number of bits |
| Mixed precision | Some blocks get more bits than others |
| Block | One of the 16 repeated parts of the model |
| Heatmap (attribution, Grad CAM) | A picture of where the model looked |
| Heatmap change | 1 minus the correlation of two heatmaps. 0 means the same |
| Sensitivity (score drop) | How much the score drops when one block is shrunk |
| Fold | One of the 5 fixed ways to split the data into training and test clips |
| WAR | Share of all clips that are correct |
| UAR | Average share of correct clips over the 7 emotions |

</details>

<details>
<summary><b>Fold 1 in detail</b></summary>

Full model on the 2,341 test clips of fold 1:

| | WAR | UAR |
| --- | --- | --- |
| Our run | 74.97 | 62.20 |
| Authors | 74.88 | 62.59 |

The small models on the same clips:

| Model | Size | WAR | UAR |
| --- | --- | --- | --- |
| Uniform 8 bit | 86.0 MB | 74.93 | 61.65 |
| Uniform 4 bit | 44.1 MB | 74.20 | 61.77 |
| Uniform 3 bit | 33.6 MB | 69.16 | 57.58 |
| Heatmap way | 36.2 MB | 72.32 | 59.98 |
| Score drop way | 36.2 MB | 73.09 | 60.80 |

In fold 1 alone the score drop way is slightly better. Over all five folds this is gone.

</details>

<details>
<summary><b>Run it yourself</b></summary>

The data and the model weights are not in this repository. Ask the [DFEW authors](https://dfew-dataset.github.io/) for the clips.
Take the code and the weights from [MAE DFER](https://github.com/sunlicai/MAE-DFER).

| What | Where to put it |
| --- | --- |
| Face clips | `data/processed/clip_224x224_part_1` to `clip_224x224_part_11` |
| Lists of clips | `data/processed/dfew_fold1_train.csv`, `dfew_fold1_test.csv`, the same for folds 2 to 5 |
| Model code | `models/mae_dfer/` |
| Weights | `models/mae_dfer_dfew_fold1.pth` to `mae_dfer_dfew_fold5.pth` |

The scripts for steps 2 to 5 use the graphics chip of an Apple Mac (`mps`).

```bash
pip install -e ".[dev]"
export FOLD=1                                                         # repeat for 1 to 5
python code/step2_validation_clips.py                                 # set 350 clips aside
python code/step3_one_block.py 2                                      # shrink one block at a time to 2 bit
python code/step1_baseline.py --split test --count 0 --device mps     # full model
python code/step5_test.py                                             # small models
python code/step5_random.py                                           # 10 random sets of 4 blocks
```

After all five folds:

```bash
python code/step5_all_folds.py        # result 1
python code/step5_random_join.py      # result 4
python code/step6_graphs.py           # charts
python code/step6_method_figures.py   # Figures 1 and 2
pytest code                           # are the numbers here the same as in results/?
```

</details>

<details>
<summary><b>Folders</b></summary>

```text
code/      one file for each task
results/   the saved numbers
thesis/    figures and charts
data/      the dataset (not in git)
models/    the model (not in git)
archive/   old work
```

</details>

## Licence

The code has no licence yet. You may read and review it, but please ask before you use it in your own work.
The [DFEW](https://dfew-dataset.github.io/) data and the [MAE DFER](https://github.com/sunlicai/MAE-DFER) model belong to their authors and have their own rules.
