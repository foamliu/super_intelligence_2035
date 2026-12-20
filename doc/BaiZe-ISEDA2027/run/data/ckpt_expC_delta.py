#!/usr/bin/env python3
"""Experiment C: checkpoint difference (base vs latest) — per-layer DeltaW/||W||, cosine
similarity, and layer-class profile. Native safetensors streaming (replicates modeldelta core
metrics: layer-wise weight delta norm ratio, cosine similarity). CPU-only.

Usage: ckpt_expC_delta.py <iter_a> <iter_b> [<iter_a2> <iter_b2> ...]
Each pair compared tensor-by-tensor; only Linear weight matrices (2D) are analyzed.
"""
import json, os, sys, time
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np
import safetensors

BASE = "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b"
OUT = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/ckpt_expC_delta"
os.makedirs(OUT, exist_ok=True)

def classify(name):
    n = name.lower()
    if "embed" in n or "lm_head" in n or "tok_emb" in n:
        return "embedding"
    if "in_proj" in n or "out_proj" in n or "x_proj" in n or "conv1d" in n or "a_log" in n or "d_bias" in n or "dt_bias" in n:
        return "mamba"
    if "q_proj" in n or "k_proj" in n or "v_proj" in n or "o_proj" in n:
        return "attention"
    if "up_proj" in n or "down_proj" in n or "gate_proj" in n or "mlp" in n or "fc1" in n or "fc2" in n:
        return "mlp"
    return "other"

def is_linear_matrix(shape, name):
    n = name.lower()
    if n.endswith(".weight") and len(shape) == 2:
        return True
    return False

def compare(iter_a, iter_b):
    outp = f"{OUT}/{iter_a}_to_{iter_b}.json"
    if os.path.exists(outp):
        print(f"[skip] {iter_a}->{iter_b} exists")
        return
    pa = f"{BASE}/hf_iter_{iter_a}/model.safetensors"
    pb = f"{BASE}/hf_iter_{iter_b}/model.safetensors"
    t0 = time.time()
    fa = safetensors.safe_open(pa, framework="pt")
    fb = safetensors.safe_open(pb, framework="pt")
    keys = list(fa.keys())
    rows = []
    for k in keys:
        if k not in fb.keys():
            continue
        sl = fa.get_slice(k)
        shape = sl.get_shape()
        if not is_linear_matrix(shape, k):
            continue
        Wa = sl[:].float().numpy()
        Wb = fb.get_slice(k)[:].float().numpy()
        na = float(np.linalg.norm(Wa))
        nb = float(np.linalg.norm(Wb))
        d = Wb - Wa
        nd = float(np.linalg.norm(d))
        rel = nd / na if na > 0 else float("nan")
        cos = float(np.sum(Wa * Wb) / (na * nb)) if (na > 0 and nb > 0) else float("nan")
        # spectral norm (top singular value) of delta via 3-step power iteration (cheap)
        try:
            v = np.random.randn(d.shape[1]).astype(np.float32)
            for _ in range(3):
                u = d @ v
                u /= (np.linalg.norm(u) + 1e-30)
                v = d.T @ u
                v /= (np.linalg.norm(v) + 1e-30)
            stop = float(np.sqrt(v @ (d.T @ (d @ v))))
            sfrac = stop / nd if nd > 0 else float("nan")
        except Exception:
            sfrac = float("nan")
        rows.append({"name": k, "class": classify(k), "shape": list(shape),
                     "||W_a||": round(na, 4), "||W_b||": round(nb, 4),
                     "rel_delta": round(rel, 6), "cosine": round(cos, 6),
                     "svd_top1_frac": round(sfrac, 4)})
    # layer-index order
    def layer_idx(name):
        import re
        m = re.search(r"layers\.(\d+)", name)
        return int(m.group(1)) if m else -1
    rows.sort(key=lambda r: layer_idx(r["name"]))
    # aggregate by class
    agg = {}
    for cls in ["mamba", "attention", "mlp", "embedding"]:
        sub = [r for r in rows if r["class"] == cls]
        if sub:
            agg[cls] = {
                "n": len(sub),
                "rel_delta_mean": round(float(np.mean([r["rel_delta"] for r in sub])), 6),
                "rel_delta_max": round(float(np.max([r["rel_delta"] for r in sub])), 6),
                "cosine_mean": round(float(np.mean([r["cosine"] for r in sub])), 6),
            }
    # diagnostic label (modeldelta-style, on overall mean rel_delta)
    rels = [r["rel_delta"] for r in rows]
    mean_rel = float(np.mean(rels))
    if mean_rel < 0.015:
        label = "SURGICAL"
    elif mean_rel < 0.05:
        label = "STANDARD"
    elif mean_rel < 0.12:
        label = "HEAVY"
    else:
        label = "EXTREME"
    summary = {
        "iter_a": iter_a, "iter_b": iter_b, "n_linear": len(rows),
        "wall_seconds": round(time.time()-t0, 1),
        "mean_rel_delta": round(mean_rel, 6),
        "max_rel_delta": round(float(np.max(rels)), 6),
        "mean_cosine": round(float(np.mean([r["cosine"] for r in rows])), 6),
        "diagnostic_label": label,
        "by_class": agg,
    }
    with open(outp, "w") as fp:
        json.dump({"summary": summary, "layers": rows}, fp, indent=1)
    print(f"[done] {iter_a}->{iter_b}: mean_rel_delta={summary['mean_rel_delta']:.5f} "
          f"mean_cosine={summary['mean_cosine']:.5f} label={label} "
          f"by_class={ {k:v['rel_delta_mean'] for k,v in agg.items()} } wall={summary['wall_seconds']}s")

if __name__ == "__main__":
    args = sys.argv[1:]
    for i in range(0, len(args)-1, 2):
        try:
            compare(args[i], args[i+1])
        except Exception as e:
            print(f"[ERROR] {args[i]}->{args[i+1]}: {type(e).__name__}: {e}")
