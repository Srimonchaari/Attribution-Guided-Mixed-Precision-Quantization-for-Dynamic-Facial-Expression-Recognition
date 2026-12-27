# Attribution Guided Mixed Precision Quantization for Dynamic Facial Expression Recognition

![Python 3.10+, PyTorch planned, Ruff, Pyright, status planning](thesis/labels.svg)

**In one line:** make a face emotion video model smaller, and test if heatmaps can show which parts must stay precise.

![How the thesis works, steps T1 to T7](thesis/method_steps.svg)

## Where we are

| Step | What we do | Task sheet | Status |
| --- | --- | --- | --- |
| 0 | Get the data | | Done |
| 1 | Run the full model, score and heatmaps | T1, T2 | Done for fold 1 |
| 2 | Shrink everything the same way, compare scores and heatmaps | T2 | Started |
| 3 | Shrink selected blocks one at a time, compare heatmap change with sensitivity | T3 | Not started |
| 4 | Keep the important blocks precise | T4 | Not started |
| 5 | Compare the three small models at comparable budgets | T5 | Not started |
| 6 | Report scores, size and CPU latency, then write | T6 | Not started |

T1 to T7 are the numbers in the picture. T7 (choose without test data) holds for steps 3 and 4.
Step 1, full model on the 2,341 test clips of fold 1:

| | WAR | UAR |
| --- | --- | --- |
| Our run | 74.97 | 62.20 |
| Authors | 74.88 | 62.59 |

Heatmap check on 100 training clips: hiding the red places lowers the model's confidence by
22 points, hiding random places by 7. So the heatmap marks places the model uses.

Nothing is shrunk yet.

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

Proposed and not final (marked * in the picture or not named in the task sheet): the model, the dataset, 8 bit, and score drop as the sensitivity measure.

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
