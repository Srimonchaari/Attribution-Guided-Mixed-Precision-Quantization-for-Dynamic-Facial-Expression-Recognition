"""Step 5: compare the small models on the test clips. The plan is D33 and D38.

Simulated: weights and activations are rounded but stored as 32 bit numbers.
The size is calculated and speed is not measured here.
"""

import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import torch

from step1_baseline import (
    EMOTIONS,
    ENDING,
    FOLD,
    ROOT,
    SEED,
    load_clip,
    load_model,
    pick_clips,
    score,
)
from step2_shrink_all import shrunk_flow
from step2_uniform import shrink_mixed
from step4_healing import orders

DRAWS = 2000
PLAN = {
    "all_8_bit": [8] * 16,
    "all_4_bit": [4] * 16,
    "all_3_bit": [3] * 16,
    "heatmap_way": [4 if block in (1, 15, 3, 14) else 3 for block in range(1, 17)],
    "score_drop_way": [4 if block in (1, 14, 16, 12) else 3 for block in range(1, 17)],
}


def plan() -> dict[str, list[int]]:
    """Return the bits of each model. The two ways pick their 4 blocks in this fold."""
    ways = {}
    for name, order in orders().items():
        ways[f"{name}_way"] = [4 if i + 1 in order[:4] else 3 for i in range(16)]
    return PLAN | ways


def answers(models: dict, clips: list) -> dict[str, list[int]]:
    """Let every model answer every clip, one clip at a time."""
    seen: dict[str, list[int]] = {name: [] for name in models}
    with ThreadPoolExecutor(4) as pool, torch.inference_mode(), shrunk_flow(8):
        for start in range(0, len(clips), 40):
            part = [folder for folder, _ in clips[start : start + 40]]
            for video in pool.map(load_clip, part):
                video = video.to("mps")
                chances = [m(video).softmax(1).mean(0) for m in models.values()]
                guesses = torch.stack(chances).argmax(1).tolist()
                for name, guess in zip(models, guesses, strict=True):
                    seen[name].append(guess)
            print(start + len(part), "clips", flush=True)
    return seen


def uar_gap(first: np.ndarray, second: np.ndarray, labels: np.ndarray) -> dict:
    """UAR of the first minus the second model, with a range from redrawn clips."""
    gap = 100 * (first.astype(float) - second)
    groups = [gap[labels == k] for k in np.unique(labels)]
    random = np.random.default_rng(SEED)
    draws = [
        np.mean([random.choice(group, len(group)).mean() for group in groups])
        for _ in range(DRAWS)
    ]
    return {
        "value": round(float(np.mean([group.mean() for group in groups])), 2),
        "95_percent_range": np.percentile(draws, [2.5, 97.5]).round(2).tolist(),
    }


def main() -> None:
    """Run the plan on test, or try the code: step5_test.py validation 40."""
    split = sys.argv[1] if len(sys.argv) > 1 else "test"
    clips = pick_clips(split, int(sys.argv[2]) if len(sys.argv) > 2 else 0)
    labels = np.array([label for _, label in clips])
    model = load_model().to("mps")
    models, sizes = {}, {}
    chosen = plan()
    for name, bits in chosen.items():
        models[name], sizes[name] = shrink_mixed(model, bits)
    seen = answers(models, clips)
    result: dict = {
        "split": split,
        "fold": FOLD,
        "simulated": True,
        "activation_bits": 8,
    }
    for name, guesses in seen.items():
        rows = [
            [folder.name, EMOTIONS[label], EMOTIONS[guess], 0.0]
            for (folder, label), guess in zip(clips, guesses, strict=True)
        ]
        scores = score(rows)
        del scores["seconds_per_clip"]
        result[name] = {"size_mb": sizes[name], "block_bits": chosen[name]} | scores
    right = {name: np.array(guesses) == labels for name, guesses in seen.items()}
    result["uar_gaps"] = {
        "heatmap_way_minus_score_drop_way": uar_gap(
            right["heatmap_way"], right["score_drop_way"], labels
        ),
        "heatmap_way_minus_all_3_bit": uar_gap(
            right["heatmap_way"], right["all_3_bit"], labels
        ),
        "heatmap_way_minus_all_4_bit": uar_gap(
            right["heatmap_way"], right["all_4_bit"], labels
        ),
    }
    text = json.dumps(result, indent=2)
    if split != "test":
        print(text)
        return
    with (ROOT / f"results/step5_test{ENDING}.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["clip", "true", *seen])
        for i, (folder, label) in enumerate(clips):
            guesses = [EMOTIONS[seen[name][i]] for name in seen]
            writer.writerow([folder.name, EMOTIONS[label], *guesses])
    (ROOT / f"results/step5_test{ENDING}.json").write_text(text + "\n")


if __name__ == "__main__":
    main()
