# Attribution Guided Mixed Precision Quantization for Dynamic Facial Expression Recognition

Master thesis. The aim is to make a video emotion model smaller without losing what matters.

**Status:** planning is done and the data is ready. There is no code and there are no results yet.

## The problem

* A model can recognise emotions in face videos, but it is large and slow.
* Quantization makes it smaller. It can also make it worse at subtle expressions.
* Some parts of the model may suffer more than others.
* So we need a good way to pick the parts that keep high precision.

## Research question

> Can quantization-induced attribution changes guide the selection of higher-precision
> model components to improve the accuracy–efficiency trade-off in Dynamic Facial
> Expression Recognition?

In simple words: if the model starts looking at the wrong place after shrinking one part,
should that part stay precise?

## Words used here

| Word | Meaning |
| --- | --- |
| Quantization | Store the model's numbers with fewer bits |
| Full precision | The original model, not shrunk |
| Uniform | Every part gets the same number of bits |
| Mixed precision | Some parts get more bits than others |
| Block | One of the 16 repeated parts of the model |
| Attribution (Grad CAM) | A heatmap of where the model looked |
| Sensitivity | How much the score drops when one part is shrunk |
| WAR | Share of all clips that are correct |
| UAR | Recall of each emotion, then the average. Rare emotions count as much as common ones |

## Method

![The model and the six steps](thesis/architecture.svg)

Read it from top to bottom. An editable copy is in
[thesis/architecture.drawio](thesis/architecture.drawio).

| Step | What happens | Why | Status |
| --- | --- | --- | --- |
| 1 | Run the full precision model | It is the reference for scores and heatmaps | Not started |
| 2 | Shrink the whole model | Shows what is lost with the simple approach | Not started |
| 3 | Shrink one block at a time | Shows which block causes the loss | Not started |
| 4 | Build two mixed precision models | One from heatmap change (ours), one from sensitivity | Not started |
| 5 | Compare at the same precision budget | A fair comparison needs equal budgets | Not started |
| 6 | Report scores, size and CPU latency | Shows the trade off between quality and cost | Not started |

Two settings are proposed and not final: 8 bit, and accuracy drop as the sensitivity measure.

## Model and data

| Item | Choice | Note |
| --- | --- | --- |
| Model | [MAE DFER](https://github.com/sunlicai/MAE-DFER) | Published video Transformer. Proposed, not downloaded yet |
| Input | 16 face frames, 160 x 160 | |
| Data | [DFEW](https://dfew-dataset.github.io/) | 11,697 labelled clips, 7 emotions, 5 folds |

The data and the model weights are **not** in this repository.
Ask the DFEW authors for access.

## Rules for a fair result

1. Choose blocks with validation or calibration clips only.
2. Use test clips only for the final numbers.
3. Compare all methods at the same precision budget.
4. Use the same splits, seeds and preprocessing for all methods.
5. Every number comes from a saved result file.
6. A negative result is also a result.

## Open risks

* Grad CAM was made for image models with convolutions. It must be checked on a video Transformer.
* The published model was trained on the training folds. Validation clips taken from there are not new to it.

## Folders

```text
code/      one file for each step (empty for now)
data/      the dataset (not in git)
models/    the downloaded model (not in git)
results/   numbers and figures
thesis/    diagram, slide style and later the thesis text
archive/   old work
```

## Setup

The development tools can be installed like this:

```bash
pip install -e ".[dev]"
ruff check . && ruff format . && pyright
```
