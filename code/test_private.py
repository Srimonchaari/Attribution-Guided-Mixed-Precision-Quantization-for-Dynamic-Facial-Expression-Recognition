"""Check 5: is there any private file in the public repo? Needs only pytest."""

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = (
    "data/",
    "models/",
    "notes/",
    "archive/",
    "thesis/slide_style/",
    "results/heatmaps/",
)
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
# The only allowed face: three frames of a free clip (CC BY-SA 3.0), not from DFEW.
FREE_FRAMES = "thesis/example_frames.png"
FREE_HASH = "34f001cc46a2debe441623da55ce4e58db452e4d40c06ceb9d0b869cb9400b4d"
SHOW_FREE_FRAMES = ["thesis/method_picture.svg", "thesis/model_picture.svg"]
# The task sheet, public since 2026-12-28 by my decision: the sheet and its page 1.
TASK_SHEET = "docs/task_sheet.pdf"
TASK_PICTURE = "docs/task_sheet_page_1.png"
TASK_FILES = {
    TASK_SHEET: "bbfce2b1161212da0c1a36b4bfb8003406338f2ccf44471738975c86d4ab2cff",
    TASK_PICTURE: "14289889f892d97e7a8be81ba93ca1cb49eaf3b4acbd779b06d2148717e2bbdf",
}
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
    """No pictures, videos, model files, packed files, tables or other PDFs."""
    names = [f for f in tracked() if f != FREE_FRAMES and f not in TASK_FILES]
    assert [f for f in names if Path(f).suffix.lower() in KINDS] == []
    assert [f for f in names if Path(f).name == "task_sheet.pdf"] == []


def test_free_frames() -> None:
    """The one allowed picture is still the free one."""
    picture = (ROOT / FREE_FRAMES).read_bytes()
    assert hashlib.sha256(picture).hexdigest() == FREE_HASH


def test_task_sheet() -> None:
    """The public task sheet and its picture are the ones I allowed."""
    for name, code in TASK_FILES.items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == code


def test_no_picture_inside_svg() -> None:
    """A face could also hide inside an svg. test_graphs checks the two allowed ones."""
    drawings = [f for f in tracked() if f.endswith((".svg", ".drawio"))]
    texts = {f: (ROOT / f).read_text() for f in drawings}
    assert [
        f
        for f, text in texts.items()
        if "data:image" in text and f not in SHOW_FREE_FRAMES
    ] == []


def test_results_hold_no_single_clips() -> None:
    """Result files hold only summaries, not one line for each clip."""
    files = [f for f in tracked() if f.startswith("results/") and f.endswith(".json")]
    sizes = {f: longest(json.loads((ROOT / f).read_text())) for f in files}
    assert {f: size for f, size in sizes.items() if size > MOST} == {}
