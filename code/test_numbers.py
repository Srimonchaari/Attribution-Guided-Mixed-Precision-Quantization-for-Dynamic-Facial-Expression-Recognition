"""Check 4: are the README scores and the graphs the same as the result files?"""

import pytest

import step6_graphs
from step1_baseline import ROOT
from step5_all_folds import readme_part
from step6_graphs import read

README = (ROOT / "README.md").read_text()
NAMES = {
    "all_8_bit": "All blocks 8 bit",
    "all_4_bit": "All blocks 4 bit",
    "all_3_bit": "All blocks 3 bit",
    "heatmap_way": "4 blocks at 4 bit, chosen by heatmap change",
    "score_drop_way": "4 blocks at 4 bit, chosen by score drop",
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


def test_method_picture() -> None:
    """The scores inside the method picture are the means of the five folds."""
    picture = (ROOT / "thesis/method_picture.svg").read_text()
    for model in read("step5_all_folds")["models"].values():
        for kind in ("WAR", "UAR"):
            assert f">{model[kind]['mean']:.2f}<" in picture


def test_graphs(monkeypatch, tmp_path) -> None:
    """Draw every graph again and compare it with the saved one."""

    def save(figure, name: str) -> None:
        figure.savefig(
            tmp_path / f"{name}.svg", metadata={"Date": None}, facecolor="white"
        )
        step6_graphs.plt.close(figure)

    monkeypatch.setattr(step6_graphs, "save", save)
    step6_graphs.main()
    drawn = sorted(tmp_path.glob("*.svg"))
    assert [f.name for f in drawn] == [
        f.name for f in sorted((ROOT / "thesis").glob("graph_*.svg"))
    ]
    for file in drawn:
        same = file.read_text() == (ROOT / "thesis" / file.name).read_text()
        assert same, f"{file.name} is old, run code/step6_graphs.py"
