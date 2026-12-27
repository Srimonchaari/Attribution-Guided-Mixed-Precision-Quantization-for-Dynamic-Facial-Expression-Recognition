"""Step 1 check: does hiding the red places hurt more than hiding random places?

Rule, fixed before the first run: the heatmap passes if, with 20 percent hidden,
the 95 percent interval of (drop for red minus drop for random) is above zero.
Random places are taken from patches that are not black, which is the harder test.
"""

import json

import numpy as np
import torch
from torch.nn.functional import avg_pool3d, interpolate

from step1_baseline import MEAN, ROOT, SEED, STD, load_clip, load_model, pick_clips
from step1_heatmap import BLOCK, grad_cam

CLIPS, SHARES, REPEATS = 100, (0.1, 0.2, 0.4), 3
MAIN_SHARE = 0.2


def hide(video: torch.Tensor, patches: torch.Tensor) -> torch.Tensor:
    """Cover the chosen patches of an 8 x 10 x 10 grid with the mean colour."""
    mask = torch.zeros(800)
    mask[patches] = 1
    cover = mask.view(1, 1, 8, 10, 10)
    return video * (1 - interpolate(cover, scale_factor=(2.0, 16.0, 16.0)))


def visible_patches(video: torch.Tensor) -> torch.Tensor:
    """Return the patches that are less than half black."""
    bright = ((video[0] * STD + MEAN).max(0).values > 0.03).float()
    return (avg_pool3d(bright[None, None], (2, 16, 16)).flatten() > 0.5).nonzero()[:, 0]


def drops(model: torch.nn.Module, video: torch.Tensor, device: str) -> list[list]:
    """Return for each share the score drop for red and for random places."""
    heat, emotion = grad_cam(model, video.to(device), BLOCK)
    order = heat.cpu().flatten().argsort(descending=True)
    visible = visible_patches(video)
    videos = [video]
    for share in SHARES:
        count = min(int(800 * share), len(visible))
        videos.append(hide(video, order[:count]))
        for _ in range(REPEATS):
            pick = visible[torch.randperm(len(visible))[:count]]
            videos.append(hide(video, pick))
    with torch.inference_mode():
        chance = model(torch.cat(videos).to(device)).softmax(1)[:, emotion].cpu()
    lost = (chance[0] - chance[1:]).view(len(SHARES), 1 + REPEATS)
    return [[float(row[0]), float(row[1:].mean())] for row in lost]


def summary(lost: np.ndarray) -> dict:
    """Return mean drops, in points of 100, and the interval of the difference."""
    gap = 100 * (lost[:, 0] - lost[:, 1])
    draws = np.random.default_rng(SEED).choice(gap, (5000, len(gap))).mean(1)
    low, high = np.percentile(draws, [2.5, 97.5])
    return {
        "drop_red": round(100 * float(lost[:, 0].mean()), 1),
        "drop_random": round(100 * float(lost[:, 1].mean()), 1),
        "difference": round(float(gap.mean()), 1),
        "interval_95": [round(float(low), 1), round(float(high), 1)],
        "clips_red_hurts_more": int((gap > 0).sum()),
    }


def main() -> None:
    """Run the hide test on training clips and save the result."""
    torch.manual_seed(SEED)
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    model = load_model().to(device)
    clips = pick_clips("train", CLIPS)
    lost = np.array([drops(model, load_clip(f)[:1], device) for f, _ in clips])
    result: dict = {
        f"hide_{round(100 * s)}_percent": summary(lost[:, i])
        for i, s in enumerate(SHARES)
    }
    main_result = result[f"hide_{round(100 * MAIN_SHARE)}_percent"]
    result["passed"] = main_result["interval_95"][0] > 0
    result |= {"clips": CLIPS, "split": "train", "block": BLOCK, "seed": SEED}
    out = ROOT / "results/step1_hide_test.json"
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
