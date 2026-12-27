"""Step 2: give all 16 blocks the same few bits and compare with the full model.

First and last layer stay at 8 bit (D30). Simulated, weights only, first view of
each validation clip. The size is calculated.
"""

import copy
import json

import numpy as np
import torch

from step1_baseline import ROOT, SEED, load_clip, load_model, pick_clips
from step2_shrink_all import round_weight
from step3_one_block import look_all, per_clip, uar

EDGE_BITS = 8


def weight_layers(
    model: torch.nn.Module,
) -> dict[str, torch.nn.Linear | torch.nn.Conv3d]:
    """Return every layer with a weight matrix, by name."""
    return {
        name: layer
        for name, layer in model.named_modules()
        if isinstance(layer, torch.nn.Linear | torch.nn.Conv3d)
    }


def shrink_mixed(model: torch.nn.Module, bits: list[int]) -> tuple:
    """Return a copy with bits[i] for block i + 1, and its calculated size in MB."""
    small = copy.deepcopy(model)
    size = sum(p.numel() for p in model.parameters()) * 32
    with torch.no_grad():
        for name, layer in weight_layers(small).items():
            inside = name.startswith("blocks.")
            use = bits[int(name.split(".")[1])] if inside else EDGE_BITS
            layer.weight.copy_(round_weight(layer.weight, use))
            size += layer.weight.numel() * (use - 32) + layer.weight.shape[0] * 32
    return small, round(size / 8 / 1e6, 1)


def main() -> None:
    """Try 8, 4, 3 and 2 bit in all blocks."""
    clips = pick_clips("validation", 0)
    labels = np.array([label for _, label in clips])
    videos = [load_clip(folder)[:1] for folder, _ in clips]
    model = load_model().to("mps")
    full = look_all(model, videos, [None] * len(videos))
    result: dict = {"clips": len(clips), "split": "validation, taken from train"}
    result |= {"seed": SEED, "simulated": True, "first_and_last_layer_bits": EDGE_BITS}
    result["full_model_uar"] = round(uar(full, labels), 2)
    for bits in (8, 4, 3, 2):
        small, size = shrink_mixed(model, [bits] * 16)
        seen = look_all(small, videos, [f[2] for f in full])
        drop, change = per_clip(full, seen)
        result[f"all_blocks_{bits}_bit"] = {
            "size_mb": size,
            "uar": round(uar(seen, labels), 2),
            "confidence_drop": round(float(drop.mean()), 2),
            "heatmap_change": round(float(np.nanmean(change)), 4),
            "clips_without_heatmap": int(np.isnan(change).sum()),
        }
    text = json.dumps(result, indent=2)
    (ROOT / "results/step2_uniform.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
