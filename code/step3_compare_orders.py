"""Step 3: do heatmap change and score drop put the 16 blocks in the same order?

The clips are drawn again 2000 times to see how stable each answer is.
"""

import csv
import json

import numpy as np

from step1_baseline import EMOTIONS, ROOT, SEED, pick_clips
from step3_one_block import rank_match

TOP = 4  # blocks that would keep more bits, an example and not a decision
FILES = {4: "step3_one_block", 3: "step3_one_block_3bit", 2: "step3_one_block_2bit"}


def read(name: str) -> dict[str, np.ndarray]:
    """Return one table (16 blocks x clips) for each measure."""
    truth = {
        folder.name: EMOTIONS[label] for folder, label in pick_clips("validation", 0)
    }
    with (ROOT / f"results/{name}.csv").open() as file:
        rows = list(csv.DictReader(file))
    wrong = [row["predicted"] != truth[row["clip"]] for row in rows]
    return {
        "heatmap_change": np.array([float(r["heatmap_change"]) for r in rows]),
        "confidence_drop": np.array([float(r["confidence_drop"]) for r in rows]),
        "wrong_answers": np.array(wrong, dtype=float),
    }


def top(values: np.ndarray) -> list[int]:
    """Return the blocks with the largest values, largest first."""
    return [int(i) + 1 for i in np.argsort(-values, kind="stable")[:TOP]]


def main() -> None:
    """Compare the orders for every number of bits."""
    result: dict = {"top": TOP, "draws": 2000, "seed": SEED}
    for bits, name in FILES.items():
        tables = {k: v.reshape(16, -1) for k, v in read(name).items()}
        count = tables["heatmap_change"].shape[1]
        draws = np.random.default_rng(SEED).integers(0, count, (2000, count))
        means = {k: v.mean(1) for k, v in tables.items()}
        entry: dict = {f"top_by_{k}": top(v) for k, v in means.items()}
        heat = tables["heatmap_change"]
        for other in ("confidence_drop", "wrong_answers"):
            match = [
                rank_match(list(heat[:, d].mean(1)), list(tables[other][:, d].mean(1)))
                for d in draws
            ]
            entry[f"order_match_heatmap_and_{other}"] = {
                "value": rank_match(list(means["heatmap_change"]), list(means[other])),
                "95_percent_range": np.percentile(match, [2.5, 97.5]).round(3).tolist(),
            }
        result[f"{bits}_bit"] = entry
    text = json.dumps(result, indent=2)
    (ROOT / "results/step3_compare_orders.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
