"""Step 6: draw the charts for the README. Every number is read from a result file.

Every chart has the same parts: the answer as title, one line that explains it, bars
with names and units, and at the bottom how to read it and where the data comes from.
"""

import json

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt

from step1_baseline import ROOT

BLUE, ORANGE, GREY = "#257de0", "#f47230", "#a3a3a3"
INK, SOFT = "#191919", "#5c5c5c"
COMPUTERS = {  # the ones where our model is faster come first
    "step6_cpu_openvino_github_linux_x64_4": "AMD EPYC 9V74\n(newer)",
    "step6_cpu_openvino_github_linux_x64_2": "AMD EPYC 9V45\n(newer)",
    "step6_cpu_openvino_github_linux_x64_1": "AMD EPYC 7763\n(older)",
    "step6_cpu_time_github_linux_arm": "ARM Neoverse V3",
    "step6_cpu_time_github_mac_m1": "Apple M1\n(shared computer)",
    "step6_cpu_time": "Apple M5\n(my Mac)",
}
MODELS = {
    "full": ("Full model", INK),
    "all_8_bit": ("All blocks 8 bit", GREY),
    "all_4_bit": ("All blocks 4 bit", GREY),
    "all_3_bit": ("All blocks 3 bit", GREY),
    "score_drop_way": (
        "4 blocks protected\nby score drop (usual)",
        ORANGE,
    ),
    "heatmap_way": ("4 blocks protected\nby heatmap (ours)", BLUE),
}


def read(name: str) -> dict:
    """Read one saved result file."""
    return json.loads((ROOT / f"results/{name}.json").read_text())


def page(answer: str, explain: str, how: str, data: str, height: float, columns=1):
    """Start a chart: the answer on top, how to read it and the data at the bottom."""
    figure, axes = plt.subplots(1, columns, figsize=(9, height), squeeze=False)
    figure.subplots_adjust(
        left=0.23, right=0.96, top=1 - 1.25 / height, bottom=1.0 / height, wspace=0.12
    )
    figure.text(0.03, 1 - 0.38 / height, answer, fontsize=15, weight="bold", color=INK)
    figure.text(0.03, 1 - 0.7 / height, explain, fontsize=11, color=INK)
    figure.text(0.03, 0.48 / height, "How to read:", weight="bold", color=INK)
    figure.text(0.165, 0.48 / height, how, color=INK)
    figure.text(0.03, 0.2 / height, data, fontsize=9, color=SOFT)
    for axis in axes[0]:
        axis.set_xticks([])
        axis.tick_params(length=0, labelcolor=INK)
        axis.spines[["top", "right", "bottom"]].set_visible(False)
        axis.spines["left"].set_color("#cccccc")
    return figure, axes[0]


def bars(axis, title: str, values: list, colours: list, words: list, top: float):
    """Draw lying bars from 0. Each bar has its number and unit written next to it."""
    rows = range(len(values))
    axis.barh(rows, [min(v, top) for v in values], color=colours, height=0.66)
    for row, value, word in zip(rows, values, words, strict=True):
        axis.text(min(value, top) + top * 0.02, row, word, va="center", color=INK)
    axis.set_title(title, loc="left", fontsize=11, weight="bold", color=INK, pad=6)
    axis.set(xlim=(0, top * 1.32), ylim=(len(values) - 0.4, -0.6))


def save(figure, name: str) -> None:
    """Save as svg, the same file for the same numbers."""
    path = ROOT / f"thesis/{name}.svg"
    figure.savefig(path, metadata={"Date": None}, facecolor="white")
    plt.close(figure)


def five_folds() -> None:
    """Chart 1: score and size of every model, mean of all five folds."""
    models = read("step5_all_folds")["models"]
    names, colours = zip(*MODELS.values(), strict=True)
    scores = [models[key]["UAR"]["mean"] for key in MODELS]
    full_size = read("step2_first_look")["32_bit"]["size_mb"]
    sizes = [models[key].get("size_mb", full_size) for key in MODELS]
    figure, (left, right) = page(
        "Both ways of choosing blocks end with the same score",
        f"The blue and orange models are {full_size / sizes[-1]:.0f} times smaller "
        f"than the full model and lose about {scores[0] - scores[-1]:.0f} points.",
        "a longer score bar is better, a shorter size bar is better.",
        "Mean of 5 folds, 11,697 test clips. Score = UAR, all emotions count the same. "
        "Simulated, sizes are calculated.",
        5.6,
        2,
    )
    words = [f"{score:.1f}" for score in scores]
    bars(left, "Score (out of 100)", scores, list(colours), words, max(scores))
    words = [f"{size:.0f} MB" for size in sizes]
    bars(right, "Size of the model", sizes, list(colours), words, full_size)
    left.set_yticks(range(len(names)), names)
    right.set_yticks([])
    save(figure, "graph_five_folds")


def cpu_time() -> None:
    """Chart 2: time for one video clip, full model and our model on six computers."""
    figure, (axis,) = page(
        "Our small model is faster on newer AMD computers, but not everywhere",
        "Time to check one video clip. Black: full model. Blue: our small model.",
        "a shorter bar is faster. Compare black with blue on the same computer.",
        "One thread, middle value of 12 runs. Tool: OpenVINO on AMD, torchao on the "
        "others. All but the M5 with random weights.",
        6.6,
    )
    longest = 0.0
    for row, file in enumerate(COMPUTERS):
        models = read(file)["models"]
        full, ours = (
            models[key]["ms_per_clip_median"] / 1000 for key in ("full", "heatmap_way")
        )
        longest = max(longest, full, ours)
        label = "  full model" if row == 0 else ""
        axis.barh([row - 0.19, row + 0.19], [full, ours], 0.34, color=[INK, BLUE])
        axis.text(
            full + 0.06, row - 0.19, f"{full:.2f} s" + label, va="center", color=INK
        )
        times = full / ours if ours < full else ours / full
        word = "faster" if ours < full else "slower"
        label = ("  our small model," if row == 0 else ",") + " "
        text = f"{ours:.2f} s{label}{times:.1f} times {word}"
        weight = "bold" if ours < full else "normal"
        axis.text(
            ours + 0.06, row + 0.19, text, va="center", color=INK, fontweight=weight
        )
    axis.set_yticks(range(len(COMPUTERS)), COMPUTERS.values())
    axis.set(xlim=(0, longest * 1.35), ylim=(len(COMPUTERS) - 0.5, -0.5))
    save(figure, "graph_cpu_time")


def two_tests() -> None:
    """Chart 3: what happens when one block is pressed to 2 bit, for all 16 blocks."""
    blocks = read("step3_one_block_2bit")["blocks"]
    orders = read("step4_healing")["orders"]
    figure, (left, right) = page(
        "Block 1 is by far the most important block in both tests",
        "We press one block to 2 bit and look what breaks. "
        "Coloured: the 4 blocks each test wants to protect.",
        "a longer bar means pressing this block hurts more.",
        "Fold 1, 350 validation clips, simulated. Heatmap: 0 = same, 1 = not alike. "
        "Blocks 11 and 12 tie, confidence decides.",
        7.0,
        2,
    )
    sides = [
        (left, "heatmap_change", "heatmap", "How much the heatmap changes", BLUE, 0.35),
        (right, "uar_drop", "score_drop", "How many score points are lost", ORANGE, 9),
    ]
    for axis, key, order, title, colour, top in sides:
        values = [block[key] for block in blocks]
        chosen = orders[order][:4]
        colours = [colour if b["block"] in chosen else GREY for b in blocks]
        digits = 2 if key == "heatmap_change" else 0
        words = [f"{value:.{digits}f}" for value in values]
        words[0] += "  (bar is cut)"
        bars(axis, title, values, colours, words, top)
        axis.text(top * 0.94, 0, "//", va="center", color="white", weight="bold")
        axis.set_xlim(0, top * 1.5)
    left.set_yticks(range(16), [f"Block {block['block']}" for block in blocks])
    right.set_yticks([])
    save(figure, "graph_two_tests")


def healing() -> None:
    """Chart 4: how much of the lost score comes back when blocks are protected."""
    data = read("step4_healing")
    heat, drop = data["uar"]["heatmap"], data["uar"]["score_drop"]
    rows = [
        ("No block protected", heat[0], GREY),
        ("Only block 1", heat[1], GREY),
        ("4 blocks, chosen\nby score drop", drop[4], ORANGE),
        ("4 blocks, chosen\nby heatmap", heat[4], BLUE),
        ("All 16 blocks", heat[16], GREY),
        ("Full model", data["full_model_uar"], INK),
    ]
    names, scores, colours = zip(*rows, strict=True)
    share = (heat[1] - heat[0]) / (scores[-1] - heat[0])
    figure, (axis,) = page(
        "Protecting only block 1 already brings back half of the lost score",
        "All blocks are pressed to 3 bit. A protected block gets 4 bit.",
        "a longer bar is better. The words show how much came back.",
        "Fold 1, 350 validation clips the model knows from training, so scores are "
        "higher than in the test. Simulated.",
        5.2,
    )
    if round(share, 1) != 0.5:
        raise ValueError("the title says half, the result file does not")
    words = [f"{score:.1f}   (+{score - heat[0]:.1f} points)" for score in scores]
    words[0] = f"{scores[0]:.1f}"
    bars(axis, "Score (out of 100)", list(scores), list(colours), words, max(scores))
    axis.set_yticks(range(len(names)), names)
    save(figure, "graph_healing")


def main() -> None:
    """Draw all charts."""
    plt.rcParams.update({"font.size": 10.5, "svg.hashsalt": "thesis"})
    five_folds()
    cpu_time()
    two_tests()
    healing()


if __name__ == "__main__":
    main()
