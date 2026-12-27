"""The spoken script of the literature review deck, in short chunks.

How it is written (see docs/notes/literature_review_2026-11-23/presentation_script.md):
1. One chunk is one or two sentences, 30 words at most. Each chunk is tied to
   one thing on the slide: the headline, the picture, a row, the evidence line,
   the task description strip, or the bridge to the next slide.
2. The chunks follow the way the eye moves: top to bottom.
3. Every number and every technical name in a chunk is visible on the same slide.
   Details that are not on the slide stay in the notes, under "if asked".
4. Every chunk has a source: the slide itself, the task description, a paper
   with its table or figure, or our own plan.
5. No dashes. Simple English. Short sentences.
"""

from typing import NamedTuple

LEAD_WORDS = 4


class Chunk(NamedTuple):
    """One spoken chunk: where to look, what to say, and where it comes from."""

    anchor: str
    text: str
    source: str

    @property
    def lead(self) -> str:
        """The first words of the chunk. They are printed in bold as a cue."""
        return " ".join(self.text.split()[:LEAD_WORDS])


SLIDE = "slide"
TASK = "task description"

SCRIPT: dict[int, tuple[Chunk, ...]] = {
    1: (
        Chunk(
            "headline",
            "Hello everyone. My thesis asks one question. Which parts of the "
            "model need more bits? Can heat maps tell us?",
            SLIDE,
        ),
        Chunk(
            "why",
            "Models that read emotions in face videos are big. We can make "
            "them smaller by using fewer bits. But this can cost accuracy.",
            TASK,
        ),
        Chunk(
            "heat",
            "A heat map shows where the model looks. Maybe it can tell us "
            "where to keep more bits.",
            TASK,
        ),
        Chunk(
            "task",
            "At the bottom is the exact question from the task description.",
            TASK,
        ),
        Chunk(
            "plan",
            "Today there are six steps, one paper for each step. At the end, "
            "I show what is still missing.",
            "our plan",
        ),
        Chunk(
            "bridge",
            "First, the big picture.",
            SLIDE,
        ),
    ),
    2: (
        Chunk(
            "headline",
            "Here are the six steps. One paper stands behind each step.",
            SLIDE,
        ),
        Chunk(
            "steps",
            "One, the model: MAE DFER. Two, the data: DFEW. Three, shrink the"
            " model evenly, with VideoIQ. We compare against this.",
            SLIDE,
        ),
        Chunk(
            "steps",
            "Four, the heat map, with Chefer. Five, does shrinking change the"
            " heat map? That is Kerkouri.",
            SLIDE,
        ),
        Chunk(
            "steps",
            "Six, pick the bits, with GMPQ and Mix QViT. This step is the "
            "idea of the thesis.",
            SLIDE,
        ),
        Chunk(
            "thread",
            "The question below stays the same through the whole talk.",
            SLIDE,
        ),
        Chunk(
            "task",
            "At the bottom, the thesis in one sentence from the task description.",
            TASK,
        ),
        Chunk(
            "bridge",
            "Let us start with step one.",
            SLIDE,
        ),
    ),
    3: (
        Chunk(
            "headline",
            "Step one, the model. We shrink MAE DFER. It is a known model, "
            "and its weights are public.",
            "slide, [1] GitHub page",
        ),
        Chunk(
            "picture",
            "Look at the picture. The lower part is MAE DFER. First it learns"
            " from more than 1M videos without labels.",
            "[1] Figure 1",
        ),
        Chunk(
            "picture",
            "Then it learns emotions from about 10K videos with labels.",
            "[1] Figure 1",
        ),
        Chunk(
            "They did",
            "It learned from over 1 million face videos.",
            "[1] Figure 1",
        ),
        Chunk(
            "Data",
            "It was tested on three data sets, such as DFEW.",
            "[1] Tables 5 to 7",
        ),
        Chunk(
            "evidence",
            "On DFEW the paper reports two scores. Unweighted Average Recall,"
            " UAR, is 63.41. Weighted Average Recall, WAR, is 74.43. The "
            "model has about 85 million parameters.",
            "[1] Table 5",
        ),
        Chunk(
            "We use it",
            "Its blocks are the parts we will shrink.",
            "our plan",
        ),
        Chunk(
            "Not in paper",
            "The paper has no CPU speed, no quantization and no heat maps. We"
            " will measure the speed ourselves.",
            "[1] text search of the PDF",
        ),
        Chunk(
            "task",
            "The task description says: use an established DFER model. DFER "
            "means Dynamic Facial Expression Recognition.",
            TASK,
        ),
        Chunk(
            "bridge",
            "A model needs data. So, step two.",
            SLIDE,
        ),
    ),
    4: (
        Chunk(
            "headline",
            "Step two, the data. We chose DFEW, and researchers can get it on request.",
            SLIDE,
        ),
        Chunk(
            "Why DFEW",
            "Why DFEW? Our model's paper uses it, and trained weights exist.",
            "[1] Tables 5 to 7, GitHub page",
        ),
        Chunk(
            "Access",
            "It is for research only. It is not an open download. You send a request.",
            "[2] DFEW download page",
        ),
        Chunk(
            "evidence",
            "It has clips from over 1,500 movies. 12,059 clips have one "
            "emotion label, in seven emotions. Testing uses five folds.",
            "[2] Section 2, Table 2, experimental setup",
        ),
        Chunk(
            "chart",
            "Look at the chart. Neutral has 2,709 clips. Disgust has only "
            "146, that is 1.22 percent. This is an imbalance problem.",
            "[2] Table 2, baseline results",
        ),
        Chunk(
            "We use it",
            "The paper defines two scores. WAR, Weighted Average Recall, is "
            "the overall accuracy. UAR, Unweighted Average Recall, is the "
            "average over emotions. We add each emotion.",
            "[2] experimental setup, task description",
        ),
        Chunk(
            "Open",
            "Two things are open. We sent the request and wait. And there is "
            "no validation split, so we must choose our calibration clips.",
            "[2] experimental setup, our proposal",
        ),
        Chunk(
            "task",
            "The task description says this choice must not use the test set.",
            TASK,
        ),
        Chunk(
            "bridge",
            "Now we have a model and data. Step three, shrinking.",
            SLIDE,
        ),
    ),
    5: (
        Chunk(
            "headline",
            "Step three, shrinking evenly. Shrinking a video model evenly to "
            "2 bit costs accuracy.",
            SLIDE,
        ),
        Chunk(
            "picture",
            "Look at the picture, from the VideoIQ paper. The top row is the "
            "usual way. Every frame uses 32 bit.",
            "[3] Figure 1",
        ),
        Chunk(
            "picture",
            "The bottom row is VideoIQ. It picks 4 bit, 2 bit or 32 bit for "
            "each frame, or skips a frame.",
            "[3] Figure 1",
        ),
        Chunk(
            "They did",
            "So VideoIQ picks the bits for each frame.",
            "[3] abstract",
        ),
        Chunk(
            "Data",
            "It was tested on four video data sets.",
            "[3] Section 4.1",
        ),
        Chunk(
            "evidence",
            "Now the key number. With 2 bit for every frame, the score drops "
            "from 69.7 to 65.2 mAP. mAP means mean Average Precision.",
            "[3] Table 1",
        ),
        Chunk(
            "We use it",
            "That evenly shrunk model is our baseline.",
            "our plan",
        ),
        Chunk(
            "Not in paper",
            "The paper has no Transformers, no faces and no CPU time.",
            "[3] text search of the PDF",
        ),
        Chunk(
            "task",
            "The task description asks us to compare with an evenly shrunk model.",
            TASK,
        ),
        Chunk(
            "bridge",
            "To choose parts, we need to see where the model looks. Step four.",
            SLIDE,
        ),
    ),
    6: (
        Chunk(
            "headline",
            "Step four, where the model looks. A heat map made for "
            "Transformers beat Grad CAM in the paper's tests.",
            SLIDE,
        ),
        Chunk(
            "picture",
            "Look at the picture. Each row is one photo. Each column is a "
            "heat map method. The last one, Ours, is new.",
            "[4] Figure 2",
        ),
        Chunk(
            "They did",
            "The paper builds heat maps for Vision Transformers.",
            "[4] abstract",
        ),
        Chunk(
            "Data",
            "It tested them on ImageNet photos and on movie reviews.",
            "[4] Section 4",
        ),
        Chunk(
            "evidence",
            "A score called mIoU, mean Intersection over Union, shows how "
            "well a map fits the object. Grad CAM got 40.82. The new method "
            "got 61.95.",
            "[4] Table 2",
        ),
        Chunk(
            "We use it",
            "For us, it shows how to make a heat map for a Transformer, and "
            "how to test it.",
            "our plan",
        ),
        Chunk(
            "Open",
            "But the method for our video model is open. Our model is built "
            "differently, so the method needs changes.",
            "[4] Section 3.4, [1] appendix Table 11",
        ),
        Chunk(
            "source",
            "A newer method, LeGrad from 2025, is one option we will look at.",
            "[8] ICCV 2025",
        ),
        Chunk(
            "task",
            "This follows: attribution methods, such as Grad CAM.",
            TASK,
        ),
        Chunk(
            "bridge",
            "Now, does shrinking change the heat map? Step five.",
            SLIDE,
        ),
    ),
    7: (
        Chunk(
            "headline",
            "Step five. Shrinking changes where a model looks, and models differ.",
            SLIDE,
        ),
        Chunk(
            "picture",
            "Look at the picture. Each row is one model. The columns are "
            "float32, int16 and int8. That means 32, 16 and 8 bit.",
            "[5] Figure 2",
        ),
        Chunk(
            "picture",
            "The heat map changes more at int8, and some models change more "
            "than others.",
            "[5] Figure 2",
        ),
        Chunk(
            "They did",
            "The authors compared heat maps at three bit widths.",
            "[5] Section 2",
        ),
        Chunk(
            "Data",
            "They used 6 CNNs and 10,000 ImageNet images.",
            "[5] abstract",
        ),
        Chunk(
            "evidence",
            "At 8 bit, the similarity to the 32 bit map is 0.46 for "
            "EfficientNet. For SqueezeNet it is 0.89. One means the same map.",
            "[5] Table 1",
        ),
        Chunk(
            "Not in paper",
            "But the paper has no accuracy numbers, no Transformers and no video.",
            "[5] text search of the PDF",
        ),
        Chunk(
            "We use it",
            "They shrank the whole model at once. We will measure the change "
            "part by part.",
            "our plan",
        ),
        Chunk(
            "source",
            "A 2026 preprint by Rabbi and others studies this too. It is not "
            "peer reviewed.",
            "[9] arXiv 2607.22872",
        ),
        Chunk(
            "task",
            "This follows: attribution changes will be quantified, to see how"
            " they relate to quantization sensitivity.",
            TASK,
        ),
        Chunk(
            "bridge",
            "Can that change guide the bit choice? Step six.",
            SLIDE,
        ),
    ),
    8: (
        Chunk(
            "headline",
            "Step six, choosing the bits. Heat maps already help choose bits."
            " To be honest, this idea already exists.",
            SLIDE,
        ),
        Chunk(
            "picture",
            "Look at the picture, from GMPQ. The left map is full precision. "
            "The middle map uses the searched bits, and stays close. Its ARD "
            "is 9.84.",
            "[6] Figure 1b",
        ),
        Chunk(
            "picture",
            "The right map uses random bits, and drifts away. Its ARD is "
            "36.78. A smaller ARD means a closer map.",
            "[6] Figure 1b",
        ),
        Chunk(
            "They did",
            "GMPQ uses Grad CAM ranks to search the bits. Mix QViT, from "
            "2026, uses relevance and accuracy loss.",
            "[6] abstract, [7] abstract",
        ),
        Chunk(
            "Data",
            "Both used image data sets, such as ImageNet.",
            "[6] Section 4.1, [7] Section 4",
        ),
        Chunk(
            "evidence",
            "GMPQ also beat HAWQ, a sensitivity method. It got 70.2 against "
            "68.5, in 0.5 GPU hours instead of 15.6.",
            "[6] Table 1",
        ),
        Chunk(
            "Not in paper",
            "Neither paper is about video or faces, and neither reports CPU time.",
            "[6], [7] text search of the PDFs",
        ),
        Chunk(
            "We use it",
            "We will test the same idea on video faces.",
            "our plan",
        ),
        Chunk(
            "task",
            "This follows: a mixed precision strategy, compared with "
            "sensitivity guided allocation.",
            TASK,
        ),
        Chunk(
            "bridge",
            "Now let us put it together. What is still missing?",
            SLIDE,
        ),
    ),
    9: (
        Chunk(
            "headline",
            "Now the big picture. Among the papers we read, none covers all six steps.",
            SLIDE,
        ),
        Chunk(
            "grid",
            "Each row is a paper. Each column is a step of our thesis. A "
            "filled dot means the paper does it. An empty dot means partly.",
            SLIDE,
        ),
        Chunk(
            "grid",
            "Look at the last row, our thesis. It is the only row with all six dots.",
            SLIDE,
        ),
        Chunk(
            "grid",
            "The closest paper is Mix QVLA. It compares heat maps before and "
            "after shrinking, to choose the bits. But it is a preprint, and "
            "it is about robot models.",
            "[10] abstract",
        ),
        Chunk(
            "note",
            "I want to be careful. This is what we found. It is not proof "
            "that nobody has done it.",
            SLIDE,
        ),
        Chunk(
            "task",
            "The task description says this relationship remains to be investigated.",
            TASK,
        ),
        Chunk(
            "bridge",
            "So, what do we do next?",
            SLIDE,
        ),
    ),
    10: (
        Chunk(
            "headline",
            "Next steps. First measure, then compare, then choose bits. But "
            "first we need the data.",
            SLIDE,
        ),
        Chunk(
            "plan",
            "On the left, the plan. One, measure the full model and the "
            "evenly shrunk model. Two, shrink one part at a time and track "
            "the heat map change.",
            TASK,
        ),
        Chunk(
            "plan",
            "Three, build a mixed rule from those changes. Four, compare at "
            "the same budget. Report WAR, UAR, the recall of each emotion, "
            "size and CPU time.",
            TASK,
        ),
        Chunk(
            "open",
            "On the right, what I need first. The DFEW access answer. Your "
            "advice on the dataset. The heat map method for video. And where "
            "the calibration clips come from.",
            "our plan",
        ),
        Chunk(
            "thread",
            "To finish, the question again. Which parts of the model need "
            "more bits? Can heat maps tell us?",
            SLIDE,
        ),
        Chunk(
            "task",
            "At the bottom is the objective from the task description.",
            TASK,
        ),
        Chunk(
            "bridge",
            "Thank you. I am happy to take questions.",
            SLIDE,
        ),
    ),
}

# What to do with your hands and eyes while you say it.
CUES: dict[int, str] = {
    1: "Smile. Pause one second after the question.",
    2: "Point at each number as you say it.",
    3: "Point to the lower part of the picture, the one named MAE DFER.",
    4: "Point to the short burgundy bar, Disgust.",
    5: "Point to the top row, then to the bottom row.",
    6: "Point to the last column, Ours.",
    7: "Point to the int8 column.",
    8: "Point to the middle map, then to the right map.",
    9: "Point to the last row, then to the Mix QVLA row.",
    10: "Slow down. Look at your supervisor when you ask for advice.",
}

# One memory hook per slide, for the one page cheat sheet.
ANCHORS: dict[int, str] = {
    1: "Where should the bits go?",
    2: "Six steps, one paper each",
    3: "Public model, blocks to shrink",
    4: "DFEW: our model's benchmark, on request",
    5: "Even 2 bit hurts: 69.7 to 65.2",
    6: "Transformer heat map beat Grad CAM",
    7: "Shrinking changes the heat map",
    8: "The idea exists, video faces do not",
    9: "No row covers all six",
    10: "Measure, compare, then ask for help",
}


def spoken(number: int) -> str:
    """Return the whole script of a slide as one text."""
    return " ".join(chunk.text for chunk in SCRIPT[number])
