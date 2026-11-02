# Attribution Guided Mixed Precision Quantization for Dynamic Facial Expression Recognition

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Quantization](https://img.shields.io/badge/Quantization-PTQ-informational)
![Attribution](https://img.shields.io/badge/Attribution-Grad%20CAM-informational)
![Task](https://img.shields.io/badge/Task-DFER-informational)
![Lint](https://img.shields.io/badge/Lint-Ruff-orange)
![Types](https://img.shields.io/badge/Types-Pyright-blueviolet)
![Tests](https://img.shields.io/badge/Tests-Pytest-green)
![Status](https://img.shields.io/badge/Status-Setup%20phase-lightgrey)

Master thesis project.
It asks if the change in a model's heatmap after quantization can show which parts of a DFER model need higher precision.

## Problem

* DFER (Dynamic Facial Expression Recognition) names the emotion in a face video.
* Good DFER models are large and need a lot of compute and memory.
* Quantization rounds a model's numbers to fewer bits. The model becomes smaller and may run faster.
* Rounding adds errors. Some parts of the model are hurt more than others.
* The usual fix is a sensitivity score per layer. Those layers keep higher precision.

## Research question

Can quantization induced attribution changes guide the selection of higher precision model components to improve the accuracy and efficiency trade off in Dynamic Facial Expression Recognition?

## Idea

* Attribution shows which input regions drive a prediction. Grad CAM draws it as a heatmap.
* Quantize one component. Measure how much the heatmap changes.
* A large change may mean the component is sensitive. Keep it at higher precision.

## Method

1. Reproduce the full precision baseline of one established DFER model.
2. Quantize the whole model uniformly. Measure the change in accuracy and in attribution.
3. Quantize one component at a time. Record the accuracy drop and the attribution change.
4. Measure how the attribution change relates to the sensitivity.
5. Build a mixed precision model that keeps selected components at higher precision.
6. Compare it with uniform quantization and with sensitivity guided allocation at comparable precision budgets.
7. Measure model size and CPU inference latency.

Components are chosen on calibration or validation data only. The test set is used for final reporting.

## Evaluation

* WAR: Weighted Average Recall. Overall accuracy. Big classes count more.
* UAR: Unweighted Average Recall. Mean of the per class recalls.
* Per class recall.
* Model size.
* CPU inference latency.

## Terms

* PTQ: Post Training Quantization. Round a trained model with no retraining.
* QAT: Quantization Aware Training. Train while simulating the rounding.
* Mixed precision: different parts of the model use different precision.
* Grad CAM: a heatmap built from gradients and feature maps.

## Status

* Setup phase. No results yet.
* The DFER model and the dataset are not chosen yet.

## References

| # | Paper | Link |
| --- | --- | --- |
| 1 | Zhao and Patras. Prompting visual language models for dynamic facial expression recognition. 2023 | [arXiv 2308.13382](https://arxiv.org/abs/2308.13382) and [code](https://github.com/zengqunzhao/DFER-CLIP) |
| 2 | Dong et al. HAWQ: Hessian aware quantization of neural networks with mixed precision. ICCV 2019 | [arXiv 1905.03696](https://arxiv.org/abs/1905.03696) |
| 3 | Li et al. Contemporary advances in neural network quantization: a survey. IJCNN 2024 | [DOI 10.1109/IJCNN60899.2024.10650109](https://doi.org/10.1109/IJCNN60899.2024.10650109) |
| 4 | Yuan et al. PTQ4ViT: post training quantization for vision transformers with twin uniform quantization. ECCV 2022 | [arXiv 2111.12293](https://arxiv.org/abs/2111.12293) |
| 5 | Sun et al. A pruning then quantization model compression framework for facial emotion recognition. Intelligent and Converged Networks 2023 | [DOI 10.23919/ICN.2023.0020](https://doi.org/10.23919/ICN.2023.0020) |
| 6 | Dong et al. HAWQ V2: Hessian aware trace weighted quantization of neural networks. NeurIPS 2020 | [arXiv 1911.03852](https://arxiv.org/abs/1911.03852) |
| 7 | Selvaraju et al. Grad CAM: visual explanations from deep networks via gradient based localization. ICCV 2017 | [arXiv 1610.02391](https://arxiv.org/abs/1610.02391) |

Numbers follow the reference list of the task description.

## What we learnt and what can be used

| # | What we learnt | What can be used | What cannot be used |
| --- | --- | --- | --- |
| 1 DFER CLIP | CLIP image encoder plus a small temporal transformer gave the best scores on DFEW, FERV39k and MAFW at the time. | Public code. The WAR and UAR metrics. Three seed averaging. | It reports no model size or speed. |
| 2 HAWQ | Layers differ in sensitivity. Ranking blocks by loss curvature beat uniform quantization at similar size. | The idea of a sensitivity ranking. Comparing methods at similar size. | It relies on fine tuning. Tested on image CNNs only. |
| 3 Survey | Quantization groups into number formats, PTQ and QAT, and mixed precision. 8 bit PTQ is reliable. Lower bit widths degrade. | The vocabulary. Where sensitivity guided methods sit in the field. | Binary and data free methods. |
| 4 PTQ4ViT | Plain 8 bit PTQ can lose accuracy on vision transformers. Calibration matters. | A calibration recipe. One shared calibration for every method. | Image classification only. No video. |
| 5 Pruning then quantization | Pruning plus 8 bit QAT made ResNet emotion models about 17 times smaller, at a cost of a few points of accuracy. | Related work on compressing emotion models. A table format with size, speed and accuracy. | Images only. No mixed precision. No sensitivity analysis. |
| 6 HAWQ V2 | Average Hessian trace is a stronger sensitivity score. A rule picks precision for a target size. | The sensitivity guided method we compare with. | Results use fine tuning. CNNs only. |
| 7 Grad CAM | A heatmap of the regions that mattered for one class. No retraining needed. | The attribution method. Rank correlation to compare two maps. | Built for CNNs and images. Needs gradients. Only partly faithful to the model. |

## Paper summaries

To be updated as each paper is analysed in detail.

| # | Problem addressed | How and which dataset | Architecture | Main results | Limitations |
| --- | --- | --- | --- | --- | --- |
| 1 | To be updated | To be updated | To be updated | To be updated | To be updated |
| 2 | To be updated | To be updated | To be updated | To be updated | To be updated |
| 3 | To be updated | To be updated | To be updated | To be updated | To be updated |
| 4 | To be updated | To be updated | To be updated | To be updated | To be updated |
| 5 | To be updated | To be updated | To be updated | To be updated | To be updated |
| 6 | To be updated | To be updated | To be updated | To be updated | To be updated |
| 7 | To be updated | To be updated | To be updated | To be updated | To be updated |

## Project structure

```text
src/thesis      code: data, models, quantization, attribution, sensitivity, evaluation, utils, slides
scripts         one runnable script per phase
tests           small tests for metrics and quantization
configs         settings only
results         tables, figures, logs
docs            slides and thesis text
```

## Setup and checks

```bash
pip install -e ".[dev]"

ruff check .      # lint: style, imports, bugs, docstrings, complexity
ruff format .     # format
pyright           # type check
pytest            # tests
```

Ruff also runs before every commit through pre commit:

```bash
pre-commit install
```

## Scope

* In scope: one DFER model, one dataset, post training and simulated quantization, Grad CAM, comparison with uniform and sensitivity guided allocation, CPU latency and model size.
* Out of scope: new architectures, phone or board benchmarks, fairness studies, LLM quantization.
