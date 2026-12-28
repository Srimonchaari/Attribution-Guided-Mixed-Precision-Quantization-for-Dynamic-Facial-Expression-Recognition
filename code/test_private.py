"""Check 5: is there any private file in the public repo? Needs only pytest."""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ("data/", "models/", "notes/", "archive/private/", "results/heatmaps/")
KINDS = set(
    [
        ".jpg",
        ".jpeg",
        ".png",
        ".gif",
        ".bmp",
        ".webp",
        ".mp4",
        ".avi",
        ".mov",
        ".npy",
        ".npz",
        ".pt",
        ".pth",
        ".ckpt",
        ".safetensors",
        ".onnx",
        ".zip",
        ".tar",
        ".gz",
        ".7z",
        ".rar",
        ".csv",
        ".xlsx",
    ]
)
MOST = 20  # a longer list could hold one answer or label for each clip


def tracked() -> list[str]:
    """Return every file that git would publish."""
    done = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True, check=True
    )
    return [name for name in done.stdout.split("\0") if name]


def longest(data) -> int:
    """Return the length of the longest list or group in a result file."""
    if not isinstance(data, dict | list):
        return 0
    inside = data.values() if isinstance(data, dict) else data
    return max(len(data), *map(longest, inside), 0)


def test_no_private_folder() -> None:
    """Data, models and notes stay on my computer. Only .gitkeep is allowed."""
    found = [f for f in tracked() if f.startswith(FOLDERS)]
    assert [f for f in found if not f.endswith(".gitkeep")] == []


def test_no_private_kind_of_file() -> None:
    """No pictures, videos, model files, packed files, tables or task sheet."""
    names = tracked()
    assert [f for f in names if Path(f).suffix.lower() in KINDS] == []
    assert [f for f in names if Path(f).name == "task_sheet.pdf"] == []


def test_no_picture_inside_svg() -> None:
    """A face could also hide inside an svg."""
    drawings = [f for f in tracked() if f.endswith((".svg", ".drawio"))]
    texts = {f: (ROOT / f).read_text() for f in drawings}
    assert [f for f, text in texts.items() if "data:image" in text] == []


def test_results_hold_no_single_clips() -> None:
    """Result files hold only summaries, not one line for each clip."""
    files = [f for f in tracked() if f.startswith("results/") and f.endswith(".json")]
    sizes = {f: longest(json.loads((ROOT / f).read_text())) for f in files}
    assert {f: size for f, size in sizes.items() if size > MOST} == {}
