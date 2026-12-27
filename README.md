# Attribution Guided Mixed Precision Quantization for Dynamic Facial Expression Recognition

Master thesis project.

## Question

Can a change in the heatmap show which parts of an emotion recognition model need higher precision?

## Words

* Quantization: store the model's numbers with fewer bits. The model gets smaller.
* Mixed precision: some parts keep more bits than others.
* Heatmap (Grad CAM): a picture of where the model looked.

## Overview

![Model and method](thesis/architecture.svg)

Editable file: [thesis/architecture.drawio](thesis/architecture.drawio). 8 bit is a proposed setting.

## Steps

1. Run a published model and match its score.
2. Shrink the whole model. Measure score and heatmap changes.
3. Shrink one part at a time. Measure the same.
4. Keep the important parts precise.
5. Compare with uniform and with sensitivity guided quantization.
6. Measure size and CPU speed.

## Status

Data is ready. No results yet.

## Folders

```text
code/      one file for each step
data/      the dataset (not in git)
models/    the downloaded model (not in git)
results/   numbers and figures
thesis/    thesis text and slides
archive/   old work
```

## Setup

```bash
pip install -e ".[dev]"
ruff check . && ruff format . && pyright
```
