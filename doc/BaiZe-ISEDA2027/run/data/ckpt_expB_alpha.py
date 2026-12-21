#!/usr/bin/env python3
"""Experiment B: WeightWatcher alpha power-law spectrum on Baize-2B HF checkpoints (CPU).

Faithfully uses the real weightwatcher package (v0.7.7) on the folder containing
model.safetensors. Computes per-Linear-layer alpha / alpha_weighted / D / num_evals / num_spikes.

Usage: ckpt_expB_alpha.py <iter1> [<iter2> ...]
Resumable: skips checkpoints already written to the output dir.
"""
import json, os, sys, time
os.environ["CUDA_VISIBLE_DEVICES"] = ""
import numpy as np

BASE = "/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b"
OUT = "/nas_train/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/data/ckpt_expB_alpha"
os.makedirs(OUT, exist_ok=True)

# layer classification (same as expA)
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

def run_one(iter_id):
    outp = f"{OUT}/{iter_id}.json"
    if os.path.exists(outp):
        print(f"[skip] {iter_id} exists")
        return
    folder = f"{BASE}/hf_iter_{iter_id}"
    t0 = time.time()
    import weightwatcher as ww
    watcher = ww.WeightWatcher()
    details = watcher.analyze(model=folder, min_evals=50, max_evals=15000,
                              max_N=50000, svd_method="fast",
                              plot=False, randomize=False, mp_fit=False)
    # details is a pandas DataFrame with columns: layer_id, name, N, M, alpha, alpha_weighted, D, ...
    df = details
    rows = []
    for _, r in df.iterrows():
        name = str(r.get("name", ""))
        rows.append({
            "layer_id": int(r.get("layer_id", -1)),
            "name": name,
            "class": classify(name),
            "N": int(r.get("N", -1)) if r.get("N") is not None and not np.isnan(r.get("N", 0)) else None,
            "M": int(r.get("M", -1)) if r.get("M") is not None and not np.isnan(r.get("M", 0)) else None,
            "alpha": float(r.get("alpha", np.nan)) if r.get("alpha") is not None else None,
            "alpha_weighted": float(r.get("alpha_weighted", np.nan)) if r.get("alpha_weighted") is not None else None,
            "D": float(r.get("D", np.nan)) if r.get("D") is not None else None,
            "num_evals": int(r.get("num_evals", -1)) if r.get("num_evals") is not None else None,
            "num_spikes": int(r.get("num_spikes", -1)) if r.get("num_spikes") is not None else None,
            "log_spectral_norm": float(r.get("log_spectral_norm", np.nan)) if r.get("log_spectral_norm") is not None else None,
            "svd_max": float(r.get("svd_max", np.nan)) if r.get("svd_max") is not None else None,
        })
    # summary stats
    alphas = [r["alpha"] for r in rows if r["alpha"] is not None and not np.isnan(r["alpha"])]
    summary = {
        "iter_id": iter_id, "n_layers": len(rows), "wall_seconds": round(time.time()-t0, 1),
        "alpha_mean": float(np.mean(alphas)) if alphas else None,
        "alpha_std": float(np.std(alphas)) if alphas else None,
        "n_alpha_lt2": sum(1 for a in alphas if a < 2),
        "n_alpha_2_6": sum(1 for a in alphas if 2 <= a < 6),
        "n_alpha_gt6": sum(1 for a in alphas if a >= 6),
    }
    with open(outp, "w") as fp:
        json.dump({"summary": summary, "layers": rows}, fp, indent=1)
    print(f"[done] {iter_id}: n={len(rows)} alpha_mean={summary['alpha_mean']:.3f} "
          f"(<2:{summary['n_alpha_lt2']} 2-6:{summary['n_alpha_2_6']} >6:{summary['n_alpha_gt6']}) "
          f"wall={summary['wall_seconds']}s")

if __name__ == "__main__":
    for it in sys.argv[1:]:
        try:
            run_one(it)
        except Exception as e:
            print(f"[ERROR] {it}: {type(e).__name__}: {e}")
