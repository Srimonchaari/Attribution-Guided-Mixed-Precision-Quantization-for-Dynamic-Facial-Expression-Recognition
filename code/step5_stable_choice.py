"""Step 5: do the two ways choose the same 4 blocks again with other clips?

Added after the review of 30 December 2026 (D51), so after we knew the results.
The 350 validation clips are drawn again 2000 times from the saved answers.
No model runs and no test clip is used.
"""

import csv
import json
from collections import Counter

import numpy as np

from step1_baseline import EMOTIONS, ROOT, SEED
from step5_all_folds import DRAWS, FOLDS, ending

TOP = 4


def read_fold(fold: int) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """Return the true emotions and one table (16 blocks x clips) per measure."""
    lines = (ROOT / f"data/processed/dfew_fold{fold}_validation.csv").read_text()
    truth = dict(line.split() for line in lines.splitlines())
    with (ROOT / f"results/step3_one_block_2bit{ending(fold)}.csv").open() as file:
        rows = list(csv.DictReader(file))
    labels = np.array([int(truth[row["clip"]]) for row in rows]).reshape(16, -1)
    guesses = np.array([EMOTIONS.index(row["predicted"]) for row in rows])
    tables = {
        name: np.array([float(row[name]) for row in rows]).reshape(16, -1)
        for name in ("heatmap_change", "confidence_drop")
    }
    return labels[0], tables | {"wrong": guesses.reshape(16, -1) != labels}


def choose(tables: dict[str, np.ndarray], clips: np.ndarray) -> dict[str, tuple]:
    """Return the 4 blocks each way chooses with these clips.

    Every emotion has 50 clips, so more wrong answers mean a larger UAR drop.
    """
    heat = np.nanmean(tables["heatmap_change"][:, clips], axis=1)
    confidence = tables["confidence_drop"][:, clips].mean(1)
    wrong = tables["wrong"][:, clips].sum(1)
    orders = {
        "heatmap_way": np.argsort(-heat),
        "score_drop_way": np.lexsort((-confidence, -wrong)),
        "confidence_drop_only": np.argsort(-confidence),
    }
    return {way: tuple(sorted((o[:TOP] + 1).tolist())) for way, o in orders.items()}


def main() -> None:
    """Draw the clips again and count how often the choice stays the same."""
    picker = np.random.default_rng(SEED)
    result: dict = {"plan": "D51", "draws": DRAWS, "seed": SEED, "ways": {}}
    for fold in FOLDS:
        labels, tables = read_fold(fold)
        first = choose(tables, np.arange(len(labels)))
        groups = [np.flatnonzero(labels == k) for k in np.unique(labels)]
        seen = {way: Counter() for way in first}
        for _ in range(DRAWS):
            clips = np.concatenate([picker.choice(g, len(g)) for g in groups])
            for way, blocks in choose(tables, clips).items():
                seen[way][blocks] += 1
        for way, count in seen.items():
            kept = {
                "blocks": first[way],
                "same_blocks_again": count[first[way]],
                "same_as_heatmap_way": count[first["heatmap_way"]],
                "with_block_1": sum(n for b, n in count.items() if 1 in b),
            }
            result["ways"].setdefault(way, []).append(kept)
    for way, folds in result["ways"].items():
        numbers = [name for name in folds[0] if name != "blocks"]
        share = {
            f"{name}_percent": round(
                100 * sum(fold[name] for fold in folds) / (DRAWS * len(folds)), 1
            )
            for name in numbers
        }
        result["ways"][way] = share | {"folds": folds}
    text = json.dumps(result, indent=2)
    (ROOT / "results/step5_stable_choice.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
