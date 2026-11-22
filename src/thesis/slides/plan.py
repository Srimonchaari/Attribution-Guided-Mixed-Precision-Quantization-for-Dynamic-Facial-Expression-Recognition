"""The thesis work plan, shared by every deck and image that shows it."""

# Each row: label, first week, last week, bar style. Week 1 starts on 26 Oct 2026.
PLAN_ROWS: list[tuple[str, int, int, str]] = [
    ("Setup: model, data, baseline", 1, 4, "main"),
    ("Uniform quantization", 5, 7, "main"),
    ("Component analysis", 8, 11, "main"),
    ("Attribution guided mixed precision", 12, 15, "main"),
    ("Evaluation and comparison", 16, 17, "main"),
    ("Writing and defense", 8, 20, "light"),
    ("Optional research paper", 18, 24, "optional"),
]
