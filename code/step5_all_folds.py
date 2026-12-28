"""Step 5: join the test results of all five folds. The rules are in D38.

The main number is the mean over the folds of UAR heatmap way minus score drop way.
It also writes the table of all folds into the README, between two hidden marks.
"""

import csv
import json

import numpy as np

from step1_baseline import EMOTIONS, ROOT, SEED

DRAWS = 2000
FOLDS = range(1, 6)
AUTHORS = {  # their README, one number for each fold
    "WAR": [74.88, 72.49, 74.91, 74.05, 75.81],
    "UAR": [62.59, 61.96, 64.00, 63.07, 65.42],
}
NAMES = {
    "full": "Full model",
    "all_8_bit": "Uniform 8 bit",
    "all_4_bit": "Uniform 4 bit",
    "all_3_bit": "Uniform 3 bit",
    "heatmap_way": "Heatmap way",
    "score_drop_way": "Score drop way",
}
START, END = "<!-- five folds -->\n", "<!-- end of five folds -->\n"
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


def verdict(main_gap: dict) -> str:
    """Say who is better by the rule of D38, fixed before the tests."""
    low, high = main_gap["95_percent_range"]
    if low <= 0 <= high:
        return "The range contains 0, so there is no clear winner."
    better = "heatmap change" if low > 0 else "score drop"
    return f"The range does not contain 0, so the choice by {better} is better here."


def recall_table(models: dict) -> list[str]:
    """Write one row for each model with the recall of each emotion."""
    lines = [
        "| Model | " + " | ".join(name.capitalize() for name in EMOTIONS) + " |",
        "| --- |" + " --- |" * len(EMOTIONS),
    ]
    for key, model in models.items():
        cells = " | ".join(f"{model['recall'][name]:.2f}" for name in EMOTIONS)
        lines.append(f"| {NAMES[key]} | {cells} |")
    return lines


def readme_part(result: dict) -> str:
    """Write the README table from the joined result."""
    gap_now = result["uar_gaps"]["heatmap_way_minus_score_drop_way"]
    low, high = gap_now["95_percent_range"]
    lines = [
        f"Heatmap way minus score drop way: {gap_now['mean']:.2f} UAR points",
        f"(95 percent range {low:.2f} to {high:.2f}). {verdict(gap_now)}",
        "",
        "![Score and size of every model, five folds](thesis/graph_five_folds.svg)",
        "",
        "<details>",
        "<summary><b>All numbers: WAR, UAR and every fold</b></summary>",
        "",
        "Mean of all five folds, 11,697 test clips:",
        "",
        "| Model | Size | WAR | UAR | UAR in folds 1 to 5 |",
        "| --- | --- | --- | --- | --- |",
    ]
    rows = {"Full model, authors": AUTHORS}
    rows |= {
        NAMES[k]: {kind: m[kind]["folds"] for kind in ("WAR", "UAR")}
        for k, m in result["models"].items()
    }
    first_look = json.loads((ROOT / "results/step2_first_look.json").read_text())
    sizes = {"Full model": first_look["32_bit"]["size_mb"]}
    sizes |= {
        NAMES[k]: m["size_mb"] for k, m in result["models"].items() if k != "full"
    }
    for name, scores in rows.items():
        size = f"{sizes[name]:.1f} MB" if name in sizes else ""
        war, uar = (float(np.mean(scores[kind])) for kind in ("WAR", "UAR"))
        folds = ", ".join(f"{value:.2f}" for value in scores["UAR"])
        lines.append(f"| {name} | {size} | {war:.2f} | {uar:.2f} | {folds} |")
    lines += [
        "",
        "The first and last layer and the activations have 8 bit in every small model.",
        "The sizes are calculated. We fixed the rules before we tested folds 2 to 5.",
        "",
        "</details>",
        "",
        "<details>",
        "<summary><b>Recall for each emotion</b></summary>",
        "",
        "Correct clips of each emotion in percent, mean of the five folds.",
        "",
        *recall_table(result["models"]),
        "",
        "</details>",
        "",
    ]
    return START + "\n".join(lines) + END


def update_readme(part: str) -> None:
    """Replace the old table in the README, or add it before the CPU times."""
    file = ROOT / "README.md"
    text = file.read_text()
    if START in text:
        before, rest = text.split(START)
        text = before + part + rest.split(END)[1]
    else:
        place = "CPU time and size of really shrunk models"
        text = text.replace(place, part + "\n" + place, 1)
    file.write_text(text)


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
    update_readme(readme_part(result))
    print(text)


if __name__ == "__main__":
    main()
