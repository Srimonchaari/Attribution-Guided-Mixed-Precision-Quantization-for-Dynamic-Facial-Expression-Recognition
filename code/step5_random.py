"""Step 5: is choosing 4 blocks better than chance? The plan is D42.

Give 4 bit to 4 random blocks and 3 bit to the other 12, 10 times in every fold.
Everything else is the same as in step5_test.py: size, clips, 8 bit activations.
Try the code first: python code/step5_random.py validation 40
"""

import csv
import random
import sys

from step1_baseline import EMOTIONS, ENDING, FOLD, ROOT, SEED, load_model, pick_clips
from step2_uniform import shrink_mixed
from step5_test import answers

SETS, TOP = 10, 4


def random_sets(fold: int) -> list[tuple[int, ...]]:
    """Draw different sets of 4 blocks. Each fold has its own, always the same ones."""
    picker = random.Random(SEED + fold)
    chosen: list[tuple[int, ...]] = []
    while len(chosen) < SETS:
        blocks = tuple(sorted(picker.sample(range(1, 17), TOP)))
        if blocks not in chosen:
            chosen.append(blocks)
    return chosen


def main() -> None:
    """Let the 10 random models answer every clip of one fold."""
    split = sys.argv[1] if len(sys.argv) > 1 else "test"
    clips = pick_clips(split, int(sys.argv[2]) if len(sys.argv) > 2 else 0)
    model = load_model().to("mps")
    models = {}
    for blocks in random_sets(FOLD):
        bits = [4 if block in blocks else 3 for block in range(1, 17)]
        name = "random_" + "_".join(map(str, blocks))
        models[name], _ = shrink_mixed(model, bits)
    seen = answers(models, clips)
    if split != "test":
        return
    path = ROOT / f"results/step5_random{ENDING}.csv"
    with path.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["clip", "true", *seen])
        for i, (folder, label) in enumerate(clips):
            guesses = [EMOTIONS[seen[name][i]] for name in seen]
            writer.writerow([folder.name, EMOTIONS[label], *guesses])


if __name__ == "__main__":
    main()
