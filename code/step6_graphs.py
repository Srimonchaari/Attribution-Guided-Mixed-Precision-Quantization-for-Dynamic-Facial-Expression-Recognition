"""Step 6: draw the graphs for the README. Every point is read from a result file."""

import json

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt

from step1_baseline import ROOT

BLUE, ORANGE, GREY = "#257de0", "#f47230", "#8a8a8a"
INK, SOFT = "#191919", "#666666"
COMPUTERS = {
    "step6_cpu_time": "Apple M5 (my Mac)",
    "step6_cpu_time_github_mac_m1": "Apple M1 (shared, times vary)",
    "step6_cpu_time_github_linux_arm": "ARM Neoverse V3",
    "step6_cpu_openvino_github_linux_x64_1": "AMD EPYC 7763",
    "step6_cpu_openvino_github_linux_x64_4": "AMD EPYC 9V74",
    "step6_cpu_openvino_github_linux_x64_2": "AMD EPYC 9V45",
}
DOT = {"s": 90, "edgecolors": "white", "linewidths": 1.5, "zorder": 3}


def read(name: str) -> dict:
    """Read one saved result file."""
    return json.loads((ROOT / f"results/{name}.json").read_text())


def canvas(title: str, note: str, across: str, up: str) -> tuple:
    """Start one graph with a title, a note about the data and two axis names."""
    figure, axis = plt.subplots(figsize=(8, 4.8))
    figure.subplots_adjust(left=0.09, right=0.97, top=0.82, bottom=0.13)
    figure.text(0.09, 0.93, title, fontsize=13, weight="bold", color=INK)
    figure.text(0.09, 0.875, note, fontsize=9, color=SOFT)
    axis.set_xlabel(across, color=SOFT)
    axis.set_ylabel(up, color=SOFT)
    axis.grid(color="#ececec", linewidth=0.8)
    axis.tick_params(colors=SOFT, length=0)
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["left", "bottom"]].set_color("#cccccc")
    return figure, axis


def full_line(axis, value: float, place: float) -> None:
    """Mark the score of the full model."""
    axis.axhline(value, color=INK, linewidth=1, linestyle=(0, (4, 3)), zorder=1)
    text = f"Full model, 339.5 MB: {value:.2f}"
    axis.annotate(text, (place, value), (0, 5), textcoords="offset points", color=INK)


def save(figure, name: str) -> None:
    """Save as svg, the same file for the same numbers."""
    path = ROOT / f"thesis/{name}.svg"
    figure.savefig(path, metadata={"Date": None}, facecolor="white")
    plt.close(figure)


def size_and_score() -> None:
    """Graph 1: size against UAR on the test clips."""
    data = read("step5_test")
    figure, axis = canvas(
        "Small models: size and score",
        "DFEW fold 1, 2,341 test clips. Shrinking is simulated, sizes are calculated.",
        "Size in MB",
        "UAR in percent (axis does not start at 0)",
    )
    names = {
        "all_3_bit": ("All blocks 3 bit", GREY, (9, -4)),
        "all_4_bit": ("All blocks 4 bit", GREY, (9, -13)),
        "all_8_bit": ("All blocks 8 bit", GREY, (-40, -18)),
        "heatmap_way": ("4 blocks chosen by heatmap change", BLUE, (9, -4)),
        "score_drop_way": ("4 blocks chosen by score drop", ORANGE, (9, -4)),
    }
    for key, (label, colour, shift) in names.items():
        size, value = data[key]["size_mb"], data[key]["UAR"]
        axis.scatter(size, value, color=colour, **DOT)
        text = f"{label}: {value:.2f}"
        axis.annotate(text, (size, value), shift, textcoords="offset points", color=INK)
    full_line(axis, read("step1_test_2341_clips_mps")["UAR"], 58)
    axis.set(xlim=(30, 95), ylim=(57, 63))
    save(figure, "graph_size_and_score")


def heatmap_and_score() -> None:
    """Graph 2: heatmap change against score drop, one point for each block."""
    data = read("step3_one_block_2bit")
    first, *others = data["blocks"]
    match = read("step3_compare_orders")["2_bit"][
        "order_match_heatmap_and_wrong_answers"
    ]
    low, high = match["95_percent_range"]
    figure, axis = canvas(
        "When the heatmap changes more, the score often drops more",
        "One block at a time at 2 bit, 350 validation clips, simulated. "
        f"Rank correlation, all blocks: {match['value']} ({low} to {high}).",
        "Heatmap change (0 = same heatmap)",
        "UAR drop in points",
    )
    across = [b["heatmap_change"] for b in others]
    axis.scatter(across, [b["uar_drop"] for b in others], color=BLUE, **DOT)
    for block in others:
        if block["block"] in (3, 7, 11, 12, 14, 15, 16):
            place = (block["heatmap_change"], block["uar_drop"])
            text = f"Block {block['block']}"
            axis.annotate(text, place, (8, -3), textcoords="offset points", color=INK)
    text = (
        f"Block 1 is far outside this graph:\nheatmap change "
        f"{first['heatmap_change']:.2f}, UAR drop {first['uar_drop']:.0f} points"
    )
    axis.text(
        0.98, 0.95, text, transform=axis.transAxes, ha="right", va="top", color=INK
    )
    axis.set(xlim=(0.08, 0.32), ylim=(0, 8))
    save(figure, "graph_heatmap_and_score")


def healing() -> None:
    """Graph 3: score after each upgraded block, for both ways of choosing."""
    data = read("step4_healing")
    figure, axis = canvas(
        "Upgrading blocks from 3 to 4 bit repairs the model",
        "350 validation clips, seen by the model in training. Weights only, simulated.",
        "Number of blocks upgraded to 4 bit",
        "UAR in percent (axis does not start at 0)",
    )
    names = {
        "heatmap": ("Chosen by heatmap change", BLUE, "o"),
        "score_drop": ("Chosen by score drop", ORANGE, "s"),
    }
    for key, (label, colour, mark) in names.items():
        axis.plot(data["uar"][key], color=colour, marker=mark, linewidth=2, label=label)
    start, one = data["uar"]["heatmap"][:2]
    shift = {"textcoords": "offset points", "color": INK}
    axis.annotate(f"All blocks 3 bit: {start:.2f}", (0, start), (10, -4), **shift)
    axis.annotate(f"Only block 1 upgraded: {one:.2f}", (1, one), (10, -12), **shift)
    full_line(axis, data["full_model_uar"], 0)
    axis.legend(frameon=False, loc="lower right", labelcolor=INK)
    axis.set(xlim=(-0.4, 16.4), ylim=(70, 88), xticks=range(0, 17, 2))
    save(figure, "graph_healing")


def five_folds() -> None:
    """Graph 5: every fold as a small dot, the mean as a large one."""
    data = read("step5_all_folds")
    names = {
        "full": ("Full model", INK),
        "all_8_bit": ("All blocks 8 bit", GREY),
        "all_4_bit": ("All blocks 4 bit", GREY),
        "all_3_bit": ("All blocks 3 bit", GREY),
        "heatmap_way": ("4 blocks by heatmap change", BLUE),
        "score_drop_way": ("4 blocks by score drop", ORANGE),
    }
    figure, axis = canvas(
        "All five folds: score of every model",
        "DFEW, 11,697 test clips. Large dot: mean. Small dots: the folds. Simulated.",
        "UAR in percent (axis does not start at 0)",
        "",
    )
    figure.subplots_adjust(left=0.27)
    for row, (key, (_, colour)) in enumerate(names.items()):
        score = data["models"][key]["UAR"]
        axis.scatter(score["folds"], [row] * 5, s=28, color=colour, alpha=0.45)
        axis.scatter(score["mean"], row, color=colour, **DOT)
        axis.annotate(
            f"{score['mean']:.2f}",
            (score["mean"], row),
            (0, 9),
            textcoords="offset points",
            ha="center",
            color=INK,
        )
    axis.set_yticks(range(len(names)), [label for label, _ in names.values()])
    axis.tick_params(axis="y", colors=INK)
    axis.set_ylim(5.5, -0.7)
    save(figure, "graph_five_folds")


def cpu_time() -> None:
    """Graph 4: CPU time of every model, one small graph for each computer."""
    bars = {
        "full": ("Full model", INK),
        "all_8_bit": ("All blocks 8 bit", GREY),
        "all_4_bit": ("All blocks 4 bit", GREY),
        "all_3_bit": ("All blocks 3 bit", GREY),
        "heatmap_way": ("4 blocks by heatmap change", BLUE),
        "score_drop_way": ("4 blocks by score drop", ORANGE),
    }
    names, colours = zip(*bars.values(), strict=True)
    figure, axes = plt.subplots(2, 3, figsize=(10, 5.6), sharey=True)
    figure.subplots_adjust(0.225, 0.05, 0.97, 0.8, wspace=0.12, hspace=0.35)
    title = "Small models are faster on some processors and slower on others"
    note = (
        "Milliseconds for one clip, one thread, median of 12 rounds. Shorter is "
        "faster. Dashed line: full model.\nEach computer has its own scale. "
        "Top row: torchao. Bottom row: OpenVINO. GitHub computers use random weights."
    )
    figure.text(0.02, 0.945, title, fontsize=13, weight="bold", color=INK)
    figure.text(0.02, 0.87, note, fontsize=9, color=SOFT)
    for axis, (file, computer) in zip(axes.flat, COMPUTERS.items(), strict=True):
        models = read(file)["models"]
        times = [models[key]["ms_per_clip_median"] for key in bars]
        drawn = axis.barh(names, times, color=colours, height=0.62)
        axis.bar_label(drawn, fmt="%.0f", padding=4, color=INK, fontsize=9)
        axis.axvline(times[0], color=INK, linewidth=1, linestyle=(0, (4, 3)))
        axis.set_title(computer, fontsize=10, loc="left", color=INK)
        axis.set(xlim=(0, 1.22 * max(times)), xticks=[])
        axis.tick_params(colors=INK, length=0)
        axis.spines[["top", "right", "bottom"]].set_visible(False)
        axis.spines["left"].set_color("#cccccc")
    axes[0, 0].invert_yaxis()
    save(figure, "graph_cpu_time")


def main() -> None:
    """Draw all graphs."""
    plt.rcParams.update({"font.size": 10, "svg.hashsalt": "thesis"})
    size_and_score()
    heatmap_and_score()
    healing()
    cpu_time()
    if (ROOT / "results/step5_all_folds.json").exists():
        five_folds()


if __name__ == "__main__":
    main()
