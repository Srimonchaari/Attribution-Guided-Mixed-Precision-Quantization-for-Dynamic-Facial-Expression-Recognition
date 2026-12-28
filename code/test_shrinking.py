"""Check 3: does the shrinking do what we say? Uses a tiny model, no DFEW data."""

import copy
import json

import torch

from step1_baseline import EMOTIONS, ROOT, score
from step2_shrink_all import round_flow, round_weight
from step2_uniform import shrink_mixed
from step5_test import PLAN, plan


class Tiny(torch.nn.Module):
    """A first layer, two blocks and a last layer, named like in the real model."""

    def __init__(self) -> None:
        """Build the layers with random weights."""
        super().__init__()
        self.first = torch.nn.Conv3d(3, 4, 2)
        self.blocks = torch.nn.ModuleList(torch.nn.Linear(300, 4) for _ in range(2))
        self.head = torch.nn.Linear(300, 7)


def most_values(weight: torch.Tensor) -> int:
    """Count the different values in each row and return the highest count."""
    return max(len(row.unique()) for row in weight.flatten(1))


def test_few_bits_give_few_values() -> None:
    """With 4 bit a row has at most 15 different values, with 3 bit at most 7."""
    weight = torch.randn(5, 2000, generator=torch.Generator().manual_seed(0))
    for bits, allowed in {8: 255, 4: 15, 3: 7, 2: 3}.items():
        assert most_values(round_weight(weight, bits)) <= allowed


def test_rounding_error_is_at_most_half_a_step() -> None:
    """Every number moves to its nearest step and not further."""
    weight = torch.randn(5, 2000, generator=torch.Generator().manual_seed(0))
    for bits in (8, 4, 3, 2):
        step = weight.abs().amax(1, keepdim=True) / (2 ** (bits - 1) - 1)
        error = (round_weight(weight, bits) - weight).abs()
        assert (error <= step / 2 + 1e-5).all()


def test_activations_have_at_most_256_values() -> None:
    """Activations use 8 bit, so 256 values."""
    flow = torch.randn(5000, generator=torch.Generator().manual_seed(0))
    assert len(round_flow(flow, 8).unique()) <= 256


def test_every_layer_gets_its_own_bits() -> None:
    """Block 1 gets 4 bit, block 2 gets 3 bit, first and last layer stay at 8 bit."""
    torch.manual_seed(0)
    model = Tiny()
    before = copy.deepcopy(model.state_dict())
    small, size = shrink_mixed(model, [4, 3])
    pairs = [
        (small.first, model.first, 8),
        (small.blocks[0], model.blocks[0], 4),
        (small.blocks[1], model.blocks[1], 3),
        (small.head, model.head, 8),
    ]
    for shrunk, full, bits in pairs:
        assert torch.equal(shrunk.weight, round_weight(full.weight, bits))
    for name, weight in model.state_dict().items():
        assert torch.equal(weight, before[name]), "the full model was changed"
    weights = 96 * 8 + 1200 * 4 + 1200 * 3 + 2100 * 8
    steps_and_bias = 2 * (4 + 4 + 4 + 7) * 32
    assert size == round((weights + steps_and_bias) / 8 / 1e6, 1)


def test_scores_by_hand() -> None:
    """3 of 4 happy and 0 of 1 sad: WAR is 60, UAR is 37.5."""
    happy, sad = EMOTIONS[:2]
    rows = [["", happy, happy, 0.0]] * 3 + [["", happy, sad, 0.0]]
    result = score([*rows, ["", sad, happy, 0.0]])
    assert (result["WAR"], result["UAR"]) == (60.0, 37.5)


def test_both_ways_have_the_same_budget() -> None:
    """Both ways upgrade 4 blocks, and the saved test used exactly this plan."""
    assert plan() == PLAN, "the rule gives other blocks for fold 1"
    saved = json.loads((ROOT / "results/step5_test.json").read_text())
    assert PLAN["heatmap_way"].count(4) == PLAN["score_drop_way"].count(4) == 4
    assert saved["heatmap_way"]["size_mb"] == saved["score_drop_way"]["size_mb"]
    for name, bits in PLAN.items():
        assert saved[name]["block_bits"] == bits
