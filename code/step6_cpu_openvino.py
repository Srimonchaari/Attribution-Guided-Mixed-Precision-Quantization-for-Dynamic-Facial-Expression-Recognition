"""Step 6: CPU time of the small models with OpenVINO, for Intel and AMD processors.

The full model and the small models run in the same tool with one thread and take
turns. Weights use the same steps as round_weight in step 2. The first layer (Conv3d)
stays at 32 bit, like in step6_cpu_time.py.

With a name, for example "step6_cpu_openvino.py github_linux_x64", it uses random
weights and a random clip. Without a name it only checks the answers on real clips.
"""

import json
import platform
import statistics
import sys
import time

import numpy as np
import openvino as ov
import torch
from openvino import opset13 as ops

from step1_baseline import (
    ROOT,
    SEED,
    build_model,
    load_clip,
    load_model,
    pick_clips,
)
from step2_uniform import EDGE_BITS, shrink_mixed
from step5_test import PLAN
from step6_cpu_time import CLIPS, ROUNDS, compare, cpu_name

SHAPE = (2, 3, 16, 160, 160)
SETTINGS = {
    "INFERENCE_NUM_THREADS": 1,
    "NUM_STREAMS": 1,
    "INFERENCE_PRECISION_HINT": "f32",
    "PERFORMANCE_HINT": "LATENCY",
}


def convert(model: torch.nn.Module) -> ov.Model:
    """Turn the PyTorch model into an OpenVINO model."""
    with torch.no_grad():
        exported = torch.export.export(model, (torch.zeros(SHAPE),))
    return ov.convert_model(exported)


def small_weight(weight: np.ndarray, bits: int) -> ov.Node:
    """Store a weight in few bits. 3 bit has no signed type, so it is moved by 3."""
    top = 2 ** (bits - 1) - 1
    step = np.maximum(np.abs(weight).max(1, keepdims=True), 1e-12) / top
    whole = np.round(weight / step).astype(np.int8)
    if bits == 3:
        kind, whole = ov.Type.u3, (whole + top).astype(np.uint8)
    else:
        kind = {8: ov.Type.i8, 4: ov.Type.i4}[bits]
    stored = ov.op.Constant(kind, ov.Shape(whole.shape), whole.flatten().tolist())
    number = ops.convert(stored, "f32")
    if bits == 3:
        zero = ov.op.Constant(kind, ov.Shape([1, 1]), [top])
        number = ops.subtract(number, ops.convert(zero, "f32"))
    return ops.multiply(number, ops.constant(step.astype(np.float32)))


def shrink(model: ov.Model, names: dict[bytes, int], done: list[int]) -> None:
    """Replace the weight of every linear layer. names maps weight to bits."""
    for node in model.get_ordered_ops():
        if node.get_type_name() != "MatMul":
            continue
        source = node.input_value(1).get_node()
        if source.get_type_name() != "Constant":
            continue
        weight = source.data
        bits = names[weight.tobytes()]
        node.input(1).replace_source_output(small_weight(weight, bits).output(0))
        done.append(bits)


def bits_of_weights(model: torch.nn.Module, bits: list[int]) -> dict[bytes, int]:
    """Look up the bits of each linear weight by its content."""
    found = {}
    for name, layer in model.named_modules():
        if isinstance(layer, torch.nn.Linear):
            inside = name.startswith("blocks.")
            use = bits[int(name.split(".")[1])] if inside else EDGE_BITS
            found[layer.weight.detach().numpy().tobytes()] = use
    return found


def size_mb(model: ov.Model) -> float:
    """Add up the memory of all stored numbers."""
    kinds = [n for n in model.get_ordered_ops() if n.get_type_name() == "Constant"]
    return round(sum(node.get_byte_size() for node in kinds) / 1e6, 1)


def build_all(full: torch.nn.Module, core: ov.Core) -> tuple[dict, dict]:
    """Build the full model and all small models. Return them and their sizes."""
    ready, result = {}, {}
    for key, bits in {"full": None, **PLAN}.items():
        model, done = convert(full), []
        if bits:
            shrink(model, bits_of_weights(full, bits), done)
            if len(done) != 16 * 11 + 1:
                raise ValueError(f"{key}: {len(done)} layers were shrunk, not 177")
        ready[key] = core.compile_model(model, "CPU", SETTINGS)
        result[key] = {"real_size_mb": size_mb(model)}
        print(key, result[key], flush=True)
    return ready, result


def check_answers(full: torch.nn.Module, ready: dict) -> None:
    """Compare every OpenVINO model with the PyTorch simulation on real clips."""
    clips = [load_clip(folder) for folder, _ in pick_clips("validation", CLIPS)]
    for key, model in ready.items():
        plain = full if key == "full" else shrink_mixed(full, PLAN[key])[0]
        with torch.inference_mode():
            want = torch.stack([plain(c).softmax(1).mean(0) for c in clips])
        outs = [torch.tensor(model(c.numpy())[0]) for c in clips]
        got = torch.stack([out.softmax(1).mean(0) for out in outs])
        print(key, compare(got, want), flush=True)


def measure(ready: dict) -> dict[str, dict]:
    """Time every model in turns, in milliseconds for one clip (two views)."""
    video = np.random.default_rng(SEED).standard_normal(SHAPE).astype(np.float32)
    times: dict[str, list[float]] = {key: [] for key in ready}
    for turn in range(ROUNDS + 1):
        for key, model in ready.items():
            start = time.perf_counter()
            model(video)
            if turn:  # the first turn is a warm up
                times[key].append(1000 * (time.perf_counter() - start))
    return {
        key: {
            "ms_per_clip_median": round(statistics.median(values), 1),
            "ms_per_clip_lowest": round(min(values), 1),
            "ms_per_clip_highest": round(max(values), 1),
        }
        for key, values in times.items()
    }


def main() -> None:
    """Build all models, then check the answers or measure the time."""
    torch.manual_seed(SEED)
    name = sys.argv[1] if len(sys.argv) > 1 else ""
    full, core = build_model() if name else load_model(), ov.Core()
    ready, result = build_all(full, core)
    if not name:
        check_answers(full, ready)
        return
    for key, values in measure(ready).items():
        result[key] |= values
    group = ready["full"].get_property("DYNAMIC_QUANTIZATION_GROUP_SIZE")
    report = {
        "tool": f"openvino {ov.__version__}",
        "machine": f"{platform.system()} {platform.machine()}",
        "cpu": cpu_name(),
        "capabilities": core.get_property("CPU", "OPTIMIZATION_CAPABILITIES"),
        "activation_group_size": int(group),
        "threads": 1,
        "rounds": ROUNDS,
        "seed": SEED,
        "random_weights_and_clip": True,
        "first_layer_bits": 32,
        "models": result,
    }
    text = json.dumps(report, indent=2)
    (ROOT / f"results/step6_cpu_openvino_{name}.json").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
