#!/usr/bin/env python3
"""Experiment A: Baize-2B HF SafeTensors header-only structure inspection (CPU, no GPU).

Reads only the safetensors header (tensor names/shapes/dtypes, no weight data),
classifies layers (mamba/attention/mlp/norm/embedding/other), computes param counts.
Equivalent to `ckptkit info/stats` (header-only manifest) but uses the already-installed
safetensors lib, so no new package is needed.
"""
import json, sys, time, math
from collections import defaultdict
import safetensors

BASE = "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b"

def classify(name):
    n = name.lower()
    if "embed" in n or "word_embedding" in n or n.endswith("embedding.weight") or "tok_emb" in n:
        return "embedding"
    if "norm" in n or "layernorm" in n or "rmsnorm" in n or "ln_" in n or "final_norm" in n or "norm.weight" in n:
        return "norm"
    if "conv1d" in n:
        return "mamba"  # mamba2 conv1d
    if "in_proj" in n or "out_proj" in n or "x_proj" in n or "dt_proj" in n or "a_log" in n or "d_bias" in n or "dt_bias" in n:
        return "mamba"
    if "q_proj" in n or "k_proj" in n or "v_proj" in n or "o_proj" in n:
        return "attention"
    if "up_proj" in n or "down_proj" in n or "gate_proj" in n or "mlp" in n or "fc1" in n or "fc2" in n or "gate" in n:
        return "mlp"
    if "lm_head" in n or "output" in n or "head" in n:
        return "lm_head"
    return "other"

def inspect(path):
    t0 = time.time()
    with safetensors.safe_open(path, framework="numpy") as f:
        keys = list(f.keys())
    n_tensors = len(keys)
    dtype_params = defaultdict(int)
    layer_params = defaultdict(int)
    layer_tensors = defaultdict(int)
    dtype_tensors = defaultdict(int)
    total = 0
    rows = []
    for k in keys:
        with safetensors.safe_open(path, framework="numpy") as f:
            sl = f.get_slice(k)
            shape = sl.get_shape()
            dt = str(sl.get_dtype())
        n = 1
        for d in shape:
            n *= d
        total += n
        cls = classify(k)
        dtype_params[dt] += n
        dtype_tensors[dt] += 1
        layer_params[cls] += n
        layer_tensors[cls] += 1
        rows.append({"name": k, "shape": list(shape), "dtype": dt, "n_params": n, "class": cls})
    dt_el = time.time() - t0
    return {
        "path": path,
        "n_tensors": n_tensors,
        "total_params": total,
        "total_params_B": round(total / 1e9, 4),
        "dtype_params": dict(dtype_params),
        "dtype_tensors": dict(dtype_tensors),
        "layer_class_params": dict(layer_params),
        "layer_class_tensors": dict(layer_tensors),
        "read_seconds": round(dt_el, 3),
        "tensors": rows,
    }

if __name__ == "__main__":
    iters = sys.argv[1:] or ["540000", "2000"]
    out = {}
    for it in iters:
        p = f"{BASE}/hf_iter_{it}/model.safetensors"
        r = inspect(p)
        out[f"hf_iter_{it}"] = r
        print(f"=== hf_iter_{it}: {r['total_params_B']} B params, {r['n_tensors']} tensors, read {r['read_seconds']}s")
        print("  class params:", {k: round(v/1e6,1) for k, v in r["layer_class_params"].items()})
        print("  class tensors:", r["layer_class_tensors"])
        print("  dtype params:", {k: round(v/1e6,1) for k, v in r["dtype_params"].items()})
    outp = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/ckpt_expA_structure.json"
    with open(outp, "w") as fp:
        json.dump(out, fp, indent=2)
    print(f"wrote {outp}")
