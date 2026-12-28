# Papers

[Back to the README](../README.md)

Other papers use heatmaps or similar maps to choose the bits. We test this on a video model for emotions.

**Table P1. Papers we built on.**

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

## Papers we also read

**Table P2. Papers we also read.**

| Title | Year | What we learned |
| --- | --- | --- |
| [Dynamic Network Quantization for Efficient Video Inference](https://arxiv.org/abs/2108.10394) (VideoIQ) | 2021 | Shrinking a video model evenly to 2 bit costs accuracy |
| [Transformer Interpretability Beyond Attention Visualization](https://arxiv.org/abs/2012.09838) | 2021 | Another heatmap method, made for Transformers. We did not use it |
| [Prompting Visual-Language Models for Dynamic Facial Expression Recognition](https://arxiv.org/abs/2308.13382) (DFER-CLIP) | 2023 | Another emotion model for video. We chose MAE-DFER |
| Contemporary Advances in Neural Network Quantization: A Survey (Li et al., IJCNN) | 2024 | Without new training, 8 bit works well and fewer bits can cost a lot |
| A Pruning-then-Quantization Model Compression Framework for Facial Emotion Recognition (Sun et al.) | 2023 | Another way to make an emotion model smaller |
| [Mix-QVLA: Task-Evidence-Aware Mixed-Precision Quantization of Vision-Language-Action Models](https://arxiv.org/abs/2606.19565) | 2026 | A similar idea for robot models: the change of such maps can guide the bits |
| [MixFrag: Fragility-Guided Mixed-Precision Post-Training Quantization for Vision Transformers](https://arxiv.org/abs/2607.28589) | 2026 | Read after our tests, in parts. It also shrinks one part at a time and compares with random |

## How our work is different from the closest papers

**Table P3. The closest papers.**

| Paper | What it does | How our work is different |
| --- | --- | --- |
| HAWQ, 2019 | Chooses the bits by a mathematical sensitivity (Hessian) | We use the score drop as sensitivity, which is simpler |
| GMPQ, 2021 | Searches for the bits so that the attribution of the small model stays like the original | We measure the heatmap change of one block at a time, without a search |
| Mix-QViT, 2025 | Chooses the bits by layer importance (LRP) and sensitivity together | We keep the two apart, to compare them |
| Mix-QVLA, 2026 | Uses the change of similar maps, for robot models | We use a video model for emotions |
