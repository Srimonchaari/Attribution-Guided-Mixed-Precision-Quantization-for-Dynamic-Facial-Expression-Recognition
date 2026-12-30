"""Step 3: shrink one block at a time to a few bits and measure two things.

Score drop: how much the answers get worse (sensitivity).
Heatmap change: how much the places that count for the answer change (attribution).
Simulated, weights only, first view of each validation clip.
"""

import csv
import json
import sys

import numpy as np
import torch

from step1_baseline import (
    EMOTIONS,
    ENDING,
    ROOT,
    SEED,
    load_clip,
    load_model,
    pick_clips,
)
from step1_heatmap import BLOCK, grad_cam
from step2_shrink_all import round_weight

BITS = 4


def look(model: torch.nn.Module, video: torch.Tensor, emotion: int | None) -> tuple:
    """Return the chances, the heatmap and the emotion the heatmap explains."""
    kept = []
    hook = model.register_forward_hook(lambda _m, _i, out: kept.append(out.detach()))
    heat, explained = grad_cam(model, video, BLOCK, emotion)
    hook.remove()
    chance = kept[0].softmax(1)[0].cpu().numpy()
    return chance, heat.cpu().flatten().numpy(), explained


def look_all(model: torch.nn.Module, videos: list, emotions: list) -> list[tuple]:
    """Look at every clip."""
    pairs = zip(videos, emotions, strict=True)
    return [look(model, video.to("mps"), emotion) for video, emotion in pairs]


def look_with_small_block(
    model, number: int, bits: int, videos: list, emotions: list
) -> list:
    """Shrink one block, look at every clip, then put the block back."""
    block = model.blocks[number - 1]
    layers = [m for m in block.modules() if isinstance(m, torch.nn.Linear)]
    saved = [layer.weight.detach().clone() for layer in layers]
    with torch.no_grad():
        for layer in layers:
            layer.weight.copy_(round_weight(layer.weight, bits))
    seen = look_all(model, videos, emotions)
    with torch.no_grad():
        for layer, weight in zip(layers, saved, strict=True):
            layer.weight.copy_(weight)
    return seen


def uar(seen: list[tuple], labels: np.ndarray) -> float:
    """Average the recall over the emotions, in percent."""
    right = np.array([s[0].argmax() for s in seen]) == labels
    return 100 * float(np.mean([right[labels == k].mean() for k in np.unique(labels)]))


def per_clip(full: list[tuple], small: list[tuple]) -> tuple[np.ndarray, np.ndarray]:
    """Return confidence drop (points) and heatmap change for every clip."""
    pairs = list(zip(full, small, strict=True))
    drop = [100 * (a[0][a[2]] - b[0][a[2]]) for a, b in pairs]
    change = [1 - np.corrcoef(a[1], b[1])[0, 1] for a, b in pairs]
    return np.array(drop), np.array(change)


def rank_match(first: list[float], second: list[float]) -> float:
    """Compare two orders of the blocks (Spearman). 1 same, 0 unrelated."""
    ranks = [
        np.unique(x, return_inverse=True, return_counts=True) for x in (first, second)
    ]
    places = [(np.cumsum(n) - (n - 1) / 2)[i] for _, i, n in ranks]
    return round(float(np.corrcoef(places[0], places[1])[0, 1]), 3)


def main() -> None:
    """Test all blocks. Give the bits, for example: step3_one_block.py 3."""
    bits = int(sys.argv[1]) if len(sys.argv) > 1 else BITS
    clips = pick_clips("validation", 0)
    labels = np.array([label for _, label in clips])
    videos = [load_clip(folder)[:1] for folder, _ in clips]
    model = load_model().to("mps")
    full = look_all(model, videos, [None] * len(videos))
    emotions = [f[2] for f in full]
    start, blocks, rows = uar(full, labels), [], []
    for number in range(1, 17):
        small = look_with_small_block(model, number, bits, videos, emotions)
        drop, change = per_clip(full, small)
        blocks.append(
            {
                "block": number,
                "uar_drop": round(start - uar(small, labels), 2),
                "confidence_drop": round(float(drop.mean()), 2),
                "heatmap_change": round(float(np.nanmean(change)), 4),
                "clips_without_heatmap": int(np.isnan(change).sum()),
            }
        )
        names = [folder.name for folder, _ in clips]
        guesses = [EMOTIONS[int(s[0].argmax())] for s in small]
        rows += zip([number] * len(names), names, guesses, drop, change, strict=True)
        print(blocks[-1], flush=True)
    again = per_clip(full, look_all(model, videos, emotions))
    heat = [b["heatmap_change"] for b in blocks]
    result = {
        "clips": len(clips),
        "split": "validation, taken from train",
        "bits": bits,
        "seed": SEED,
        "simulated": True,
        "full_model_uar": round(start, 2),
        "largest_difference_after_putting_blocks_back": float(np.abs(again).max()),
        "order_match_heatmap_and_uar_drop": rank_match(
            heat, [b["uar_drop"] for b in blocks]
        ),
        "order_match_heatmap_and_confidence_drop": rank_match(
            heat, [b["confidence_drop"] for b in blocks]
        ),
        "blocks": blocks,
    }
    name = "step3_one_block" + ("" if bits == BITS else f"_{bits}bit") + ENDING
    with (ROOT / f"results/{name}.csv").open("w", newline="") as file:
        head = ["block", "clip", "predicted", "confidence_drop", "heatmap_change"]
        csv.writer(file).writerows([head, *rows])
    (ROOT / f"results/{name}.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "blocks"}, indent=2))


if __name__ == "__main__":
    main()
