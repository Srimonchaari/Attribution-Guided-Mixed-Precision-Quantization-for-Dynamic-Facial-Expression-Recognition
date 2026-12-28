"""Step 6: run the model on one free clip, for the example in the method figures.

The clip is not from DFEW and is not used for any score. It is cut to the face and
saved as pictures in data/processed/example_clip. Weights only, fold 1, simulated.
"""

import json

import numpy as np
from PIL import Image

from step1_baseline import EMOTIONS, ROOT, STEP, load_clip, load_model
from step3_one_block import look_all, look_with_small_block, per_clip

FOLDER = ROOT / "data/processed/example_clip"
SHOWN = (0, 5, 15)  # the frames in the figure, out of the 16 the model sees
BLOCK, BITS = 1, 2


def describe(seen: tuple) -> dict:
    """Return the answer, its chance and the heatmap (mean over time, 0 to 1)."""
    heat = seen[1].reshape(8, 10, 10).mean(0)
    return {
        "answer": EMOTIONS[int(seen[0].argmax())],
        "chance": round(100 * float(seen[0].max()), 1),
        "heatmap": (heat / heat.max()).astype(float).round(2).tolist(),
    }


def main() -> None:
    """Save the answers, both heatmaps and the three frames."""
    videos = [load_clip(FOLDER)[:1]]
    model = load_model().to("mps")
    full = look_all(model, videos, [None])
    small = look_with_small_block(model, BLOCK, BITS, videos, [full[0][2]])
    result = {
        "clip": "https://commons.wikimedia.org/wiki/File:20140529_-_Smiling.webm",
        "author": "Clément Bucco-Lechat",
        "licence": "CC BY-SA 3.0",
        "simulated": True,
        "block": BLOCK,
        "bits": BITS,
        "heatmap_change": round(float(per_clip(full, small)[1][0]), 2),
        "full_model": describe(full[0]),
        "block_shrunk": describe(small[0]),
    }
    path = ROOT / "results/step6_example_clip.json"
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    files = sorted(FOLDER.glob("*.jpg"))[::STEP]
    frames = [np.array(Image.open(files[n])) for n in SHOWN]
    Image.fromarray(np.hstack(frames)).save(ROOT / "thesis/example_frames.png")
    print(result["full_model"]["answer"], result["block_shrunk"]["answer"])


if __name__ == "__main__":
    main()
