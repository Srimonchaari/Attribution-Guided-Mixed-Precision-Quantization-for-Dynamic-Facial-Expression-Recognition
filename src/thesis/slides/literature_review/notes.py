"""Notes of the literature review deck: the facts behind each slide.

The spoken script is in review_script.py. These notes hold the facts with their
source. They are not read aloud. Use them only if someone asks.
"""

from thesis.slides.literature_review.content import SLIDES
from thesis.slides.literature_review.script import CUES, SCRIPT

NOTES: dict[int, tuple[str, ...]] = {
    1: (
        "The research question is quoted from the task description.",
        "Task description: DFER recognizes emotions from video sequences.",
        "Task description: quantization may introduce numerical errors.",
        "Task description: attribution methods, such as Grad CAM, show image regions "
        "that contribute to a prediction.",
        "Whether attribution changes can indicate component sensitivity is 'remains "
        "to be investigated' (task description).",
    ),
    2: (
        "Each step follows one sentence of the method paragraph of the task "
        "description.",
        "Step 1: 'using an established DFER architecture'.",
        "Step 3: 'compared with a uniformly quantized version'.",
        "Step 5: 'attribution changes will be quantified'.",
        "Step 6: 'a mixed precision strategy will be developed'.",
    ),
    3: (
        "[1] Sun, Lian, Liu, Tao, ACM MM 2023. Over 1M unlabeled clips (Figure 1, "
        "VoxCeleb2). About 10K labeled videos in the usual datasets.",
        "Table 5: DFEW UAR 63.41, WAR 74.43. 85M parameters, 50 GFLOPs. VideoMAE: 86M "
        "and 81G, so about 38% fewer FLOPs.",
        "Appendix Table 11: the class is read by mean pooling over the representative "
        "tokens. There is no CLS token.",
        "Public code, fine tuned checkpoints, MIT license (GitHub page).",
        "Not in the paper: quantization, heat maps, CPU speed (text search of the "
        "PDF). Per class accuracy IS in the appendix, Tables 12 to 14. DFEW: Disgust "
        "18.62, Fear 42.35. We add per class recall for the shrunk model.",
        "Newer model S4D (IEEE TAFFC 2025): fine tuned weights not confirmed.",
    ),
    4: (
        "[2] Jiang et al., ACM MM 2020. Table 2 counts: Neutral 2,709, Happy 2,488, "
        "Angry 2,229, Sad 2,008, Surprise 1,498, Fear 981, Disgust 146. Sum 12,059.",
        "Why DFEW, details: MAE DFER reports DFEW first and has fine tuned "
        "checkpoints for its five folds (GitHub page). FERV39k has 38,935 clips, "
        "about three times DFEW, so more runs. MAFW has 11 classes with several rare "
        "ones. All three are in the MAE DFER paper. DFEW defines WAR and UAR and "
        "gives per class results (Table 4). No validation split in the protocol. "
        "Calibration clips would come from the "
        "training part of each fold. This is a proposal, not decided.",
        "Backup dataset FERV39k (CVPR 2022): 38,935 clips, same 7 emotions, same "
        "WAR and UAR. One split, 80% train and 20% test, the paper says the train "
        "part includes a validation set. MAE DFER on it: UAR 43.12, WAR 52.07 "
        "(Table 6), Disgust 17.99 (Table 13). Access: same kind of email request "
        "to the Fudan authors, from a university account, so it is not faster.",
        "Disgust has about 29 clips per test fold (146 divided by 5, our arithmetic). "
        "Its recall will move by about 3.4 points per clip.",
        "Access: email request from a university account, non commercial use (DFEW "
        "download page). The request is sent. We wait for the answer.",
        "The model papers use 11,697 clips, which is 12,059 minus 362 removed (our "
        "arithmetic, to confirm in the label files).",
    ),
    5: (
        "[3] Sun et al., ICCV 2021. Table 1, ResNet 18, ActivityNet: 32 bit 69.7, 4 "
        "bit 68.0, 2 bit 65.2 mAP.",
        "ResNet 50, ActivityNet: VideoIQ 74.8 mAP at 28.1 GFLOPs. 32 bit: 72.5 at "
        "65.8. Memory 98.6 MB against 91.4 MB, so memory does not shrink.",
        "Options per frame: 32, 4, 2 bit or skip. DoReFa for weights, PACT for "
        "activations. Four datasets: ActivityNet, FCVID, Mini Sports1M, Mini Kinetics.",
        "CNN, trained, per frame. No Transformer, no faces, no CPU time.",
        "The text says +2.1 mAP, Table 1 gives +2.3. We use the table.",
    ),
    6: (
        "[4] Chefer, Gur, Wolf, CVPR 2021. Table 2 mIoU: rollout 55.42, raw attention "
        "46.37, Grad CAM 40.82, LRP 32.89, partial LRP 57.94, ours 61.95.",
        "So Grad CAM is below the paper's method. Plain LRP is lower still.",
        "Tests: positive and negative perturbation on ImageNet, and a segmentation "
        "test. Code on GitHub, MIT license.",
        "The method reads the CLS token. MAE DFER has none (mean pooling).",
        "[8] LeGrad, ICCV 2025, averages all tokens. We read only its method part. "
        "The method choice for video is open.",
    ),
    7: (
        "[5] Kerkouri, Tliba, Chetouani, Bruno, IEEE IPTA 2024 (DOI checked on IEEE "
        "Xplore). We read the arXiv version 2.",
        "Table 1, 8 bit against 32 bit, correlation: VGG 0.88, ResNet50 0.61, "
        "DenseNet 0.56, MobileNet 0.76, SqueezeNet 0.89, EfficientNet 0.46.",
        "Grad CAM++ maps. Quantization by the PyTorch training module, used only for "
        "inference. No accuracy numbers in the paper.",
        "[9] Rabbi et al., arXiv July 2026, preprint: INT8 and INT4 post training, "
        "Grad CAM and LIME, two small binary tasks, weight only. It says accuracy "
        "alone does not show explanation changes.",
    ),
    8: (
        "[6] Wang, Xiao, Lu, Zhou, ICCV 2021. Table 1, ResNet 18, ImageNet: GMPQ 70.2 "
        "top 1, 27.8 G BOPs, 0.5 GPU hours. HAWQ 68.5, 34.0 G BOPs, 15.6 hours.",
        "Without the attribution term: 65.4 against 70.2 at 30 G BOPs (Figure 6a).",
        "Figure 1b, top row: ARD 9.84 with the searched bits and 36.78 with random "
        "bits. ARD is the average attribution rank distance of the top 100 pixels.",
        "[7] Ranjan and Savakis, Mix QViT, CVPR 2026 Workshops (ECV). Post training, "
        "ViT, DeiT, Swin. Replacing relevance by a Hessian trace gives 75.11 on DeiT "
        "S and takes 394.6 minutes against 56.2.",
        "[10] Mix QVLA, arXiv June 2026, preprint. Robot models. W4A4: 76.3 against "
        "76.5 full precision, 4.0 GB against 15.2 GB. Evidence signal alone 75.9, "
        "action error signal 76.0.",
        "LRP QViT (arXiv 2024). In its Table 4 a hand rule scores 82.37 and the "
        "relevance rule 81.37 on Swin S. The bit budgets are not stated.",
    ),
    9: (
        "Marks were set from the full texts. Partly (empty dot): VideoIQ is video but "
        "not faces. GMPQ puts the attribution distance inside a training loss.",
        "These papers report GPU speed at most (Mix QViT: NVIDIA 3090 throughput, Mix "
        "QVLA: A100 speedup). None reports CPU latency or per class recall.",
        "Mix QViT takes relevance from the full precision model, not the change after "
        "shrinking.",
        "Kerkouri and Rabbi measure the whole model, not each part. Rabbi names "
        "Transformers and layer wise effects as open.",
        "A test against a Hessian baseline for a video model was not found.",
    ),
    10: (
        "Order follows the method paragraph of the task description.",
        "Component selection uses calibration or validation data, never the test set "
        "(task description).",
        "A negative result is valid. We do not tune the story to the result.",
        "Open: dataset confirmation, DFEW access answer, heat map method for video, "
        "source of the calibration clips.",
    ),
}

BACKUP_NOTES: dict[int, tuple[str, ...]] = {
    11: ("Backup slide. Use it only if asked about a paper.",),
    12: ("Backup slide. Use it when asked where a number comes from.",),
    13: ("Backup slide. Use it for hard questions.",),
    14: ("Backup slide. References and what was not checked.",),
}


def message_of(number: int) -> str:
    """Return the slide message, the same sentence as the headline."""
    return next(s.headline for s in SLIDES if s.number == number)


def notes_paragraphs(number: int) -> list[tuple[str, bool]]:
    """Return the notes of a slide as (text, is_heading) lines for the PPTX."""
    lines: list[tuple[str, bool]] = []
    if number in NOTES:
        lines += [("SLIDE MESSAGE", True), (message_of(number), False)]
        lines.append(("SCRIPT, TOP TO BOTTOM, ONE CHUNK PER LINE", True))
        lines += [(f"{c.anchor.upper()}: {c.text}", False) for c in SCRIPT[number]]
        lines += [("CUE", True), (CUES[number], False)]
    facts = NOTES.get(number) or BACKUP_NOTES[number]
    lines.append(("IF ASKED, FACTS WITH SOURCES, DO NOT READ ALOUD", True))
    lines += [(fact, False) for fact in facts]
    return lines
