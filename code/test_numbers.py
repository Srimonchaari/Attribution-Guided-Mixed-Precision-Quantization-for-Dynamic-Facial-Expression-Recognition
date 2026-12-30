"""Check 4: are the README scores and the graphs the same as the result files?"""

import base64
import io
import re

import pytest
from PIL import Image

import step6_graphs
import step6_method_figures
from step1_baseline import ROOT
from step5_all_folds import readme_part
from step6_graphs import read

FRONT = (ROOT / "README.md").read_text()
README = FRONT + "".join(p.read_text() for p in sorted((ROOT / "docs").glob("*.md")))
NAMES = {
    "all_8_bit": "Uniform 8 bit",
    "all_4_bit": "Uniform 4 bit",
    "all_3_bit": "Uniform 3 bit",
    "heatmap_way": "Heatmap way",
    "score_drop_way": "Score drop way",
}


def test_full_model_score() -> None:
    """The score of our own run."""
    data = read("step1_test_2341_clips_mps")
    assert f"| Our run | {data['WAR']:.2f} | {data['UAR']:.2f} |" in README


def test_hide_test() -> None:
    """The two numbers of the heatmap check."""
    data = read("step1_hide_test")["hide_20_percent"]
    red, other = round(data["drop_red"]), round(data["drop_random"])
    text = " ".join(README.split())
    assert f"confidence by {red} points, hiding random places by {other}." in text


@pytest.mark.parametrize("key", NAMES)
def test_small_model_scores(key: str) -> None:
    """Size, WAR and UAR of each small model."""
    data = read("step5_test")[key]
    size, war, uar = data["size_mb"], data["WAR"], data["UAR"]
    assert f"| {NAMES[key]} | {size:.1f} MB | {war:.2f} | {uar:.2f} |" in README


@pytest.mark.parametrize("key", ["full", *NAMES])
def test_cpu_times(key: str) -> None:
    """Real size and CPU time of each model."""
    data = read("step6_cpu_time")["models"][key]
    size, time = data["real_size_mb"], data["ms_per_clip_median"]
    name = NAMES.get(key, "Full model")
    assert f"| {name} | {size:.1f} MB | {time:.0f} ms |" in README


@pytest.mark.parametrize("file", sorted((ROOT / "results").glob("step6_*_github_*")))
def test_cpu_times_on_github(file) -> None:
    """The six times of each GitHub computer stand in one table row."""
    models = read(file.stem)["models"].values()
    row = " | ".join(f"{model['ms_per_clip_median']:.0f}" for model in models)
    assert f" | {row} |" in README


def test_five_folds() -> None:
    """The table of all folds is the one made from the joined result."""
    if (ROOT / "results/step5_all_folds.json").exists():
        assert readme_part(read("step5_all_folds")) in README


def test_first_table() -> None:
    """Table 1 of the README: size, WAR and UAR of every model."""
    models = read("step5_all_folds")["models"]
    front = FRONT.replace("*", "")
    size = read("step2_first_look")["32_bit"]["size_mb"]
    for key, name in {
        "full": "Full model, 32 bit",
        "all_8_bit": "8 bit in every block",
        "all_4_bit": "4 bit in every block",
        "heatmap_way": "Heatmap way",
        "score_drop_way": "Usual way (score drop)",
        "all_3_bit": "3 bit in every block",
    }.items():
        model = models[key]
        mb, war, uar = (
            model.get("size_mb", size),
            model["WAR"]["mean"],
            model["UAR"]["mean"],
        )
        assert f"| {name} | {mb:.1f} | {war:.2f} | {uar:.2f} |" in front


def test_links() -> None:
    """Every link to a file or a heading of our pages works, and no page is folded."""
    pages = [ROOT / "README.md", *(ROOT / "docs").glob("*.md")]
    for page in pages:
        text = page.read_text()
        links = re.findall(r"\]\(([^)\s]+)\)", text)
        links += re.findall(r'(?:src|href)="([^"]+)"', text)
        for link in links:
            if link.startswith("http"):
                continue
            name, _, heading = link.partition("#")
            file = page.parent / name if name else page
            assert file.exists(), f"{page.name}: {link}"
            if heading:
                lines = re.findall(r"^#+ (.+)$", file.read_text(), re.MULTILINE)
                marks = [re.sub(r"[^\w\- ]", "", x.lower()) for x in lines]
                assert heading in [m.replace(" ", "-") for m in marks], link


def test_answer() -> None:
    """The numbers in the short answer and in the limits."""
    models = read("step5_all_folds")["models"]
    gaps = read("step5_all_folds")["uar_gaps"]
    full, ours = models["full"]["UAR"]["mean"], models["heatmap_way"]["UAR"]["mean"]
    size = read("step2_first_look")["32_bit"]["size_mb"]
    small = models["heatmap_way"]["size_mb"]
    eight, four = models["all_8_bit"], models["all_4_bit"]
    gap = gaps["heatmap_way_minus_score_drop_way"]["mean"]
    lost = -gaps["heatmap_way_minus_all_4_bit"]["mean"]
    for text in (
        f"about {size / small:.0f} times smaller: from {size} MB to {small} MB",
        f"loses {full - ours:.2f} points: UAR goes from {full} to {ours}",
        f"The difference is {gap:.2f} points",
        f"if {eight['size_mb']} MB is small enough",
        f"almost the full score (UAR {eight['UAR']['mean']})",
        f"scores {lost:.2f} points higher than the heatmap way",
        f"needs {four['size_mb']} MB, not {small} MB",
    ):
        assert text in README


def test_random_blocks() -> None:
    """The comparison with 4 random blocks."""
    data = read("step5_random")
    ways = [data["heatmap_way"], data["score_drop_way"]]
    keys = ("minus_random", "added_later_minus_random_with_block_1")
    (first, second), others = ([way[key] for key in keys] for way in ways)
    for gap, name in ((first, "All random sets"), (second, "Only random sets with")):
        low, high = gap["95_percent_range"]
        row = rf"\| {name}[^|]*\| \+{gap['mean']:.2f} \| {low:.2f} to {high:.2f} \|"
        assert re.search(row, README)
    assert first["mean"] == others[0]["mean"]  # "Both ways score ... higher"
    assert f"(+{others[0]['mean']:.2f} and +{others[1]['mean']:.2f})" in README
    assert f"Both ways score {first['mean']:.2f} points higher" in README
    limits = read("step5_all_folds")["models"]["heatmap_way"]["UAR"]["folds"]
    reach = [
        name
        for sets, limit in zip(data["uar_of_each_set"], limits, strict=True)
        for name, score in sets.items()
        if score >= limit
    ]
    assert len(reach) == ways[0]["random_sets_as_good_or_better"]
    assert all(name.startswith("1_") for name in reach)
    text = f"{len(reach)} of the {data['random_sets']} random sets score as high"
    assert text in README and f"All {len(reach)} contain block 1" in README
    count = data["with_block_1"]["sets"]
    assert f"Only {count} of the {data['random_sets']} random sets contain" in README


def test_stable_choice() -> None:
    """The blocks each way chooses, and how often it chooses them again."""
    ways = read("step5_stable_choice")["ways"]
    models = read("step5_all_folds")["models"]
    pairs = []
    for way in ("heatmap_way", "score_drop_way"):
        pairs.append([fold["blocks"] for fold in ways[way]["folds"]])
        assert pairs[-1] == models[way]["blocks_at_4_bit"]
    for fold, (ours, usual) in enumerate(zip(*pairs, strict=True), start=1):
        first, second = (", ".join(map(str, blocks)) for blocks in (ours, usual))
        both = len(set(ours) & set(usual))
        assert f"| {fold} | {first} | {second} | {both} |" in README
    for way, name in {
        "heatmap_way": "Heatmap way",
        "score_drop_way": "Score drop way",
        "confidence_drop_only": "Confidence drop only",
    }.items():
        data = ways[way]
        same = f"{data['same_as_heatmap_way_percent']} % "
        same = "" if way == "heatmap_way" else same
        row = f"| {name} | {data['same_blocks_again_percent']} % | {same}"
        assert f"{row}| {data['with_block_1_percent']} % |" in README


def test_two_orders() -> None:
    """How well heatmap change and score drop agree on the order of the blocks."""
    files = ["step3_one_block_2bit"]
    files += [f"step3_one_block_2bit_fold{fold}" for fold in range(2, 6)]
    match = [read(file)["order_match_heatmap_and_uar_drop"] for file in files]
    mean = sum(match) / len(match)
    text = f"is {mean:.2f} ({min(match):.2f} to {max(match):.2f})"
    assert text in README
    orders = read("step3_compare_orders")
    three, four = (
        orders[f"{bits}_bit"]["order_match_heatmap_and_wrong_answers"]["value"]
        for bits in (3, 4)
    )
    assert f"the match is weaker: {three:.2f} and {four:.2f}" in README


def test_which_size() -> None:
    """The gain over 3 bit in every block, and the choice at 44 MB."""
    data = read("step5_all_folds")
    models = data["models"]
    ours, three, four = (
        models[key] for key in ("heatmap_way", "all_3_bit", "all_4_bit")
    )
    gain = round(ours["UAR"]["mean"] - three["UAR"]["mean"], 2)
    more = ours["size_mb"] - three["size_mb"]
    assert f"wins back {gain:.2f} points compared with 3 bit" in README
    assert f"for {more:.1f} MB more" in README
    text = f"With {four['size_mb']} MB, 4 bit in every block is the better choice"
    assert f"{text} (UAR {four['UAR']['mean']})" in README


def test_why_4_blocks() -> None:
    """A quarter of the space, two thirds of the score, and the clips that flip."""
    data = read("step4_healing")
    score, size = data["uar"]["heatmap"], data["size_mb"]
    assert round((size[4] - size[0]) / (size[16] - size[0]), 2) == 0.25
    assert round((score[4] - score[0]) / (score[16] - score[0]), 2) == 0.67
    assert "need a quarter of the extra space between 3 and 4 bit" in README
    assert "bring back two thirds of the score between them" in README
    clips = data["clips"]  # 50 of each emotion, so UAR is the share of right clips
    fewer = round((score[10] - score[12]) * clips / 100)
    assert f"From 10 to 12 blocks we lose {fewer} of {clips} clips" in README


def test_block_1_at_4_bit() -> None:
    """Block 1 alone at the precision of the final model."""
    data = read("step3_one_block")
    assert data["bits"] == 4
    first = data["blocks"][0]
    text = f"by only {first['heatmap_change']:.2f} and costs {first['uar_drop']:.1f}"
    assert text in README


def test_answer_speed() -> None:
    """How much faster or slower the small model is, in the short answer."""

    def ratio(name: str) -> float:
        models = read(name)["models"]
        full, small = models["full"], models["heatmap_way"]
        return full["ms_per_clip_median"] / small["ms_per_clip_median"]

    amd = [ratio(f"step6_cpu_openvino_github_linux_x64_{n}") for n in (2, 4)]
    assert f"{min(amd):.1f} to {max(amd):.1f} times faster on two newer AMD" in README
    assert f"{1 / ratio('step6_cpu_time'):.1f} times slower on my Mac" in README


def test_block_and_heatmap_numbers() -> None:
    """Block 1, the half that comes back, the uniform heatmaps and the example."""
    first = read("step3_one_block_2bit")["blocks"][0]
    change, drop = first["heatmap_change"], first["uar_drop"]
    assert f"({change:.2f} of 1) and the UAR drops by {drop:.0f} points" in README
    healing = read("step4_healing")
    low, one = healing["uar"]["heatmap"][:2]
    assert round((one - low) / (healing["full_model_uar"] - low), 2) == 0.5
    uniform = read("step2_uniform")
    a, b, c = (uniform[f"all_blocks_{n}_bit"]["heatmap_change"] for n in (8, 4, 3))
    text = f"is {a:.2f} at 8 bit, {b:.2f} at 4 bit and {c:.2f} at 3 bit"
    assert text in " ".join(README.split())
    example = read("step6_example_clip")
    assert f"says happy ({example['full_model']['chance']:.0f} %)" in README
    assert f"the heatmap changes by {example['heatmap_change']}" in README


def split_pictures(svg: str) -> tuple[str, list[bytes]]:
    """Return the svg without its pictures, and the pixels of each picture.

    Two computers can pack the same pixels in a different way.
    """
    pattern = r"data:image/png;base64,([^\"]+)"
    packed = re.findall(pattern, svg)
    pictures = [Image.open(io.BytesIO(base64.b64decode(p))) for p in packed]
    # the name of a picture is made from its packed form
    text = re.sub(r"image[0-9a-f]{10}", "image", re.sub(pattern, "", svg))
    return text, [picture.convert("RGBA").tobytes() for picture in pictures]


def test_graphs(monkeypatch, tmp_path) -> None:
    """Draw every chart and method figure again and compare it with the saved one."""

    def save(figure, name: str) -> None:
        figure.savefig(
            tmp_path / f"{name}.svg", metadata={"Date": None}, facecolor="white"
        )
        step6_graphs.plt.close(figure)

    thesis = ROOT / "thesis"
    for script in (step6_graphs, step6_method_figures):
        monkeypatch.setattr(script, "save", save)
        script.main()
    drawn = sorted(tmp_path.glob("*.svg"))
    saved = sorted([*thesis.glob("graph_*.svg"), *thesis.glob("*_picture.svg")])
    assert [file.name for file in drawn] == [file.name for file in saved]
    for file in drawn:
        saved_text = (thesis / file.name).read_text()
        same = split_pictures(file.read_text()) == split_pictures(saved_text)
        assert same, (
            f"{file.name} is old, run step6_graphs.py and step6_method_figures.py"
        )
