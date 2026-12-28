"""Step 6: draw the charts for the README. Every number is read from a result file.

Every chart explains itself: the answer as title, the question, what we did, what the
colours mean, a name on every bar, and at the bottom which videos were used.
"""

import json

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from step1_baseline import ROOT

BLUE, ORANGE, GREY = "#257de0", "#f47230", "#a3a3a3"
INK, SOFT = "#191919", "#5c5c5c"
WIDTH, LINE = 9.6, 0.27  # inches
COMPUTERS = {  # the ones where our model is faster come first
    "step6_cpu_openvino_github_linux_x64_4": "AMD EPYC 9V74\n(newer server)",
    "step6_cpu_openvino_github_linux_x64_2": "AMD EPYC 9V45\n(newer server)",
    "step6_cpu_openvino_github_linux_x64_1": "AMD EPYC 7763\n(older server)",
    "step6_cpu_time_github_linux_arm": "ARM Neoverse V3\n(server)",
    "step6_cpu_time_github_mac_m1": "Apple M1\n(GitHub Mac)",
    "step6_cpu_time": "Apple M5\n(my Mac)",
}


def read(name: str) -> dict:
    """Read one saved result file."""
    return json.loads((ROOT / f"results/{name}.json").read_text())


def block_names(numbers: list[int]) -> str:
    """Write block numbers in order, for example 1, 3, 14, 15."""
    return ", ".join(str(number) for number in sorted(numbers))


def page(
    title: str, top: list, key: list, bottom: list, tall: float, columns=1, under=0.0
):
    """Start a chart. top and bottom hold (word, text), key holds (colour, text).

    under is free space below the axis, for rows of numbers.
    """
    head = 0.75 + LINE * (len(top) + len(key)) + 0.5
    foot = 0.3 + LINE * len(bottom)
    height = head + tall + under + foot
    figure, axes = plt.subplots(1, columns, figsize=(WIDTH, height), squeeze=False)
    figure.subplots_adjust(
        left=0.25,
        right=0.97,
        top=1 - head / height,
        bottom=(foot + under) / height,
        wspace=0.1,
    )

    def write(x: float, y: float, text: str, size: float = 10.5, weight="normal"):
        place = y / height
        figure.text(x, place, text, size=size, weight=weight, color=INK, va="center")

    write(0.03, height - 0.35, title, size=15, weight="bold")
    y = height - 0.75
    for word, text in top:
        write(0.03, y, word, weight="bold")
        write(0.17, y, text)
        y -= LINE
    write(0.03, y, "Colours", weight="bold")
    for colour, text in key:
        box = Rectangle((0.145, (y - 0.08) / height), 0.016, 0.16 / height)
        box.set(color=colour, transform=figure.transFigure)
        figure.add_artist(box)
        write(0.17, y, text)
        y -= LINE
    y = foot - 0.3
    for word, text in bottom:
        write(0.03, y, word, weight="bold")
        write(0.17, y, text)
        y -= LINE
    for axis in axes[0]:
        axis.set_xticks([])
        axis.tick_params(length=0, labelcolor=INK)
        axis.spines[["top", "right", "bottom"]].set_visible(False)
        axis.spines["left"].set_color("#cccccc")
    return figure, axes[0]


def bars(axis, title: str, values: list, colours: list, words: list, room=1.35) -> None:
    """Draw lying bars from 0 in their real length, with the words next to them."""
    top = max(values)
    axis.barh(range(len(values)), values, color=colours, height=0.68)
    for row, (value, word) in enumerate(zip(values, words, strict=True)):
        axis.text(value + top * 0.02, row, word, va="center", color=INK)
    axis.set_title(title, loc="left", fontsize=11, weight="bold", color=INK, pad=6)
    axis.set(xlim=(0, top * room), ylim=(len(values) - 0.4, -0.6), yticks=[])


def save(figure, name: str) -> None:
    """Save as svg, the same file for the same numbers. Stop if a text is cut off."""
    figure.canvas.draw()
    texts = figure.texts + [text for axis in figure.axes for text in axis.texts]
    for text in texts:
        if text.get_window_extent().x1 > figure.bbox.x1 - 5:
            raise ValueError(f"{name}: this text is cut off: {text.get_text()}")
    path = ROOT / f"thesis/{name}.svg"
    figure.savefig(path, metadata={"Date": None}, facecolor="white")
    plt.close(figure)


def five_folds() -> None:
    """Chart 1: score and size of every model, mean of all five folds."""
    models = read("step5_all_folds")["models"]
    rows = {
        "full": ("Full model\n(original, 32 bit)", INK),
        "all_8_bit": ("All 16 blocks\nat 8 bit", GREY),
        "all_4_bit": ("All 16 blocks\nat 4 bit", GREY),
        "all_3_bit": ("All 16 blocks\nat 3 bit", GREY),
        "score_drop_way": ("Mixed, usual way\n(by score drop)", ORANGE),
        "heatmap_way": ("Mixed, our way\n(by heatmap)", BLUE),
    }
    names, colours = zip(*rows.values(), strict=True)
    scores = [models[key]["UAR"]["mean"] for key in rows]
    full_size = read("step2_first_look")["32_bit"]["size_mb"]
    sizes = [models[key].get("size_mb", full_size) for key in rows]
    smaller, lost = full_size / sizes[-1], scores[0] - scores[-1]
    figure, (left, right) = page(
        "Our way and the usual way get the same score",
        [
            (
                "Question",
                "Can heatmaps choose the important blocks as well as the usual way?",
            ),
            (
                "Answer",
                f"Yes. Both mixed models are {smaller:.0f} times smaller than the",
            ),
            (
                "",
                f"original and lose {lost:.0f} points.",
            ),
        ],
        [
            (INK, "The original model. Nothing is shrunk."),
            (GREY, "Every block is shrunk the same way. Fewer bits = smaller."),
            (ORANGE, "Usual way: 4 blocks stay at 4 bit, the other 12 get 3 bit."),
            (BLUE, "Our way: the same, but the heatmap chooses the 4 blocks."),
        ],
        [
            ("Tested on", "All 5 folds (test rounds) together: 11,697 test videos."),
            ("", "Each video was tested once."),
            ("Score", "Right answers in percent, mean of the 7 emotions (UAR)."),
            ("Note", "The shrinking is simulated and the sizes are calculated."),
        ],
        3.7,
        2,
    )
    words = [f"{score:.1f}" for score in scores]
    bars(left, "Score (longer is better)", scores, list(colours), words)
    words = [f"{size:.0f} MB" for size in sizes]
    bars(right, "Size (shorter is better)", sizes, list(colours), words)
    left.set_yticks(range(len(names)), names)
    save(figure, "graph_five_folds")


def cpu_time() -> None:
    """Chart 2: time for one video, full model and our model on six computers."""
    figure, (axis,) = page(
        "Our small model is faster on 2 of 6 computers",
        [
            ("Question", "Is our small model also faster than the original model?"),
            (
                "Answer",
                "Only on the two newer AMD servers. On the others it is slower.",
            ),
            ("What we did", "Both models check one video on the same computer."),
        ],
        [
            (INK, "Full model: the original, 32 bit"),
            (BLUE, "Our model: 4 blocks at 4 bit, 12 blocks at 3 bit"),
        ],
        [
            ("How to read", "The number is the time in seconds. Shorter is faster."),
            (
                "Tested on",
                "1 video, 12 times on each computer. The middle time is shown.",
            ),
            (
                "Note",
                "One processor thread. Speed only, no scores. All computers except",
            ),
            ("", "the M5 use random weights. AMD: OpenVINO, others: torchao."),
        ],
        5.0,
    )
    longest = 0.0
    for row, file in enumerate(COMPUTERS):
        models = read(file)["models"]
        full, ours = (
            models[key]["ms_per_clip_median"] / 1000 for key in ("full", "heatmap_way")
        )
        longest = max(longest, full, ours)
        faster = ours < full
        times = full / ours if faster else ours / full
        axis.barh([row - 0.19, row + 0.19], [full, ours], 0.35, color=[INK, BLUE])
        word = "faster" if faster else "slower"
        texts = [f"Full model: {full:.2f} s", f"Our model: {ours:.2f} s"]
        texts[1] += f", {times:.1f} times {word}"
        for value, text, place in zip([full, ours], texts, (-0.19, 0.19), strict=True):
            bold = "bold" if faster and place > 0 else "normal"
            axis.text(value + 0.06, row + place, text, va="center", weight=bold)
    if sum(1 for text in axis.texts if "faster" in text.get_text()) != 2:
        raise ValueError("the title says 2 computers, the result files do not")
    axis.set_yticks(range(len(COMPUTERS)), COMPUTERS.values())
    axis.set(xlim=(0, longest * 1.62), ylim=(len(COMPUTERS) - 0.5, -0.5))
    save(figure, "graph_cpu_time")


def two_tests() -> None:
    """Chart 3: what happens when one block is shrunk to 2 bit, for all 16 blocks."""
    data = read("step3_one_block_2bit")
    orders = read("step4_healing")["orders"]
    lost = data["blocks"][0]["uar_drop"]
    heat, drop = orders["heatmap"][:4], orders["score_drop"][:4]
    figure, (left, right) = page(
        "Block 1 is the most important block",
        [
            ("Question", "The model has 16 blocks. Which ones must we protect?"),
            (
                "What we did",
                "We shrink ONE block to 2 bit and keep the other 15 normal.",
            ),
            ("", "Then we measure the damage. We repeat this for each block."),
            (
                "Answer",
                f"Shrinking block 1 costs {lost:.0f} points. Both ways protect it.",
            ),
        ],
        [
            (BLUE, f"The 4 blocks our way protects: {block_names(heat)}"),
            (ORANGE, f"The 4 blocks the usual way protects: {block_names(drop)}"),
            (GREY, "Not chosen, because the damage is smaller"),
        ],
        [
            ("How to read", "A long bar = big damage = this block is important."),
            (
                "Tested on",
                f"Fold 1 (one of 5 test rounds), {data['clips']} validation videos.",
            ),
            ("Heatmap", "It shows where the model looks. 0 = same place as before,"),
            ("", "1 = a completely different picture."),
            ("Note", "Simulated. Blocks 11 and 12 lose the same, so the drop in the"),
            ("", "model's confidence decides between them."),
        ],
        5.4,
        2,
    )
    blocks = data["blocks"]
    colours = [BLUE if block["block"] in heat else GREY for block in blocks]
    values = [block["heatmap_change"] for block in blocks]
    words = [f"{value:.2f}" for value in values]
    bars(left, "Our way: heatmap change", values, colours, words)
    colours = [ORANGE if block["block"] in drop else GREY for block in blocks]
    values = [block["uar_drop"] for block in blocks]
    words = [f"{value:.0f} points" for value in values]
    words = ["1 point" if word == "1 points" else word for word in words]
    bars(right, "Usual way: score points lost", values, colours, words, 1.45)
    left.set_yticks(range(16), [f"Block {block['block']}" for block in blocks])
    save(figure, "graph_two_tests")


def healing() -> None:
    """Chart 4: score and size when 0 to 16 blocks are protected, best blocks first."""
    data = read("step4_healing")
    scores, sizes = data["uar"]["heatmap"], data["size_mb"]
    full, low = data["full_model_uar"], scores[0]
    lost, back = full - low, scores[1] - low
    if round(back / lost, 1) != 0.5:
        raise ValueError("the title says half, the result file does not")
    figure, (axis,) = page(
        "Protecting block 1 brings back half of the lost score",
        [
            ("Question", "How many of the 16 blocks should we protect?"),
            (
                "What we did",
                "We shrink all 16 blocks to 3 bit. Then we protect them one",
            ),
            ("", "by one with 4 bit. The block with the largest heatmap change"),
            ("", "comes first."),
            (
                "Answer",
                f"The first block helps most: +{back:.1f} points. More blocks give",
            ),
            ("", "a better score, but a larger model. We chose 4."),
        ],
        [
            (BLUE, "Our way: the heatmap chooses which block comes next"),
            (INK, "Full model: the original, nothing is shrunk"),
        ],
        [
            ("How to read", "Higher is better. Further right is a larger model."),
            ("Score", "Right answers in percent, mean of the 7 emotions (UAR)."),
            ("", "The score axis starts at 68, so small steps look large."),
            (
                "Tested on",
                f"Fold 1 (one of 5 test rounds), {data['clips']} validation videos.",
            ),
            ("Note", "The model saw these videos in training, so all scores here are"),
            ("", "higher than in the real test. Simulated, sizes are calculated."),
        ],
        5.0,
        under=0.85,
    )
    numbers = range(len(scores))
    axis.axhline(full, color=INK, linewidth=1.5, linestyle=(0, (5, 4)))
    axis.plot(numbers, scores, color=BLUE, linewidth=2, marker="o", markersize=6)
    axis.plot(4, scores[4], "o", color=BLUE, markersize=14)
    axis.text(0, full + 0.35, f"Full model: {full:.1f}", va="bottom", color=INK)
    for number, words, right, up in (
        (0, f"No block protected: {low:.1f}", 0.35, -0.3),
        (1, f"Block 1 protected: {scores[1]:.1f}", 0.35, -1.6),
        (4, f"Our choice, 4 blocks: {scores[4]:.1f}", -2.4, 1.6),
        (16, f"All 16: {scores[16]:.1f}", -2.0, -1.9),
    ):
        place = (number + right, scores[number] + up)
        axis.text(*place, words, weight="bold", color=INK, va="center")
    axis.set_title("Score (UAR)", loc="left", fontsize=11, weight="bold", pad=6)
    axis.set(xlim=(-0.5, 16.6), ylim=(68, 88), yticks=range(70, 90, 5))
    axis.grid(axis="y", color="#e6e6e6")
    axis.set_axisbelow(True)
    axis.spines["bottom"].set(visible=True, color="#cccccc")
    rows = [
        ("Blocks at 4 bit", [str(number) for number in numbers], "bold"),
        ("Size in MB", [f"{size:.1f}" for size in sizes], "normal"),
        ("Score (UAR)", [f"{score:.1f}" for score in scores], "normal"),
    ]
    height = figure.get_figheight()
    for line, (name, words, weight) in enumerate(rows):
        y = axis.get_position().y0 - (0.2 + 0.25 * line) / height
        figure.text(0.03, y, name, weight="bold", color=INK, va="center")
        for number, word in zip(numbers, words, strict=True):
            box = axis.get_position()
            x = box.x0 + box.width * (number + 0.5) / 17.1
            style = "bold" if number == 4 else weight
            figure.text(x, y, word, size=9, weight=style, ha="center", va="center")
    save(figure, "graph_healing")


def random_blocks() -> None:
    """Chart 5: points won by our choice and by random blocks, mean of five folds."""
    data, models = read("step5_random"), read("step5_all_folds")["models"]
    base = models["all_3_bit"]["UAR"]["mean"]
    size = models["heatmap_way"]["size_mb"]

    def mean(with_1: tuple) -> float:
        """Mean of the random sets inside each fold, then over the folds."""
        folds = [
            [v for name, v in sets.items() if name.startswith("1_") in with_1]
            for sets in data["uar_of_each_set"]
        ]
        return sum(sum(fold) / len(fold) for fold in folds) / len(folds)

    count, with_1 = data["random_sets"], data["with_block_1"]["sets"]
    rows = [
        ("Our way\n(by heatmap)", models["heatmap_way"]["UAR"]["mean"], BLUE),
        ("Usual way\n(by score drop)", models["score_drop_way"]["UAR"]["mean"], ORANGE),
        (f"Random, all\n{count} sets", mean((True, False)), GREY),
        (f"Random, {with_1} sets\nwith block 1", mean((True,)), GREY),
        (f"Random, {count - with_1} sets\nwithout block 1", mean((False,)), GREY),
    ]
    names, scores, colours = zip(*rows, strict=True)
    won = [score - base for score in scores]
    figure, (axis,) = page(
        "Better than chance, because of block 1",
        [
            ("Question", "Is our choice of 4 blocks better than 4 random blocks?"),
            ("What we did", "We protect 4 blocks (4 bit). The other 12 get 3 bit."),
            ("", "We choose the 4 blocks in our way, the usual way or by chance."),
            (
                "Answer",
                f"Yes, by {won[0] - won[2]:.2f} points. But random sets with block 1",
            ),
            ("", "do about as well. So finding block 1 is what helps."),
        ],
        [
            (BLUE, "Our way: the heatmap chooses the 4 blocks"),
            (ORANGE, "Usual way: the score drop chooses the 4 blocks"),
            (GREY, "Random: chance chooses the 4 blocks"),
        ],
        [
            ("How to read", "Points won compared with protecting no block"),
            ("", f"(all 16 blocks at 3 bit, score {base:.1f}). Longer is better."),
            ("Tested on", "All 5 folds (test rounds) together: 11,697 test videos,"),
            ("", f"10 random sets in each fold. All these models have {size} MB."),
            ("Score", "Right answers in percent, mean of the 7 emotions (UAR)."),
            ("Note", "Simulated. Scores are averaged inside each fold first. We added"),
            ("", "this for the sets with and without block 1 after the result."),
        ],
        3.4,
    )
    words = [
        f"+{gain:.1f} points  (score {score:.1f})"
        for gain, score in zip(won, scores, strict=True)
    ]
    bars(axis, "Points won", won, list(colours), words, 1.5)
    axis.set_yticks(range(len(names)), names)
    save(figure, "graph_random_blocks")


def main() -> None:
    """Draw all charts."""
    plt.rcParams.update({"font.size": 10.5, "svg.hashsalt": "thesis"})
    five_folds()
    cpu_time()
    two_tests()
    healing()
    random_blocks()


if __name__ == "__main__":
    main()
