"""Step 5: join the test results of all five folds. The rules are in D38.

The main number is the mean over the folds of UAR heatmap way minus score drop way.
"""

import csv
import json

import numpy as np

from step1_baseline import EMOTIONS, ROOT, SEED

DRAWS = 2000
FOLDS = range(1, 6)
PAIRS = [
    ("heatmap_way", "score_drop_way"),
    ("heatmap_way", "all_3_bit"),
    ("score_drop_way", "all_3_bit"),
    ("heatmap_way", "all_4_bit"),
]


def ending(fold: int) -> str:
    """Return the end of the file names of one fold."""
    return "" if fold == 1 else f"_fold{fold}"


def full_scores(fold: int) -> dict:
    """Read the test score of the full model."""
    files = (ROOT / "results").glob(f"step1_test_*_clips_mps{ending(fold)}.json")
    found = [json.loads(file.read_text()) for file in files]
    return next(scores for scores in found if scores["fold"] == fold)


def right_answers(fold: int) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """Return the true emotions, and for each model which answers are right."""
    with (ROOT / f"results/step5_test{ending(fold)}.csv").open() as file:
        rows = list(csv.DictReader(file))
    truth = np.array([EMOTIONS.index(row["true"]) for row in rows])
    names = {name for pair in PAIRS for name in pair}
    return truth, {
        name: np.array([row[name] == row["true"] for row in rows]) for name in names
    }


def gap(folds: list, first: str, second: str) -> dict:
    """Mean UAR gap over the folds. Clips are drawn again in each fold and emotion."""
    random = np.random.default_rng(SEED)
    each, draws = [], np.zeros(DRAWS)
    for truth, right in folds:
        points = 100 * (right[first].astype(float) - right[second])
        groups = [points[truth == k] for k in np.unique(truth)]
        each.append(round(float(np.mean([g.mean() for g in groups])), 2))
        for group in groups:
            picks = random.integers(0, len(group), (DRAWS, len(group)))
            draws += group[picks].mean(1) / len(groups) / len(folds)
    return {
        "each_fold": each,
        "folds_where_first_is_better": sum(value > 0 for value in each),
        "mean": round(float(np.mean(each)), 2),
        "95_percent_range": np.percentile(draws, [2.5, 97.5]).round(2).tolist(),
    }


def main() -> None:
    """Average the scores and compare the models over all folds."""
    tests = [
        json.loads((ROOT / f"results/step5_test{ending(fold)}.json").read_text())
        for fold in FOLDS
    ]
    models = {"full": [full_scores(fold) for fold in FOLDS]}
    models |= {k: [t[k] for t in tests] for k in tests[0] if "all_" in k or "way" in k}
    models = {k: v for k, v in models.items() if "WAR" in v[0]}
    result: dict = {"folds": len(tests), "draws": DRAWS, "seed": SEED, "models": {}}
    for name, scores in models.items():
        entry: dict = {}
        for kind in ("WAR", "UAR"):
            values = [score[kind] for score in scores]
            entry[kind] = {"mean": round(float(np.mean(values)), 2), "folds": values}
        entry["recall"] = {
            e: round(float(np.mean([s["recall"][e] for s in scores])), 2)
            for e in EMOTIONS
        }
        if "size_mb" in scores[0]:
            entry["size_mb"] = scores[0]["size_mb"]
            bits = [score["block_bits"] for score in scores]
            entry["blocks_at_4_bit"] = [
                [i + 1 for i, b in enumerate(row) if b == 4] for row in bits
            ]
        result["models"][name] = entry
    folds = [right_answers(fold) for fold in FOLDS]
    result["uar_gaps"] = {f"{a}_minus_{b}": gap(folds, a, b) for a, b in PAIRS}
    text = json.dumps(result, indent=2)
    (ROOT / "results/step5_all_folds.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
