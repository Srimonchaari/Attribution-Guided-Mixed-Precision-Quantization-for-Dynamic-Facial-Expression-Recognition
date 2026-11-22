"""Speaker notes for the literature review deck, one entry per slide.

Rule: every line comes from one of the seven papers or from the task
description. Page numbers are PDF pages. The notes add no explanation of our own.
"""

from typing import TypedDict


class SlideNotes(TypedDict):
    """Notes of one slide: what to say, what to answer if asked, the link."""

    say: list[str]
    ask: list[str]
    next: str


NOTES: dict[int, SlideNotes] = {
    1: {
        "say": [
            "This is the research question of my thesis, as written in the "
            "task description.",
            "Dynamic facial expression recognition aims to recognize human "
            "emotions from video sequences.",
            "Model quantization is an established compression technique. It "
            "reduces numerical precision to decrease model size and "
            "potentially improve inference efficiency.",
            "Quantization may introduce numerical errors. Understanding which "
            "model components are particularly sensitive to quantization is "
            "therefore important.",
            "Attribution methods, such as Grad CAM, provide visual "
            "explanations. They highlight image regions that contribute to "
            "model predictions.",
            "The task description says that whether quantization induced "
            "attribution changes can serve as reliable indicators of component "
            "sensitivity remains to be investigated.",
            "Today: seven papers, a comparison, the gaps, and how the thesis "
            "follows the task description.",
        ],
        "ask": [
            "Every statement on this slide comes from the first two paragraphs "
            "of the task description.",
        ],
        "next": "First, the objective and the four topics.",
    },
    2: {
        "say": [
            "The objective, as written in the task description: to determine "
            "whether attribution changes provide a useful criterion for "
            "improving the accuracy efficiency trade off of mixed precision "
            "DFER models.",
            "The seven papers are the ones cited in the task description. They "
            "cover four topics.",
            "DFER: references 1 and 5.",
            "Quantization: references 3, a survey, and 4.",
            "Mixed precision with a sensitivity measure: references 2 and 6. "
            "The task description cites reference 6 for sensitivity guided "
            "methods.",
            "Attribution: reference 7, Grad CAM. The task description says "
            "attribution changes may provide an alternative criterion for "
            "guiding mixed precision allocation.",
            "The thesis steps relate to these topics: step 1 the DFER model, "
            "steps 2 and 3 quantization and attribution, step 4 mixed "
            "precision and the comparison.",
        ],
        "ask": [
            "Why seven papers: the supervisor's mail asks for 6 to 8 papers.",
            "The task description cites reference 5 for the group of topics "
            "post training quantization, quantization aware training and "
            "mixed precision. Reference 5 uses quantization aware training to "
            "8 bit. The words mixed precision do not appear in it.",
        ],
        "next": "First, the DFER paper.",
    },
    3: {
        "say": [
            "Reference 1. The task is dynamic facial expression recognition.",
            "The model has a visual part and a textual part, based on CLIP.",
            "Visual part: the CLIP image encoder, then a temporal model made "
            "of Transformer encoders. The final feature is a learnable class "
            "token.",
            "Textual part: descriptions of the facial behaviour related to the "
            "classes. They are generated with large language models such as "
            "ChatGPT.",
            "The video feature is compared with the text features using "
            "cosine similarity (Figure 2).",
            "Metrics: WAR is the accuracy. UAR is the accuracy per class "
            "divided by the number of classes, without considering the number "
            "of instances per class (page 7).",
            "Results on DFEW, FERV39k and MAFW: the paper reports state of "
            "the art results. On DFEW the WAR is 71.25, the blue number, and "
            "the UAR is 59.61, the maroon number (Table 5, page 9).",
            "The paper reports no model size and no speed.",
        ],
        "ask": [
            "Table 5: CLIPER, the best earlier method in the table, has DFEW UAR 57.56 "
            "and FERV39k UAR 41.23. DFER CLIP has 59.61 and 41.27.",
            "The paper mentions the high computational cost of video data "
            "once (page 6), with no numbers.",
            "Per class information appears only as confusion matrices in the "
            "appendix (page 16).",
        ],
        "next": "Next, a paper that compresses facial emotion recognition models.",
    },
    4: {
        "say": [
            "Reference 5. Facial emotion recognition works well with large "
            "neural models, but the large model size is a problem in "
            "practice.",
            "The paper combines two compression methods, pruning and quantization.",
            "Pruning: for each convolutional layer, calculate the L1 norm of "
            "each convolutional kernel, remove the n smallest, update and "
            "retrain the model.",
            "Quantization: quantization aware training to 8 bit, from FP32 to "
            "INT8. QAT simulates the error of quantization during training.",
            "Three datasets: FER2013, CK+ and JAFFE. Backbones: ResNet 18, 34 and 50.",
            "Table 1, ResNet 18. Parameter storage goes from 44.59 MB, blue, "
            "to 2.60 MB, maroon. The compression ratio is 17.5.",
            "Accuracy goes from 70.18, blue, to 66.02, maroon, on FER2013.",
            "The paper quantizes from FP32 to INT8. The words mixed "
            "precision do not appear in it.",
        ],
        "ask": [
            "Table 1, page 8: frames per second 113.09 to 365.92. ResNet 34: "
            "17.2 times smaller. ResNet 50: 16.8 times smaller.",
            "Table 2, page 9: CK+ 94.64 to 89.60. JAFFE 95.21 to 91.55.",
            "The decimal width of the rounding is chosen for each "
            "convolutional layer with PACT. The bit width is 8 (page 7).",
        ],
        "next": "Next, a survey of quantization strategies.",
    },
    5: {
        "say": [
            "Reference 3, a survey. It examines quantization strategies: "
            "symmetric versus asymmetric, uniform versus non uniform, QAT and "
            "PTQ, data free quantization, extreme low bit forms, ViTs and "
            "diffusion models, and mixed precision.",
            "Quantization replaces 32 or 64 bit floating point numbers with "
            "lower bit width values, for example 8, 2 or 1 bit (page 2).",
            "QAT simulates quantization during training, with retraining or "
            "fine tuning. PTQ quantizes an already trained model without "
            "additional training (page 3).",
            "PTQ maintains commendable performance at higher bit widths such "
            "as 8 bit, while potentially experiencing notable degradation at "
            "lower bit widths (page 3).",
            "On mixed precision, the survey says different layers have "
            "varying impacts on inference time and task performance, so a "
            "uniform bit width may not be optimal (page 3).",
            "The picture is page 5: three types of mixed precision methods. "
            "Search based, blue: NAS, RL or evolutionary algorithms explore "
            "the bit width of each layer. Model characteristic based, maroon: "
            "guided by the importance or sensitivity of layers. Learning "
            "based, green: bit width as a learnable parameter.",
            "The survey has no experiments. Attribution and faces are not "
            "mentioned in it.",
        ],
        "ask": [
            "In the model characteristic group, the sensitivity references "
            "130 to 134 include HAWQ, reference 132, and HAWQ V2, reference "
            "133 (page 5).",
            "On vision transformers, the survey says direct application of "
            "quantization requires careful adaptation (page 5).",
        ],
        "next": "Next, post training quantization for vision transformers.",
    },
    6: {
        "say": [
            "Reference 4. Post training quantization for vision "
            "transformers. Vision transformers replace the convolution layers "
            "of CNNs with self attention modules.",
            "The problem: directly applying PTQ to vision transformers gives "
            "more than 1% accuracy drop, even at 8 bit (abstract).",
            "The paper observes special distributions of activation values. "
            "After softmax, most values are very close to zero, but the large "
            "values mean high attention (page 2).",
            "After GELU, the distribution is asymmetric. Positive values have "
            "a large range and negative values a very small range (page 3).",
            "Fix one: twin uniform quantization. It has two quantization "
            "ranges with two scaling factors (page 7).",
            "Fix two: a Hessian guided metric to choose the scaling factors. "
            "MSE and cosine distance were inaccurate for this.",
            "The calibration uses 32 randomly selected ImageNet training "
            "images (page 10).",
            "Table 1, ViT S/224. At 8 bit the accuracy drop is 0.91 with "
            "base PTQ, blue, and 0.38 with PTQ4ViT, maroon. At 6 bit it is "
            "11.1 and 2.75.",
            "The paper says its 4 bit result is not good, and that mixed "
            "precision is important at lower bit width (page 12).",
        ],
        "ask": [
            "Table 2, page 12: DeiT B at 4 bit, the mixed precision method of "
            "Liu 75.94, PTQ4ViT 60.91. Liu used 1024 calibration images and "
            "PTQ4ViT 32.",
            "Softmax and normalization layers are not quantized (page 11).",
            "In Table 1, the PTQ4ViT drop at 8 bit is below 0.5 for every model.",
        ],
        "next": "Next, HAWQ, mixed precision guided by the Hessian.",
    },
    7: {
        "say": [
            "Reference 2. The problem: the search space for the precision of "
            "each layer is exponential in the number of layers.",
            "HAWQ selects the relative precision of each layer based on the "
            "layer's Hessian spectrum.",
            "The network is split into blocks. A block can be a single layer "
            "or several layers (page 3).",
            "For each block the top Hessian eigenvalue is computed. The paper "
            "expects layers with larger eigenvalues to be more sensitive to "
            "quantization (page 4).",
            "The picture is Figure 1: ResNet20 on CIFAR 10. Block 9, orange, "
            "has the eigenvalue 18.9. Block 11, the last block, green, has "
            "0.2.",
            "The paper says blocks with larger eigenvalue, that is sharper "
            "curvature, show larger fluctuations in the loss (page 4).",
            "Blocks are ranked by the eigenvalue divided by the number of "
            "parameters of the block. The ranking gives the relative "
            "precision (page 4).",
            "Table IV, SqueezeNext on ImageNet, top 1. Direct quantization: "
            "65.39 at 1.12 MB, blue. HAWQ: 68.02 at 1.09 MB, maroon. Direct "
            "means without second order information.",
            "Limits in the paper: fine tuning is needed to avoid accuracy "
            "loss (page 1). Computing the second order information adds "
            "overhead, about 20 gradient backpropagations per block. The work "
            "focused on image classification (page 7).",
        ],
        "ask": [
            "Appendix Table VI, page 9, lists the final bits per block of "
            "ResNet20. It counts blocks from 0, so by order the 9th block of "
            "Figure 1 is its Block 8, with 2 bit weights. The match is by "
            "order.",
            "Table II, page 6, Inception V3: direct 69.76 at 5.74 MB, HAWQ "
            "75.52 at 7.57 MB. The sizes differ.",
        ],
        "next": "Next, HAWQ V2, which addresses three limits of HAWQ.",
    },
    8: {
        "say": [
            "Reference 6. The paper names three limits of HAWQ.",
            "One: it only uses the top Hessian eigenvalue as a measure of sensitivity.",
            "Two: it only provides relative sensitivity, so the mixed "
            "precision setting must be selected manually.",
            "Three: it does not consider mixed precision activation quantization.",
            "Fix one: the average Hessian trace as sensitivity metric. The "
            "paper shows this with a theoretical analysis.",
            "Fix two: a Pareto frontier based method selects the exact bit "
            "precision automatically. For each target model size it chooses "
            "the setting with minimal total perturbation (page 7).",
            "The picture is Figure 1: ResNet20 with four bit options per "
            "layer, 1, 2, 4 or 8. The search space is 4 to the power 20, "
            "about 1 times 10 to the power 12 (page 2).",
            "Fix three: the Hessian analysis is extended to mixed precision "
            "activation quantization. The paper found this very beneficial "
            "for object detection.",
            "Table 3, SqueezeNext on ImageNet, top 1: direct 65.39, blue. "
            "HAWQ 68.02. HAWQ V2 68.38, maroon. The sizes are 1.12, 1.09 and "
            "1.07 MB.",
            "The gain over HAWQ here is 0.36 points.",
        ],
        "ask": [
            "Gains over HAWQ: Inception V3 75.52 to 75.68, ResNet50 75.48 to "
            "75.76 (Tables 1 and 2, page 8).",
            "Cost: the average Hessian trace for all 54 layers of ResNet50 "
            "took 30 minutes with 4 GPUs. The paper says the cost is not an "
            "issue (page 2).",
            "The bit choice rule assumes quantization aware fine tuning "
            "afterwards (page 7).",
        ],
        "next": "Next, Grad CAM, the attribution method.",
    },
    9: {
        "say": [
            "Reference 7. Grad CAM produces visual explanations for decisions "
            "of CNN based models, without architectural changes or "
            "retraining.",
            "It uses the gradients of the target class flowing into the final "
            "convolutional layer to produce a coarse localization map "
            "highlighting important regions.",
            "Computation, pages 4 and 5: the gradient of the class score with "
            "respect to the feature maps of a convolutional layer is averaged "
            "into weights. The feature maps are combined with these weights. "
            "A ReLU follows.",
            "The picture is Figure 1 of the paper: one image with a cat and a "
            "dog. Top row the class tiger cat, bottom row the class boxer, a "
            "dog.",
            "Guided backpropagation, blue, highlights all contributing "
            "features. Its pictures for cat and dog are very similar. It is "
            "not class discriminative (page 2).",
            "Grad CAM, maroon, is class discriminative. The cat explanation "
            "highlights the cat regions but not the dog regions, and vice "
            "versa. Red regions correspond to a high score for the class.",
            "Figure 2 caption: the gradients are set to zero for all classes "
            "except the desired class. The map represents where the model has "
            "to look to make the particular decision.",
            "Table 1, VGG 16, top 1 localization error, lower is better: Grad "
            "CAM 56.51, maroon. CAM 57.20, backprop 61.12, c-MWP 70.92, blue.",
            "In my thesis, from the task description: attribution patterns of "
            "the full precision model and the quantized model are compared, "
            "and attribution changes are quantified for components.",
        ],
        "ask": [
            "About the finer version Guided Grad CAM, the paper notes that it "
            "highlights the stripes on the cat, important for predicting that "
            "variety of cat (page 2).",
            "The map has the size of the feature maps, 14 by 14 for VGG 16 "
            "and AlexNet (page 5). Video applications are listed as future "
            "work (page 13).",
            "Rank correlation with occlusion maps: 0.254 for Grad CAM, 0.168 "
            "to 0.220 for other methods. The paper says Grad CAM is more "
            "faithful than prior methods (page 8). The PDF is the longer "
            "journal version.",
        ],
        "next": "Next, the seven papers side by side.",
    },
    10: {
        "say": [
            "The seven papers side by side. Four questions for each paper, "
            "answered by reading it and by searching its full text.",
            "Emotion task: references 1 and 5.",
            "Quantization: references 5, 4, 2 and 6 do it. Reference 3 reviews it.",
            "Precision per part, that is mixed precision: references 2 and 6 "
            "do it. Reference 3 reviews it. Reference 4 mentions it.",
            "Attribution: only reference 7.",
            "Reference 5 is the only paper here that quantizes an emotion "
            "model. It uses 8 bit. The words mixed precision do not appear in "
            "it.",
            "References 2 and 6 choose precision per part with the Hessian. "
            "Attribution does not appear in them.",
            "Reference 7 has no quantization.",
            "The last row, my thesis, is what the task description asks: all "
            "four together.",
        ],
        "ask": [
            "Search counts. Emotion words: reference 1 has 68, reference 5 "
            "has 17, the others none. Mixed precision: reference 3 has 19, "
            "reference 2 has 16, reference 6 has 33, reference 4 has 5, "
            "references 1, 5 and 7 none. Attribution words: only reference 7, "
            "241.",
            "Empty dot for reference 4: its own method uses one precision. "
            "Its Table 2 compares with a mixed precision method.",
        ],
        "next": "Next, the gaps.",
    },
    11: {
        "say": [
            "These gaps are limited to the seven papers.",
            "One: none of them uses attribution changes to choose precision. "
            "Reference 7 has no quantization. References 2 and 6 use the "
            "Hessian, not attribution.",
            "Two: precision per part is not tested on a video transformer. "
            "References 2 and 6 use CIFAR 10, ImageNet and COCO images. The "
            "words transformer and video do not appear in them.",
            "Three: facial emotion compression in reference 5 uses 8 bit only "
            "and has no per class recall. The words recall and confusion do "
            "not appear.",
            "Four: base PTQ loses over 1% at 8 bit on some vision "
            "transformers, reference 4. In DFER CLIP, reference 1, the word "
            "quantization does not appear.",
            "Reference 7 lists video applications as future work (page 13).",
        ],
        "ask": [
            "How I checked: I searched the full text of each paper.",
            "A short search for explainability guided quantization is still to do.",
        ],
        "next": "Next, how the thesis follows the task description.",
    },
    12: {
        "say": [
            "The method of the task description, in four steps.",
            "Step 1: an established DFER architecture. It is not chosen yet.",
            "Step 2: compare the full precision model with a uniformly "
            "quantized version, for recognition performance and attribution "
            "patterns.",
            "Step 3: quantize selected components individually, quantify the "
            "attribution changes, and investigate their relationship with "
            "quantization sensitivity.",
            "Step 4: develop a mixed precision strategy that retains higher "
            "precision in selected components. Compare it with uniform "
            "quantization and conventional sensitivity guided allocation "
            "under comparable precision budgets.",
            "Evaluation: WAR, UAR, per class recall, model size and CPU "
            "inference latency.",
            "Component selection uses calibration or validation data, "
            "independently of the test set.",
            "The task description says: examining this relationship may "
            "provide an alternative criterion for guiding mixed precision "
            "allocation.",
            "Not yet decided in my project: the DFER model, the dataset, the "
            "sensitivity baseline, the precision levels, what a component is, "
            "how Grad CAM is applied to video.",
        ],
        "ask": [
            "Planned in my project files, not in the task description: "
            "simulated quantization for the analysis, real INT8 only for size "
            "and latency. The supervisor has not confirmed this.",
            "The gap numbers on each step are my mapping of the steps to the "
            "gaps of slide 11.",
        ],
        "next": "That is the plan. Questions.",
    },
    13: {
        "say": [
            "All seven references are from the task description.",
        ],
        "ask": [
            "Identifiers checked in the PDFs: arXiv 2308.13382, 1905.03696, "
            "2111.12293, 1911.03852, 1610.02391, and the DOIs of references 3 "
            "and 5.",
        ],
        "next": "Thank you.",
    },
}


def notes_paragraphs(slide_number: int) -> list[tuple[str, bool]]:
    """Return the notes of one slide as (text, is_heading) lines, with spacers."""
    n = NOTES[slide_number]
    lines: list[tuple[str, bool]] = [("SAY", True)]
    for i, text in enumerate(n["say"], start=1):
        lines += [(f"{i}. {text}", False), ("", False)]
    lines.append(("IF ASKED", True))
    for i, text in enumerate(n["ask"], start=1):
        lines += [(f"{i}. {text}", False), ("", False)]
    lines += [("TO MOVE ON, SAY", True), (n["next"], False)]
    return lines
