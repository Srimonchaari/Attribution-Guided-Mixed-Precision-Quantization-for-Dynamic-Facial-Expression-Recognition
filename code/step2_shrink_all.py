"""Step 2, first look: shrink the whole model and compare with the full model.

Weights are the stored numbers. Activations are the numbers that flow through.

Simulated: weights are rounded to few bits but still stored as 32 bit numbers.
Speed is therefore not measured here, and the size is calculated.
"""

import copy
import json
from collections.abc import Iterator
from contextlib import contextmanager

import numpy as np
import torch

from step1_baseline import ROOT, SEED, load_clip, load_model, pick_clips
from step1_heatmap import BLOCK, grad_cam

CLIPS = 100
SETTINGS = ((8, 32), (6, 32), (4, 32), (8, 8), (4, 8))  # weight, activation bits


def round_weight(weight: torch.Tensor, bits: int) -> torch.Tensor:
    """Round each output row to whole steps. 8 bit has steps from -127 to 127."""
    top = 2 ** (bits - 1) - 1
    rows = weight.flatten(1)
    step = rows.abs().amax(1, keepdim=True).clamp(min=1e-12) / top
    return ((rows / step).round() * step).view_as(weight)


def shrink(model: torch.nn.Module, bits: int) -> torch.nn.Module:
    """Return a copy with every weight matrix rounded. Bias and norms stay full."""
    small = copy.deepcopy(model)
    with torch.no_grad():
        for module in small.modules():
            if isinstance(module, torch.nn.Linear | torch.nn.Conv3d):
                module.weight.copy_(round_weight(module.weight, bits))
    return small


def round_flow(flow: torch.Tensor, bits: int) -> torch.Tensor:
    """Round activations between their own lowest and highest value."""
    low, high = flow.detach().amin(), flow.detach().amax()
    step = (high - low).clamp(min=1e-12) / (2**bits - 1)
    rounded = ((flow - low) / step).round() * step + low
    return flow + (rounded - flow).detach()  # the gradient passes unchanged


@contextmanager
def shrunk_flow(bits: int) -> Iterator[None]:
    """Round the input of every linear layer while this is active."""
    plain = torch.nn.functional.linear
    if bits < 32:
        torch.nn.functional.linear = lambda input, weight, bias=None: plain(
            round_flow(input, bits), weight, bias
        )
    try:
        yield
    finally:
        torch.nn.functional.linear = plain


def size_mb(model: torch.nn.Module, bits: int) -> float:
    """Calculate the size: shrunk weights, one step per row, the rest in 32 bit."""
    total = sum(p.numel() for p in model.parameters()) * 32
    for module in model.modules():
        if isinstance(module, torch.nn.Linear | torch.nn.Conv3d) and bits < 32:
            total -= module.weight.numel() * (32 - bits)
            total += module.weight.shape[0] * 32
    return round(total / 8 / 1e6, 1)


def look(model: torch.nn.Module, video: torch.Tensor, emotion: int | None) -> tuple:
    """Return the answer, the chances and the heatmap for one clip."""
    heat, explained = grad_cam(model, video, BLOCK, emotion)
    with torch.inference_mode():
        chance = model(video).softmax(1)[0].cpu()
    return int(chance.argmax()), chance, heat.cpu().flatten().numpy(), explained


def compare(full: list, small: list, labels: list[int]) -> dict:
    """Compare a shrunk model with the full model over all clips."""
    alike = [np.corrcoef(a[2], b[2])[0, 1] for a, b in zip(full, small, strict=True)]
    lost = [a[1][a[0]] - b[1][a[0]] for a, b in zip(full, small, strict=True)]
    pairs = zip(full, small, strict=True)
    return {
        "right": sum(b[0] == y for b, y in zip(small, labels, strict=True)),
        "same_answer_as_full": sum(a[0] == b[0] for a, b in pairs),
        "confidence_drop": round(100 * float(np.mean(lost)), 2),
        "heatmap_correlation": round(float(np.nanmean(alike)), 3),
    }


def main() -> None:
    """Compare each setting with the full model on training clips."""
    torch.manual_seed(SEED)
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    model = load_model()
    clips = pick_clips("train", CLIPS)
    labels = [label for _, label in clips]
    videos = [load_clip(folder)[:1].to(device) for folder, _ in clips]
    result: dict = {"clips": CLIPS, "split": "train", "seed": SEED, "simulated": True}
    full = [look(model.to(device), video, None) for video in videos]
    result["32_bit"] = {"size_mb": size_mb(model, 32)} | compare(full, full, labels)
    for bits, flow_bits in SETTINGS:
        small = shrink(model, bits)
        with shrunk_flow(flow_bits):
            seen = [look(small, v, f[3]) for v, f in zip(videos, full, strict=True)]
        name = f"weights_{bits}_activations_{flow_bits}"
        size = {"size_mb": size_mb(model, bits)}
        result[name] = size | compare(full, seen, labels)
    out = ROOT / "results/step2_first_look.json"
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
