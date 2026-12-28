"""Step 2: set aside validation clips from the training clips of one DFEW fold."""

import json
import random

from step1_baseline import (
    DATA,
    EMOTIONS,
    ENDING,
    FOLD,
    ROOT,
    SEED,
    pick_clips,
    predict,
    score,
)

PER_EMOTION = 50


def choose() -> list:
    """Pick the same number of clips for each emotion, without clips used before."""
    used = set(pick_clips("train", 100)) | set(pick_clips("train", 10))
    free = [clip for clip in sorted(pick_clips("train", 0)) if clip not in used]
    picker = random.Random(SEED)
    chosen = []
    for label in range(len(EMOTIONS)):
        same = [clip for clip in free if clip[1] == label]
        chosen += picker.sample(same, PER_EMOTION)
    return sorted(chosen)


def main() -> None:
    """Save the list, check it against the test clips and score the full model."""
    clips = choose()
    test = {folder.name for folder, _ in pick_clips("test", 0)}
    overlap = sum(folder.name in test for folder, _ in clips)
    if overlap:
        raise ValueError(f"{overlap} validation clips are also test clips")
    lines = [f"{folder.name} {label}" for folder, label in clips]
    (DATA / f"dfew_fold{FOLD}_validation.csv").write_text("\n".join(lines) + "\n")
    result = score(predict(clips, "mps")) | {
        "split": "validation, taken from train",
        "fold": FOLD,
        "per_emotion": PER_EMOTION,
        "also_in_test": overlap,
        "device": "mps",
    }
    text = json.dumps(result, indent=2)
    (ROOT / f"results/step2_validation_full_model{ENDING}.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
