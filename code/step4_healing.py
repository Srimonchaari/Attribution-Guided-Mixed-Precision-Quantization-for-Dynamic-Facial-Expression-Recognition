"""Step 4: start with 3 bit in all blocks and upgrade one block at a time to 4 bit.

Two orders: largest heatmap change first, or largest score drop first. Both come
from the 2 bit test of step 3. After each upgrade both models have the same size.
Simulated, weights only, first view of each validation clip.
"""

import json

import numpy as np
import torch

from step1_baseline import ENDING, ROOT, SEED, load_clip, load_model, pick_clips
from step2_uniform import shrink_mixed

LOW, HIGH, BATCH, DRAWS = 3, 4, 10, 2000


def orders() -> dict[str, list[int]]:
    """Return the blocks, most important first. Equal score drops: use confidence."""
    text = (ROOT / f"results/step3_one_block_2bit{ENDING}.json").read_text()
    blocks = json.loads(text)["blocks"]
    by_heat = sorted(blocks, key=lambda b: -b["heatmap_change"])
    by_score = sorted(blocks, key=lambda b: (-b["uar_drop"], -b["confidence_drop"]))
    return {
        "heatmap": [b["block"] for b in by_heat],
        "score_drop": [b["block"] for b in by_score],
    }


def right_answers(model, videos: torch.Tensor, labels: np.ndarray) -> np.ndarray:
    """Return for every clip if the answer is right."""
    with torch.inference_mode():
        parts = [model(part.to("mps")).argmax(1).cpu() for part in videos.split(BATCH)]
    return torch.cat(parts).numpy() == labels


def main() -> None:
    """Heal the model in both orders and compare them."""
    clips = sorted(pick_clips("validation", 0), key=lambda clip: clip[1])
    labels = np.array([label for _, label in clips])
    videos = torch.stack([load_clip(folder)[0] for folder, _ in clips])
    model = load_model().to("mps")
    plan, seen, sizes = orders(), {}, {}
    table: dict[str, np.ndarray] = {}
    for name, order in plan.items():
        rows = []
        for count in range(17):
            healed = frozenset(order[:count])
            if healed not in seen:
                bits = [HIGH if i + 1 in healed else LOW for i in range(16)]
                small, sizes[count] = shrink_mixed(model, bits)
                seen[healed] = right_answers(small, videos, labels)
            rows.append(seen[healed])
        table[name] = np.array(rows)
    # Every emotion has the same number of clips, so the share of right answers is UAR.
    gap = (table["heatmap"][1:16].astype(float) - table["score_drop"][1:16]).mean(0)
    by_emotion = 100 * gap.reshape(7, -1)
    picks = np.random.default_rng(SEED).integers(0, by_emotion.shape[1], (DRAWS, 7, 50))
    draws = np.take_along_axis(by_emotion[None], picks, axis=2).mean((1, 2))
    result = {
        "clips": len(clips),
        "split": "validation, taken from train",
        "seed": SEED,
        "simulated": True,
        "bits": [LOW, HIGH],
        "full_model_uar": round(100 * right_answers(model, videos, labels).mean(), 2),
        "orders": plan,
        "size_mb": [sizes[count] for count in range(17)],
        "uar": {k: (100 * v.mean(1)).round(2).tolist() for k, v in table.items()},
        "mean_uar_steps_1_to_15": {
            k: round(100 * float(v[1:16].mean()), 2) for k, v in table.items()
        },
        "heatmap_minus_score_drop": {
            "value": round(float(by_emotion.mean()), 2),
            "95_percent_range": np.percentile(draws, [2.5, 97.5]).round(2).tolist(),
        },
    }
    text = json.dumps(result, indent=2)
    (ROOT / f"results/step4_healing{ENDING}.json").write_text(text + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
