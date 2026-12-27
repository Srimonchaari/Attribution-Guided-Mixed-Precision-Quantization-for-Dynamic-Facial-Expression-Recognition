"""Step 6: run really shrunk models on the CPU and measure time and size.

Uses torchao with its ARM parts, built from source (version 0.18.0). All models use
one CPU thread and take turns, so that a busy moment does not hit only one model.
The first layer (Conv3d) stays at 32 bit here, because the tool shrinks Linear only.

With a name, for example "step6_cpu_time.py github_linux_arm", it uses random weights
and a random clip. So it runs on other computers without the data and the model file.
"""

import copy
import json
import platform
import statistics
import subprocess
import sys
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

from step1_baseline import (
    ROOT,
    SEED,
    build_model,
    load_clip,
    load_model,
    pick_clips,
)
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


def cpu_name() -> str:
    """Return the name of the processor."""
    if platform.system() == "Darwin":
        command = ["sysctl", "-n", "machdep.cpu.brand_string"]
        return subprocess.check_output(command, text=True).strip()
    lines = subprocess.check_output(["lscpu"], text=True).splitlines()
    names = [line.split(":")[1].strip() for line in lines if "Model name" in line]
    return names[0] if names else "unknown"


def check(real: torch.nn.Module, full, bits: list[int], videos: list) -> dict:
    """Compare a real small model with the simulated one, with ordered inputs."""
    with inputs_in_order():
        answers = chances(real, videos)
    simulated, _ = shrink_mixed(full, bits)
    with shrunk_flow(8):
        return compare(answers, chances(simulated, videos))


def main() -> None:
    """Check the answers, then measure size and time."""
    torch.set_num_threads(1)
    torch.manual_seed(SEED)
    name = sys.argv[1] if len(sys.argv) > 1 else ""
    if name:
        full, videos = build_model(), [torch.randn(2, 3, 16, 160, 160)]
    else:
        full = load_model()
        videos = [load_clip(folder) for folder, _ in pick_clips("validation", CLIPS)]
    result: dict = {
        "tool": f"torchao {torchao.__version__}, torch {torch.__version__}",
        "machine": f"{platform.system()} {platform.machine()}",
        "cpu": cpu_name(),
        "random_weights_and_clip": bool(name),
        "threads": 1,
        "rounds": ROUNDS,
        "check_clips": 0 if name else CLIPS,
        "seed": SEED,
        "first_layer_bits": 32,
        "models": {},
    }
    models = {"full": full}
    checks: dict[str, dict] = {"full": {}}
    with torch.inference_mode():
        for key, bits in PLAN.items():
            models[key] = shrink_really(full, bits)
            checks[key] = {} if name else check(models[key], full, bits, videos)
        with inputs_in_order():
            times = measure(models, videos[0])
    for key, model in models.items():
        result["models"][key] = {
            "real_size_mb": real_size_mb(model),
            "ms_per_clip_median": round(statistics.median(times[key]), 1),
            "ms_per_clip_lowest": round(min(times[key]), 1),
            "ms_per_clip_highest": round(max(times[key]), 1),
        } | checks[key]
    text = json.dumps(result, indent=2)
    (ROOT / f"results/step6_cpu_time{name and '_' + name}.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
