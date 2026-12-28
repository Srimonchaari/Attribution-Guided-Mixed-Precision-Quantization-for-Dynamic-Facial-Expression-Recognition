"""Step 5: compare the two ways with 4 random blocks over all five folds.

The rule is D42 and was fixed before the test. Run it after step5_random.py.
One number was added after the result: the comparison with only those random sets
that contain block 1 (D43).
"""

import csv
import json
from pathlib import Path

import numpy as np

from step1_baseline import EMOTIONS, ROOT, SEED
from step5_all_folds import DRAWS, FOLDS, ending

WAYS = ("heatmap_way", "score_drop_way")


def read_fold(folder: Path, fold: int) -> tuple[np.ndarray, dict, dict]:
    """Return the true emotions and the right answers of both ways and all sets."""
    tables = []
    for name in ("step5_test", "step5_random"):
        with (folder / f"{name}{ending(fold)}.csv").open() as file:
            tables.append(list(csv.DictReader(file)))
    ours, chance = tables
    if [row["clip"] for row in ours] != [row["clip"] for row in chance]:
        raise ValueError(f"fold {fold}: the clips are not the same")
    truth = np.array([EMOTIONS.index(row["true"]) for row in ours])

    def right(table: list, name: str) -> np.ndarray:
        return np.array([row[name] == row["true"] for row in table], dtype=float)

    names = [name for name in chance[0] if name.startswith("random_")]
    ways = {way: right(ours, way) for way in WAYS}
    return truth, ways, {name: right(chance, name) for name in names}


def uar(right: np.ndarray, truth: np.ndarray) -> float:
    """Average the recall over the emotions, in percent."""
    return 100 * float(np.mean([right[truth == k].mean() for k in np.unique(truth)]))


def gap(folds: list, way: str, start: str = "random_") -> dict:
    """UAR of one way minus the mean of the random sets. Draws clips and sets again.

    Only sets whose name begins with start count. "random_1_" means with block 1.
    """
    picker = np.random.default_rng(SEED)
    each, draws = [], np.zeros(DRAWS)
    for truth, ways, sets in folds:
        chance = np.array([r for name, r in sets.items() if name.startswith(start)])
        each.append(uar(ways[way], truth) - uar(chance.mean(0), truth))
        groups = [np.flatnonzero(truth == k) for k in np.unique(truth)]
        for draw in range(DRAWS):
            some = chance[picker.integers(0, len(chance), len(chance))].mean(0)
            points = ways[way] - some
            picks = [picker.choice(group, len(group)) for group in groups]
            one = 100 * np.mean([points[pick].mean() for pick in picks])
            draws[draw] += one / len(folds)
    return {
        "each_fold": np.round(each, 2).tolist(),
        "mean": round(float(np.mean(each)), 2),
        "95_percent_range": np.percentile(draws, [2.5, 97.5]).round(2).tolist(),
    }


def join(folder: Path) -> dict:
    """Return the comparison of D42."""
    folds = [read_fold(folder, fold) for fold in FOLDS]
    scores = [{n: uar(r, truth) for n, r in sets.items()} for truth, _, sets in folds]
    result: dict = {"plan": "D42", "draws": DRAWS, "seed": SEED, "simulated": True}
    result["random_sets"] = sum(map(len, scores))
    result["random_uar_mean"] = round(
        float(np.mean([list(s.values()) for s in scores])), 2
    )
    has_1 = {n: "_1_" in n for one in scores for n in one}
    for title, wanted in (("with_block_1", True), ("without_block_1", False)):
        some = [v for one in scores for n, v in one.items() if has_1[n] is wanted]
        mean = round(float(np.mean(some)), 2)
        result[title] = {"sets": len(some), "uar_mean": mean}
    for way in WAYS:
        limit = [uar(ways[way], truth) for truth, ways, _ in folds]
        reach = sum(
            v >= top
            for one, top in zip(scores, limit, strict=True)
            for v in one.values()
        )
        result[way] = {
            "minus_random": gap(folds, way),
            "random_sets_as_good_or_better": reach,
            "added_later_minus_random_with_block_1": gap(folds, way, "random_1_"),
        }
    result["uar_of_each_set"] = [
        {n.removeprefix("random_"): round(v, 2) for n, v in one.items()}
        for one in scores
    ]
    return result


if __name__ == "__main__":
    text = json.dumps(join(ROOT / "results"), indent=2)
    (ROOT / "results/step5_random.json").write_text(text + "\n")
    print(text)
