"""Step 6: draw the two method figures: how we choose the bits, and the model.

Rules from Marshall et al. 2025 (PLOS ONE, doi 10.1371/journal.pone.0318800): one
kind of arrow, input and output shown, one example all through, colour only with a
meaning. The faces and heatmaps are drawn, because DFEW faces may not be published.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle

from step1_baseline import ROOT
from step6_graphs import BLUE, INK, ORANGE, SOFT, read, save

PANEL, PALE, MID, LINE = "#f5f6f8", "#e4e7eb", "#c3c8cf", "#8b929b"
WIDTH = 90  # 10 units are one inch
EMOTIONS = ["happy", "sad", "neutral", "angry", "surprise", "disgust", "fear"]


def canvas(height: float):
    """Start an empty figure where 10 units are one inch."""
    figure = plt.figure(figsize=(WIDTH / 10, height / 10))
    axis = figure.add_axes((0, 0, 1, 1))
    axis.set(xlim=(0, WIDTH), ylim=(0, height))
    axis.axis("off")
    return figure, axis


def words(axis, x, y, text, size=9.5, colour=INK, weight="normal", ha="center"):
    """Write text around a point."""
    axis.text(
        x, y, text, size=size, color=colour, weight=weight, ha=ha, va="center",
        linespacing=1.3,
    )  # fmt: skip


def box(axis, x, y, wide, tall, text="", face="white", edge=INK, weight="normal"):
    """Draw a box with its lower left corner at x, y and text in the middle."""
    axis.add_patch(Rectangle((x, y), wide, tall, fc=face, ec=edge, lw=1.1))
    words(axis, x + wide / 2, y + tall / 2, text, weight=weight)


def panel(axis, y, tall, letter, title, note):
    """Draw a pale stage with its letter, title and a note at the right."""
    shape = FancyBboxPatch(
        (2, y), WIDTH - 4, tall, boxstyle="round,pad=0,rounding_size=1"
    )
    shape.set(fc=PANEL, ec=MID, lw=0.8, zorder=0.5)
    axis.add_patch(shape)
    words(axis, 4, y + tall - 2.6, f"({letter})  {title}", 11, weight="bold", ha="left")
    words(axis, WIDTH - 4, y + tall - 2.6, note, 9, SOFT, ha="right")


def arrow(axis, *points):
    """Draw the only kind of arrow: data moves this way. Corners are allowed."""
    *before, start, end = points
    if before:
        axis.plot(*zip(*before, start, strict=True), color=INK, lw=1.2)
    style = {"arrowstyle": "-|>", "color": INK, "lw": 1.2, "shrinkA": 0, "shrinkB": 0}
    axis.annotate("", end, start, arrowprops=style)


def face(axis, x, y, size, smile, heat=None, layer=2):
    """Draw one video frame with a simple face, and a heatmap if heat is given."""
    middle, s = x + size / 2, size / 10
    look = {"ec": INK, "lw": 0.9, "zorder": layer}
    axis.add_patch(Rectangle((x, y), size, size, fc="white", **look))
    head = Ellipse((middle, y + 5 * s), 6.2 * s, 8 * s, fc=PALE, **look)
    axis.add_patch(head)
    for side in (-1, 1):
        eye = (middle + side * 1.4 * s, y + 5.7 * s)
        axis.add_patch(Circle(eye, 0.33 * s, fc=INK, zorder=layer))
        brow = np.array([0.8, 2.0]) * side * s + middle
        axis.plot(brow, [y + 6.8 * s] * 2, color=INK, lw=0.9, zorder=layer)
    line = np.linspace(-1, 1, 15)
    mouth = y + 3.1 * s + smile * s * (line**2 - 0.5)
    axis.plot(middle + 1.5 * s * line, mouth, color=INK, lw=1.1, zorder=layer)
    if heat:
        heatmap(axis, x, y, s, heat)


def heatmap(axis, x, y, s, spots):
    """Lay 10 x 10 blue squares over a face. Each spot is (column, row, width)."""
    for row in range(10):
        for column in range(10):
            power = max(
                np.exp(-((column - a) ** 2 + (row - b) ** 2) / w) for a, b, w in spots
            )
            if power > 0.08:
                spot = Rectangle((x + column * s, y + row * s), s, s, lw=0)
                spot.set(zorder=3, fc=BLUE, alpha=round(0.75 * float(power), 3))
                axis.add_patch(spot)


def video(axis, x, y, size=8):
    """Draw a pile of frames. The front one is the last one, the face is happy."""
    for step, smile in enumerate((0, 0.5, 1.1)):
        face(axis, x + step * 1.7, y + (2 - step) * 1.7, size, smile, layer=2 + step)


def small_model(axis, x, y, shrunk=None):
    """Draw 16 blocks in a row. The shrunk one is dark and lower."""
    for block in range(16):
        dark = block == shrunk
        tall = 3.5 if dark else 7
        bar = Rectangle((x + block * 1.5, y - tall / 2), 1.1, tall, lw=0.8, ec=INK)
        bar.set_facecolor(INK if dark else PALE)
        axis.add_patch(bar)


def test_blocks(axis) -> None:
    """Panel a: shrink one block and compare heatmap and score."""
    panel(
        axis, 45, 38, "a", "Test every block alone", "350 validation clips   T1, T3, T7"
    )
    video(axis, 4, 55)
    words(axis, 9.7, 52.6, "Face video")
    for y, name, block in (
        (71, "Full model, 32 bit", None),
        (53, "Block k at 2 bit", 5),
    ):
        arrow(axis, (15.6, 62), (19, 62), (19, y), (23.7, y))
        small_model(axis, 24, y, block)
        words(axis, 35.8, y + 5.2, name, weight="bold")
        arrow(axis, (48.3, y), (53.5, y))
        turn = y + 6 if block is None else y - 6
        arrow(
            axis,
            (50.3, y),
            (50.3, turn),
            (77.5, turn),
            (77.5, y + (2.6 if turn > y else -2.6)),
        )
    words(axis, 35.8, 47.8, "Repeat for k = 1 to 16", colour=SOFT)
    face(axis, 53.5, 66.8, 8.4, 1.1, [(4.5, 2.6, 5)])
    face(axis, 53.5, 48.8, 8.4, 1.1, [(2.2, 6.5, 5), (7.5, 1.5, 3)])
    words(axis, 63, 71, "Heatmap", ha="left")
    words(axis, 63, 53, "Heatmap", ha="left")
    box(axis, 73, 68.4, 9, 5.2, "UAR")
    box(axis, 73, 50.4, 9, 5.2, "UAR$_k$")
    box(axis, 47.7, 58.6, 20, 6.4, "Heatmap change $h_k$\n1 − correlation", edge=BLUE)
    box(axis, 69.5, 58.6, 16, 6.4, "Score drop $s_k$\nUAR − UAR$_k$", edge=ORANGE)
    for x, top, low in ((57.7, 66.8, 57.2), (77.5, 68.4, 55.6)):
        arrow(axis, (x, top), (x, 65))
        arrow(axis, (x, low), (x, 58.6))


def plan_row(axis, y, name, picked, colour, size) -> None:
    """Draw the bits of one model: first layer, 16 blocks, last layer."""
    words(axis, 4, y + 1.7, name, ha="left", weight="bold")
    cells = [8] + [4 if block in picked else 3 for block in range(1, 17)] + [8]
    for place, bits in enumerate(cells):
        x = 26 + place * 2.75 + (0.8 if place else 0) + (0.8 if place == 17 else 0)
        strong = bits == 4
        axis.add_patch(
            Rectangle(
                (x, y), 2.75, 3.4, fc=colour if strong else "white", ec=INK, lw=0.8
            )
        )
        look = (
            {"colour": "white", "weight": "bold"} if strong and colour == BLUE else {}
        )
        words(axis, x + 1.37, y + 1.65, str(bits), 9.5, **look)
    words(axis, 86, y + 1.7, f"{size:.1f} MB", ha="right")


def choose_bits(axis) -> None:
    """Panel b: rank the blocks in two ways and give the top 4 more bits."""
    models = read("step5_all_folds")["models"]
    note = "example: fold 1   T4, T7"
    panel(axis, 17, 25, "b", "Give the 4 most sensitive blocks more bits", note)
    words(axis, 27.4, 35.9, "First\nlayer", 9)
    words(axis, 51.5, 35.4, "Block 1 to 16", 9)
    words(axis, 75.7, 35.9, "Last\nlayer", 9)
    rows = (
        (29.6, "Largest $h_k$ (ours)", "heatmap_way", BLUE),
        (24.8, "Largest $s_k$ (usual)", "score_drop_way", ORANGE),
        (20, "Uniform 3 bit", "all_3_bit", "white"),
    )
    for y, name, key, colour in rows:
        model = models[key]
        plan_row(axis, y, name, model["blocks_at_4_bit"][0], colour, model["size_mb"])
    words(axis, 26, 18.4, "The number in each cell is its bits.", 9, SOFT, ha="left")


def final_test(axis) -> None:
    """Panel c: test every model once on the test clips."""
    files = (ROOT / "results").glob("step1_test_*.json")
    clips = sum(read(file.stem)["clips"] for file in files)
    panel(
        axis,
        1,
        13,
        "c",
        "Compare on unseen clips",
        f"{clips:,} test clips, 5 folds   T1, T2, T5, T6",
    )
    box(axis, 4, 2.6, 22, 6, "Unseen face videos")
    box(axis, 32, 2.6, 24, 6, "Full, uniform 8, 4, 3 bit\nand both mixed models")
    box(axis, 62, 2.6, 24, 6, "WAR, UAR, recall,\nsize and CPU time")
    arrow(axis, (26, 5.6), (32, 5.6))
    arrow(axis, (56, 5.6), (62, 5.6))


def method() -> None:
    """Figure 1: how the bits are chosen and tested."""
    figure, axis = canvas(84)
    test_blocks(axis)
    choose_bits(axis)
    final_test(axis)
    arrow(axis, (45, 45), (45, 42))
    arrow(axis, (45, 17), (45, 14))
    save(figure, "method_picture")


def token_cube(axis, x, y) -> None:
    """Draw 8 x 10 x 10 tokens. Thick lines cut them into 8 regions, one is dark."""
    s, dx, dy = 0.95, 0.75, 0.5
    front = lambda c, r, d: (x + c * s + d * dx, y + r * s + d * dy)  # noqa: E731
    sides = {
        "front": [front(0, 0, 0), front(10, 0, 0), front(10, 10, 0), front(0, 10, 0)],
        "top": [front(0, 10, 0), front(10, 10, 0), front(10, 10, 8), front(0, 10, 8)],
        "right": [front(10, 0, 0), front(10, 0, 8), front(10, 10, 8), front(10, 10, 0)],
    }
    for points in sides.values():
        axis.add_patch(Polygon(points, fc="white", ec=INK, lw=1.4))
    dark = (
        [front(0, 5, 0), front(10, 5, 0), front(10, 10, 0), front(0, 10, 0)],
        [front(0, 10, 0), front(10, 10, 0), front(10, 10, 2), front(0, 10, 2)],
        [front(10, 5, 0), front(10, 5, 2), front(10, 10, 2), front(10, 10, 0)],
    )
    for points in dark:
        axis.add_patch(Polygon(points, fc=MID, lw=0))

    def line(a, b, thick):
        axis.plot(*zip(a, b, strict=True), color=INK, lw=1.4 if thick else 0.35)

    for n in range(11):
        line(front(n, 0, 0), front(n, 10, 0), n in (0, 10))
        line(front(n, 10, 0), front(n, 10, 8), n in (0, 10))
        line(front(0, n, 0), front(10, n, 0), n % 5 == 0)
        line(front(10, n, 0), front(10, n, 8), n % 5 == 0)
    for n in range(9):
        line(front(0, 10, n), front(10, 10, n), n % 2 == 0)
        line(front(10, 0, n), front(10, 10, n), n % 2 == 0)


def whole_model(axis) -> None:
    """Upper part of figure 2: from the video to the emotion."""
    video(axis, 2, 40.5)
    arrow(axis, (13.9, 45.5), (16.5, 45.5))
    box(axis, 16.5, 41.5, 10, 8, "First layer\n3D conv.")
    arrow(axis, (26.5, 45.5), (29.5, 45.5))
    token_cube(axis, 30, 40)
    arrow(axis, (45.9, 45.5), (48.5, 45.5))
    small_model(axis, 49, 45.5)
    arrow(axis, (72.8, 45.5), (75, 45.5))
    box(axis, 75, 41.5, 6, 8, "Last\nlayer")
    arrow(axis, (81, 45.5), (83, 45.5))
    for row, name in enumerate(EMOTIONS):
        weight = "bold" if name == "happy" else "normal"
        words(
            axis, 83.4, 51.5 - 2 * row, name.capitalize(), 8.5, weight=weight, ha="left"
        )
    for x, text in ((21.5, "8 bit"), (58.5, "16 blocks, 4 or 3 bit"), (78, "8 bit")):
        words(axis, x, 51.5, text, weight="bold")
    arrow(axis, (71.3, 49), (71.3, 53.4))
    words(axis, 71.3, 54.6, "Heatmap", weight="bold")
    under = {
        7.7: "16 frames\n160 × 160",
        21.5: "Cuts the video\ninto pieces",
        37.9: "8 × 10 × 10 tokens\nin 8 regions",
        54: "8 × 101 tokens\n512 numbers each",
        78: "Mean of the\nsummary\ntokens",
        86.3: "7 scores",
    }
    for x, text in under.items():
        words(axis, x, 37.4, text, 8.5, SOFT)


def squares(axis, x, y, dark=False, size=1.3) -> None:
    """Draw one token. Dark means summary token."""
    axis.add_patch(
        Rectangle((x, y), size, size, fc=INK if dark else "white", ec=INK, lw=0.8)
    )


def local_step(axis, x) -> None:
    """Step 1: all tokens of one region look at each other."""
    for left in (x + 1, x + 10.3):
        region = Rectangle((left, 12.3), 8.3, 8.7, fc=PALE, ec=LINE, lw=0.8, zorder=0.8)
        axis.add_patch(region)
        spots = [(left + 0.8 + n % 3 * 2.7, 15.7 - n // 3 * 2.4) for n in range(6)]
        spots.insert(0, (left + 3.5, 19))
        for i, (a, b) in enumerate(spots):
            squares(axis, a, b, dark=i == 0)
            for c, d in spots[:i]:
                ends = [a + 0.65, c + 0.65], [b + 0.65, d + 0.65]
                axis.plot(*ends, color=LINE, lw=0.6, zorder=0.9)


def global_step(axis, x) -> None:
    """Step 2: the 8 summary tokens look at each other."""
    turn = np.arange(8) * np.pi / 4 + np.pi / 8
    a, b = x + 9.8 + 4.6 * np.cos(turn), 16.7 + 3.7 * np.sin(turn)
    for i in range(8):
        for j in range(i):
            axis.plot([a[i], a[j]], [b[i], b[j]], color=LINE, lw=0.6, zorder=0.9)
    for i in range(8):
        squares(axis, a[i] - 0.65, b[i] - 0.65, dark=True)


def mixed_step(axis, x) -> None:
    """Step 3: every normal token reads the 8 summary tokens."""
    for n in range(8):
        for m in range(8):
            ends = [x + 1.95 + n * 2.25, x + 1.95 + m * 2.25]
            axis.plot(ends, [19, 14.3], color=LINE, lw=0.45, zorder=0.9)
        squares(axis, x + 1.3 + n * 2.25, 19, dark=True)
        squares(axis, x + 1.3 + n * 2.25, 13)


def alone_step(axis, x) -> None:
    """Step 4: two linear layers work on each token alone."""
    squares(axis, x + 0.8, 16)
    arrow(axis, (x + 2.1, 16.65), (x + 4.4, 16.65))
    box(axis, x + 4.4, 13, 3, 7.3, face=PALE)
    arrow(axis, (x + 7.4, 16.65), (x + 11, 16.65))
    box(axis, x + 11, 14.6, 3, 4.1, face=PALE)
    arrow(axis, (x + 14, 16.65), (x + 16.7, 16.65))
    squares(axis, x + 16.7, 16)


def one_block(axis) -> None:
    """Lower part of figure 2: the four steps inside one block."""
    for near, far in ((64, 60), (65.1, 78)):
        axis.plot([near, far], [42, 30], color=LINE, lw=0.8, ls=(0, (4, 3)), zorder=0)
    panel(axis, 1, 29, "b", "Inside one block", "11 linear layers: 3 + 3 + 3 + 2")
    steps = (
        (local_step, "1  Local attention", "Each region looks\nonly at itself"),
        (global_step, "2  Global attention", "The 8 summary\ntokens talk"),
        (mixed_step, "3  Local to global", "Every token reads\nthe summary tokens"),
        (alone_step, "4  Feed forward", "Each token is\nworked on alone"),
    )
    for place, (draw, name, text) in enumerate(steps):
        x = 3.6 + place * 21.4
        words(axis, x + 9.5, 23.7, name, weight="bold")
        draw(axis, x)
        words(axis, x + 9.5, 9, text, 9)
        if place:
            arrow(axis, (x - 1.7, 16.65), (x, 16.65))
    squares(axis, 24, 3.2)
    words(axis, 26.2, 3.8, "token (one piece of the video)", 9, ha="left")
    squares(axis, 54, 3.2, dark=True)
    words(axis, 56.2, 3.8, "summary token (one per region)", 9, ha="left")


def architecture() -> None:
    """Figure 2: the model MAE DFER and where our bits go."""
    figure, axis = canvas(59)
    words(axis, 4, 56.6, "(a)  The model MAE DFER", 11, weight="bold", ha="left")
    one_block(axis)
    whole_model(axis)
    save(figure, "model_picture")


def main() -> None:
    """Draw both figures."""
    plt.rcParams.update({"font.size": 10.5, "svg.hashsalt": "thesis"})
    method()
    architecture()


if __name__ == "__main__":
    main()
