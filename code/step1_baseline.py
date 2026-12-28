"""Step 1: run the full precision model on one DFEW fold and save its scores.

The fold is 1, or set it in front of any step: FOLD=2 python code/step1_baseline.py.
"""

import argparse
import csv
import json
import os
import random
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FOLD = int(os.environ.get("FOLD", "1"))
ENDING = "" if FOLD == 1 else f"_fold{FOLD}"  # for the names of result files
WEIGHTS = ROOT / f"models/mae_dfer_dfew_fold{FOLD}.pth"
DATA = ROOT / "data/processed"
EMOTIONS = ["happy", "sad", "neutral", "angry", "surprise", "disgust", "fear"]
SEED = 0
FRAMES, STEP, SIZE = 16, 4, 160  # settings of the authors
MEAN = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(3, 1, 1, 1)


def build_model(init_scale: float = 0.001) -> torch.nn.Module:
    """Build the authors' model with random weights."""
    sys.path.insert(0, str(ROOT / "models/mae_dfer"))
    from modeling_finetune import (  # pyright: ignore[reportMissingImports]
        vit_base_dim512_no_depth_patch16_160,
    )

    model = vit_base_dim512_no_depth_patch16_160(
        num_classes=7,
        all_frames=FRAMES,
        tubelet_size=2,
        depth=16,
        use_mean_pooling=True,
        init_scale=init_scale,
        attn_type="local_global",
        lg_region_size=[2, 5, 10],
        lg_first_attn_type="self",
        lg_third_attn_type="cross",
        lg_classify_token_type="region",
    )
    return model.eval()


def load_model() -> torch.nn.Module:
    """Build the model and load the weights of the fold safely."""
    scalar = (np._core.multiarray.scalar, "numpy.core.multiarray.scalar")  # pyright: ignore
    kinds = [np.dtype, type(np.dtype("f8")), type(np.dtype("i8"))]
    torch.serialization.add_safe_globals([scalar, argparse.Namespace, *kinds])
    saved = torch.load(WEIGHTS, map_location="cpu", weights_only=True)
    model = build_model(saved["args"].init_scale)
    model.load_state_dict(saved["model"], strict=True)
    return model.eval()


def load_clip(folder: Path) -> torch.Tensor:
    """Return two views of a clip, its start and its end, like the authors."""
    files = sorted(folder.glob("*.jpg"))[::STEP]
    files += [files[-1]] * (FRAMES - len(files))
    size = (SIZE, SIZE)
    images = [
        np.array(Image.open(f).convert("RGB").resize(size, Image.Resampling.BILINEAR))
        for f in files
    ]
    video = torch.from_numpy(np.stack(images)).permute(3, 0, 1, 2).float() / 255
    video = (video - MEAN) / STD
    return torch.stack([video[:, :FRAMES], video[:, -FRAMES:]])


def pick_clips(split: str, count: int) -> list[tuple[Path, int]]:
    """Pick random clips of one split, always the same ones. Count 0 means all."""
    folders = {f.name: f for f in DATA.glob("clip_224x224_part_*/*")}
    lines = (DATA / f"dfew_fold{FOLD}_{split}.csv").read_text().splitlines()
    rows = [line.split() for line in lines]
    clips = sorted((folders[Path(path).name], int(label)) for path, label in rows)
    return random.Random(SEED).sample(clips, count or len(clips))


def score(rows: list[list]) -> dict:
    """Compute WAR, UAR and the recall of each emotion, in percent."""
    recall = {}
    for emotion in EMOTIONS:
        hits = [row[1] == row[2] for row in rows if row[1] == emotion]
        if hits:
            recall[emotion] = round(100 * sum(hits) / len(hits), 2)
    right = sum(row[1] == row[2] for row in rows)
    return {
        "clips": len(rows),
        "WAR": round(100 * right / len(rows), 2),
        "UAR": round(statistics.mean(recall.values()), 2),
        "recall": recall,
        "seconds_per_clip": round(statistics.median(row[3] for row in rows), 3),
        "seed": SEED,
    }


def predict(clips: list[tuple[Path, int]], device: str) -> list[list]:
    """Return clip name, true emotion, predicted emotion and seconds."""
    model = load_model().to(device)
    rows = []
    with torch.inference_mode():
        model(load_clip(clips[0][0]).to(device))  # warm up, not timed
        for folder, label in clips:
            video = load_clip(folder)
            start = time.perf_counter()
            guess = int(model(video.to(device)).softmax(1).mean(0).argmax())
            seconds = round(time.perf_counter() - start, 3)
            rows.append([folder.name, EMOTIONS[label], EMOTIONS[guess], seconds])
    return rows


def main() -> None:
    """Run the model on the chosen clips and save answers and scores."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["train", "test"], default="train")
    parser.add_argument("--count", type=int, default=10, help="0 means all clips")
    parser.add_argument("--device", choices=["cpu", "mps"], default="cpu")
    args = parser.parse_args()
    rows = predict(pick_clips(args.split, args.count), args.device)
    scores = score(rows) | {"split": args.split, "fold": FOLD, "device": args.device}
    name = f"step1_{args.split}_{len(rows)}_clips_{args.device}{ENDING}"
    with (ROOT / f"results/{name}.csv").open("w", newline="") as file:
        csv.writer(file).writerows([["clip", "true", "predicted", "seconds"], *rows])
    (ROOT / f"results/{name}.json").write_text(json.dumps(scores, indent=2) + "\n")
    print(json.dumps(scores, indent=2))


if __name__ == "__main__":
    main()
