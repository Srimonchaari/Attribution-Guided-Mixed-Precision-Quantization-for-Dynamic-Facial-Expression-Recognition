"""Step 1, second half: draw a Grad CAM heatmap for one training clip."""

import argparse

import numpy as np
import torch
from einops import rearrange
from PIL import Image

from step1_baseline import EMOTIONS, MEAN, ROOT, STD, load_clip, load_model, pick_clips

BLOCK = 15  # block 16 has no gradient on the patches, see notes/why.md


def grad_cam(
    model: torch.nn.Module, video: torch.Tensor, block: int, target: int | None = None
) -> tuple[torch.Tensor, int]:
    """Return a heatmap of 8 times x 10 x 10 patches and the emotion explained."""
    kept = []
    layer = model.get_submodule(f"blocks.{block - 1}")
    hook = layer.register_forward_hook(lambda _m, _i, out: kept.append(out))
    scores = model(video)
    hook.remove()
    emotion = int(scores.argmax()) if target is None else target
    slope = torch.autograd.grad(scores[0, emotion], kept[0])[0]
    patches, slope = kept[0][:, 1:].detach(), slope[:, 1:]  # drop the summary tokens
    weight = slope.mean(dim=(0, 1))
    heat = (patches * weight).sum(-1).relu()
    grid = "(nt nh nw) (t h w) -> (nt t) (nh h) (nw w)"
    return rearrange(heat, grid, nt=4, nh=2, nw=1, t=2, h=5, w=10), emotion


def overlay(frame: torch.Tensor, heat: np.ndarray) -> Image.Image:
    """Paint one heatmap (0 to 1) on one frame. Yellow is warm, red is hot."""
    size = (240, 240)
    face = Image.fromarray((frame.permute(1, 2, 0).numpy() * 255).astype("uint8"))
    small = Image.fromarray((heat * 255).astype("uint8"))
    big = np.array(small.resize(size, Image.Resampling.BICUBIC)) / 255
    colour = np.stack([np.ones_like(big), 1 - big, np.zeros_like(big)], -1) * 255
    alpha = 0.65 * big[..., None]
    mixed = np.array(face.resize(size)) * (1 - alpha) + colour * alpha
    return Image.fromarray(mixed.astype("uint8"))


def main() -> None:
    """Save original frames on top and heatmaps below for one clip."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--clip", type=int, default=0, help="place in the 10 clips")
    args = parser.parse_args()
    folder, label = pick_clips("train", 10)[args.clip]
    model, video = load_model(), load_clip(folder)[:1]
    heat, guess = grad_cam(model, video, BLOCK)
    scale = (heat / heat.max().clamp(min=1e-12)).numpy()
    frames = (video[0] * STD + MEAN).clamp(0, 1)
    sheet = Image.new("RGB", (4 * 250 - 10, 490), "white")
    for column, time in enumerate((0, 2, 4, 6)):
        frame = frames[:, 2 * time]
        sheet.paste(overlay(frame, np.zeros((10, 10))), (250 * column, 0))
        sheet.paste(overlay(frame, scale[time]), (250 * column, 250))
    out = ROOT / f"results/heatmaps/step1_{folder.name}.png"
    out.parent.mkdir(exist_ok=True)
    sheet.save(out)
    print(f"{out.name}: true {EMOTIONS[label]}, predicted {EMOTIONS[guess]}")


if __name__ == "__main__":
    main()
