"""Step 3, check: which part breaks the model at 4 bit, the blocks or the rest?

Simulated, weights only, first view of each validation clip.
"""

import copy
import json

import numpy as np
import torch

from step1_baseline import ROOT, SEED, load_clip, load_model, pick_clips
from step2_shrink_all import round_weight
from step3_one_block import BITS, look_all, per_clip, uar

PARTS = {
    "first_layer_only": ("patch_embed",),
    "last_layer_only": ("head",),
    "blocks_1_to_16": ("blocks",),
    "blocks_2_to_16": tuple(f"blocks.{i}" for i in range(1, 16)),
    "everything": ("patch_embed", "blocks", "head"),
}


def shrink_parts(model: torch.nn.Module, parts: tuple[str, ...]) -> torch.nn.Module:
    """Return a copy with only the named parts rounded."""
    small = copy.deepcopy(model)
    with torch.no_grad():
        for part in parts:
            for module in small.get_submodule(part).modules():
                if isinstance(module, torch.nn.Linear | torch.nn.Conv3d):
                    module.weight.copy_(round_weight(module.weight, BITS))
    return small


def main() -> None:
    """Shrink each group of parts and compare with the full model."""
    clips = pick_clips("validation", 0)
    labels = np.array([label for _, label in clips])
    videos = [load_clip(folder)[:1] for folder, _ in clips]
    model = load_model().to("mps")
    full = look_all(model, videos, [None] * len(videos))
    emotions = [f[2] for f in full]
    result: dict = {"clips": len(clips), "split": "validation, taken from train"}
    result |= {"bits": BITS, "seed": SEED, "simulated": True}
    result["full_model_uar"] = round(uar(full, labels), 2)
    for name, parts in PARTS.items():
        small = look_all(shrink_parts(model, parts), videos, emotions)
        drop, change = per_clip(full, small)
        result[name] = {
            "uar": round(uar(small, labels), 2),
            "confidence_drop": round(float(drop.mean()), 2),
            "heatmap_change": round(float(np.nanmean(change)), 4),
        }
        print(name, result[name], flush=True)
    text = json.dumps(result, indent=2)
    (ROOT / "results/step3_check_parts.json").write_text(text + "\n")


if __name__ == "__main__":
    main()
