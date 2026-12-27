"""Step 6: run really shrunk models on the CPU and measure time and size.

Uses torchao with its ARM parts, built from source (version 0.18.0). All models use
one CPU thread and take turns, so that a busy moment does not hit only one model.
The first layer (Conv3d) stays at 32 bit here, because the tool shrinks Linear only.
"""

import copy
import json
import platform
import statistics
import time
from collections.abc import Iterator
from contextlib import contextmanager

import torch
import torchao
from torchao.quantization import IntxUnpackedToInt8Tensor
from torchao.quantization.quantize_.workflows.intx.intx_opaque_tensor import (
    IntxOpaqueTensor,
)
from torchao.quantization.quantize_.workflows.intx.intx_unpacked_to_int8_tensor import (
    IntxUnpackedToInt8TensorActivationQuantization as Flow,
)

from step1_baseline import ROOT, SEED, load_clip, load_model, pick_clips
from step2_shrink_all import shrunk_flow
from step2_uniform import EDGE_BITS, shrink_mixed
from step5_test import PLAN

CLIPS, ROUNDS = 14, 12


@contextmanager
def inputs_in_order() -> Iterator[None]:
    """Pass the inputs of linear by position, the tool does not accept names."""
    plain = torch.nn.functional.linear
    torch.nn.functional.linear = lambda input, weight, bias=None: plain(
        input, weight, bias
    )
    try:
        yield
    finally:
        torch.nn.functional.linear = plain


def pack(layer: torch.nn.Linear, bits: int) -> None:
    """Store the weight in few bits, with the same steps as round_weight in step 2."""
    weight = layer.weight.detach()
    step = weight.abs().amax(1, keepdim=True).clamp(min=1e-12) / (2 ** (bits - 1) - 1)
    rounded = IntxUnpackedToInt8Tensor.from_hp(
        weight,
        (1, weight.shape[1]),  # pyright: ignore
        getattr(torch, f"int{bits}"),
        activation_quantization=Flow.INT8_ASYM_PER_TOKEN,
        intx_choose_qparams_algorithm=None,
        custom_scale=step,
        custom_zero_point=torch.zeros_like(step, dtype=torch.int8),
    )
    bias = None if layer.bias is None else layer.bias.detach()
    packed = IntxOpaqueTensor.from_intx_unpacked_to_int8_tensor(rounded, bias=bias)
    layer.weight = torch.nn.Parameter(packed, requires_grad=False)
    layer.register_parameter("bias", None)  # it is inside the packed weight now


def shrink_really(model: torch.nn.Module, bits: list[int]) -> torch.nn.Module:
    """Return a copy whose Linear weights are stored in few bits."""
    small = copy.deepcopy(model)
    for name, layer in small.named_modules():
        if isinstance(layer, torch.nn.Linear):
            inside = name.startswith("blocks.")
            pack(layer, bits[int(name.split(".")[1])] if inside else EDGE_BITS)
    return small


def real_size_mb(model: torch.nn.Module) -> float:
    """Add up the memory of all stored numbers."""
    total = 0
    for number in model.parameters():
        stored = getattr(number, "packed_weights", number)
        total += stored.numel() * stored.element_size()
    return round(total / 1e6, 1)


def chances(model: torch.nn.Module, videos: list) -> torch.Tensor:
    """Return the chance of each emotion for every clip."""
    return torch.stack([model(video).softmax(1).mean(0) for video in videos])


def compare(real: torch.Tensor, simulated: torch.Tensor) -> dict:
    """Compare the answers of the real and the simulated small model."""
    return {
        "same_answer": int((real.argmax(1) == simulated.argmax(1)).sum()),
        "largest_chance_difference": round(float((real - simulated).abs().max()), 3),
    }


def measure(models: dict, video: torch.Tensor) -> dict[str, list[float]]:
    """Time every model in turns, in milliseconds for one clip (two views)."""
    times: dict[str, list[float]] = {name: [] for name in models}
    for turn in range(ROUNDS + 1):
        for name, model in models.items():
            start = time.perf_counter()
            model(video)
            if turn:  # the first turn is a warm up
                times[name].append(1000 * (time.perf_counter() - start))
    return times


def main() -> None:
    """Check the answers, then measure size and time."""
    torch.set_num_threads(1)
    full = load_model()
    videos = [load_clip(folder) for folder, _ in pick_clips("validation", CLIPS)]
    result: dict = {
        "tool": f"torchao {torchao.__version__}, torch {torch.__version__}",
        "machine": f"{platform.system()} {platform.machine()}",
        "threads": 1,
        "rounds": ROUNDS,
        "check_clips": CLIPS,
        "seed": SEED,
        "first_layer_bits": 32,
        "models": {},
    }
    models = {"full": full}
    checks: dict[str, dict] = {"full": {}}
    with torch.inference_mode():
        for name, bits in PLAN.items():
            models[name] = shrink_really(full, bits)
            with inputs_in_order():
                real = chances(models[name], videos)
            simulated, _ = shrink_mixed(full, bits)
            with shrunk_flow(8):
                checks[name] = compare(real, chances(simulated, videos))
        with inputs_in_order():
            times = measure(models, videos[0])
    for name, model in models.items():
        result["models"][name] = {
            "real_size_mb": real_size_mb(model),
            "ms_per_clip_median": round(statistics.median(times[name]), 1),
            "ms_per_clip_lowest": round(min(times[name]), 1),
            "ms_per_clip_highest": round(max(times[name]), 1),
        } | checks[name]
    text = json.dumps(result, indent=2)
    (ROOT / "results/step6_cpu_time.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
