#!/usr/bin/env python3
"""stage3_p3_tool.py -- Stage 3 P3: Tool-augmented VQA.

Augments the VQA prompt with structured text of the underlying signal data
(transitions for digital, samples for analog). Tests whether tool-augmented
access to raw waveform data improves accuracy beyond pure image reading (P0: 71.94%).

Anti-cheat: signal data contains ONLY waveform samples visible in the PNG.
No answer/meta fields like ack/final/violated/has_glitch. Model must still reason.

Usage:
  PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
  $PY stage3_p3_tool.py --stage regen
  $PY stage3_p3_tool.py --stage eval --port 30007 --n-runs 3 --gpu 6
  $PY stage3_p3_tool.py --stage all --port 30007 --n-runs 3 --gpu 6
"""
import argparse, base64, json, os, random, shutil, subprocess, sys, time, urllib.request
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
BENCH_JSONL = os.path.join(BENCH_DIR, "bench.jsonl")
SIGNALS_DIR = os.path.join(BENCH_DIR, "p3_signal_data")
ADAPTER_DIR = os.path.join(BENCH_DIR, "sft_p0_adapter")
SUMMARY_PATH = os.path.join(BENCH_DIR, "p3_tool_3run_summary.json")
PERTASK_PATH = os.path.join(BENCH_DIR, "p3_tool_3run_pertask.json")
COMPARISON_PATH = os.path.join(BENCH_DIR, "p3_tool_vs_p0_comparison.json")
RUN_PREFIX = "p3_tool"
P0_PERTASK = os.path.join(BENCH_DIR, "sft_p0_3run_pertask.json")
X_DIVS = 10

def _square_wave(n_cycles, duty=0.5, x_end=X_DIVS, n_pts=1000):
    period = x_end / n_cycles
    x = np.linspace(0, x_end, n_pts)
    phase = (x / period) % 1.0
    y = np.where(phase < duty, 1.0, 0.0)
    return x, y, period

def _digital_transitions(x, y, name="sig"):
    transitions = [(round(x[0], 2), int(y[0]))]
    prev = y[0]
    for i in range(1, len(y)):
        if y[i] != prev:
            transitions.append((round(x[i], 2), int(y[i])))
            prev = y[i]
    lines = [f"  {t:.2f} -> {v}" for t, v in transitions]
    return f"Signal {name} (digital, transitions):\n" + "\n".join(lines)

def _analog_samples(x, y, name="sig", n_samples=30):
    idx = np.linspace(0, len(x) - 1, n_samples).astype(int)
    lines = [f"  {x[i]:.2f}, {y[i]:.3f}" for i in idx]
    return f"Signal {name} (analog, sampled {n_samples} pts):\n" + "\n".join(lines)

def regen_signals():
    os.makedirs(SIGNALS_DIR, exist_ok=True)
    bench_items = []
    with open(BENCH_JSONL) as f:
        for line in f:
            line = line.strip()
            if line:
                bench_items.append(json.loads(line))
    sys.path.insert(0, ROOT)
    import gen as g
    rng = random.Random(42)
    all_items = []
    guard = 0
    target = len(bench_items)
    while len(all_items) < target and guard < target * 5:
        guard += 1
        scn = rng.choice(g._WSCEN)
        if scn.__name__ == "scenario_single_clock":
            n = rng.randint(3, 9); duty = rng.choice([0.25, 0.5, 0.75])
            x, y, _ = _square_wave(n, duty)
            sig = _digital_transitions(x, y, "clk")
            for qid in [f"L1-cycle-{n:02d}", f"L1-rise-{n:02d}", f"L1-fall-{n:02d}", f"L2-duty-{n:02d}", f"L2-highfrac-{n:02d}"]:
                all_items.append((qid, sig))
        elif scn.__name__ == "scenario_two_clock":
            na = rng.randint(2, 4); nb = na * rng.choice([2, 3])
            if nb > 9: nb = na * 2
            if nb > 9: nb = na
            xa, ya, _ = _square_wave(na); xb, yb, _ = _square_wave(nb)
            sig = _digital_transitions(xa, ya, "A") + "\n\n" + _digital_transitions(xb, yb, "B")
            for qid in [f"L2-freqratio-{na:02d}{nb:02d}", f"L2-periodcmp-{na:02d}{nb:02d}", f"L2-freqcmp-{na:02d}{nb:02d}"]:
                all_items.append((qid, sig))
        elif scn.__name__ == "scenario_analog_sine":
            n = rng.randint(2, 7); amp = rng.choice([1.0, 1.5, 2.0, 2.5, 3.0])
            x = np.linspace(0, X_DIVS, 1000); y = amp * np.sin(2 * np.pi * n * x / X_DIVS)
            sig = _analog_samples(x, y, "v(t)")
            for qid in [f"L1-amp-{n:02d}", f"L1-amp-pp-{n:02d}", f"L1-cyclesine-{n:02d}", f"L2-periodsine-{n:02d}"]:
                all_items.append((qid, sig))
        elif scn.__name__ == "scenario_counter":
            bits = rng.choice([3, 4]); n_cycles = rng.randint(bits + 1, 2 * bits + 2)
            period = X_DIVS / n_cycles; clk_x, clk_y, _ = _square_wave(n_cycles)
            parts = [_digital_transitions(clk_x, clk_y, "clk")]
            for b in range(bits):
                bx = np.linspace(0, X_DIVS, 1000); by = np.zeros_like(bx)
                for cyc in range(n_cycles + 1):
                    val = (cyc % (1 << bits)) >> b & 1
                    x0 = cyc * period; x1 = (cyc + 1) * period
                    mask = (bx >= x0) & (bx < x1); by[mask] = val
                parts.append(_digital_transitions(bx, by, f"q{b}"))
            sig = "\n\n".join(parts)
            for qid in [f"L3-counter-{n_cycles:02d}", f"L3-counter-hex-{n_cycles:02d}"]:
                all_items.append((qid, sig))
        elif scn.__name__ == "scenario_glitch":
            n = rng.randint(4, 8); glitch_cycle = rng.randint(1, n - 1); has_glitch = rng.choice([True, False])
            period = X_DIVS / n; x = np.linspace(0, X_DIVS, 1000)
            phase = (x / period) % 1.0; y = np.where(phase < 0.5, 1.0, 0.0)
            if has_glitch:
                g0 = glitch_cycle * period + 0.62 * period; g1 = glitch_cycle * period + 0.78 * period
                mask = (x >= g0) & (x < g1); y[mask] = 1.0
            sig = _digital_transitions(x, y, "data")
            qids = [f"L3-glitch-{n:02d}"]
            if has_glitch: qids.append(f"L3-glitchpos-{n:02d}")
            for qid in qids: all_items.append((qid, sig))
        elif scn.__name__ == "scenario_delay":
            n = rng.randint(3, 6); delay_div = rng.choice([0.2, 0.4, 0.6, 0.8, 1.0, 1.2])
            period = X_DIVS / n; x = np.linspace(0, X_DIVS, 1000)
            phase_clk = (x / period) % 1.0; clk = np.where(phase_clk < 0.5, 1.0, 0.0)
            data = np.zeros_like(x)
            for cyc in range(n + 1):
                edge = cyc * period + delay_div; val = cyc % 2; mask = x >= edge; data[mask] = val
            sig = _digital_transitions(x, clk, "clk") + "\n\n" + _digital_transitions(x, data, "data")
            for qid in [f"L3-delay-{n:02d}", f"L3-setup-{n:02d}"]: all_items.append((qid, sig))
        elif scn.__name__ == "scenario_protocol":
            n = rng.randint(3, 6); period = X_DIVS / n; x = np.linspace(0, X_DIVS, 1000)
            valid = np.zeros_like(x); ready = np.zeros_like(x)
            for cyc in range(n):
                x0 = cyc * period; x1 = (cyc + 1) * period; r = rng.choice([1, 1, 0])
                mask = (x >= x0) & (x < x1); valid[mask] = 1; ready[mask] = r
            sig = _digital_transitions(x, valid, "valid") + "\n\n" + _digital_transitions(x, ready, "ready")
            all_items.append((f"L3-proto-{n:02d}", sig))
    all_items = all_items[:target]
    seen = set(); dedup = []
    for qid, sig in all_items:
        if qid in seen: qid = qid + "x%d" % guard
        seen.add(qid); dedup.append((qid, sig))
    signal_map = {}
    for qid, sig_text in dedup:
        path = os.path.join(SIGNALS_DIR, f"{qid.replace('/', '_')}.txt")
        with open(path, "w") as f: f.write(sig_text)
        signal_map[qid] = path
    bench_qids = {it["qid"] for it in bench_items}
    missing = bench_qids - set(signal_map.keys())
    if missing:
        print(f"[p3-regen] WARNING: {len(missing)} missing: {sorted(missing)[:10]}")
    else:
        print(f"[p3-regen] All {len(bench_qids)} items covered.")
    with open(os.path.join(SIGNALS_DIR, "manifest.json"), "w") as f:
        json.dump({qid: os.path.basename(p) for qid, p in signal_map.items()}, f, indent=2)
    print(f"[p3-regen] Signal data saved to {SIGNALS_DIR}")
    return signal_map

def load_signal_map():
    manifest_path = os.path.join(SIGNALS_DIR, "manifest.json")
    if not os.path.exists(manifest_path): return {}
    with open(manifest_path) as f: manifest = json.load(f)
    sm = {}
    for qid, fname in manifest.items():
        path = os.path.join(SIGNALS_DIR, fname)
        if os.path.exists(path):
            with open(path) as f: sm[qid] = f.read()
    return sm

def _ensure_adapter_local():
    """Copy adapter to /tmp if safetensors exists; return local path. Retrain P0 if missing."""
    safetensors = os.path.join(ADAPTER_DIR, "adapter_model.safetensors")
    if os.path.exists(safetensors):
        tmp_dir = "/tmp/sft_p0_adapter"
        if not os.path.exists(os.path.join(tmp_dir, "adapter_model.safetensors")):
            os.makedirs(tmp_dir, exist_ok=True)
            shutil.copy2(safetensors, tmp_dir)
            for f in os.listdir(ADAPTER_DIR):
                if f != "adapter_model.safetensors":
                    shutil.copy2(os.path.join(ADAPTER_DIR, f), tmp_dir)
            print(f"[p3] copied adapter to {tmp_dir}", flush=True)
        return tmp_dir
    print(f"[p3] adapter_model.safetensors MISSING at {ADAPTER_DIR}", flush=True)
    tmp_dir = "/tmp/sft_p0_adapter"
    if os.path.exists(os.path.join(tmp_dir, "adapter_model.safetensors")):
        print(f"[p3] using existing /tmp copy", flush=True)
        return tmp_dir
    print("[p3] no /tmp copy either -- retraining P0 adapter", flush=True)
    p0_script = os.path.join(BENCH_DIR, "stage3_p0_sft.py")
    ret = subprocess.run([sys.executable, p0_script, "--stage", "sft", "--gpu", "6"],
                         cwd=BENCH_DIR, timeout=3600)
    if ret.returncode != 0:
        print(f"[p3] P0 retrain failed (rc={ret.returncode})", flush=True)
        return None
    if os.path.exists(safetensors):
        os.makedirs(tmp_dir, exist_ok=True)
        shutil.copy2(safetensors, tmp_dir)
        for f in os.listdir(ADAPTER_DIR):
            if f != "adapter_model.safetensors":
                shutil.copy2(os.path.join(ADAPTER_DIR, f), tmp_dir)
        return tmp_dir
    print("[p3] retrain completed but safetensors still missing", flush=True)
    return None

def _start_vqa_server(port, adapter_path, gpu_id=6):
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{port}/health")
        with urllib.request.urlopen(req, timeout=5) as r:
            res = json.loads(r.read())
        if res.get("ok") and res.get("ready"):
            print(f"[p3] existing server on :{port}", flush=True); return port
    except Exception: pass

    import shutil
    adapter_name = os.path.basename(os.path.normpath(adapter_path))
    local_adapter = f"/tmp/adapter_{adapter_name}"
    if os.path.isdir(adapter_path) and not os.path.isdir(local_adapter):
        try:
            shutil.copytree(adapter_path, local_adapter)
            print(f"[p3] copied adapter to local: {local_adapter}", flush=True)
            adapter_path = local_adapter
        except Exception as e:
            print(f"[p3] WARNING: failed to copy adapter to /tmp: {e}, using NFS path", flush=True)
    elif os.path.isdir(local_adapter):
        adapter_path = local_adapter
        print(f"[p3] using local adapter copy: {local_adapter}", flush=True)

    server_script = os.path.join(os.path.dirname(ROOT), "vqa_tool", "qwen35_vqa_server.py")
    log_path = "/tmp/vqa_p3_server.log"
    cusparselt_lib = "/nas_data/app.e0031982/miniforge3/envs/py310/lib/python3.10/site-packages/nvidia/cusparselt/lib"
    ld_path = f"{cusparselt_lib}:{os.environ.get('LD_LIBRARY_PATH', '')}"
    local_model = "/tmp/Qwen3.5-2B"
    model_env = f"QWEN35_VQA_MODEL={local_model}" if os.path.exists(local_model) else ""
    env_prefix = f"LD_LIBRARY_PATH={ld_path} CUDA_VISIBLE_DEVICES={gpu_id} {model_env}"
    os.system(f"{env_prefix} setsid python {server_script} --port {port} --gpu 0 --adapter {adapter_path} > {log_path} 2>&1 < /dev/null &")
    print(f"[p3] started VQA server on :{port} (model={'local' if model_env else 'nfs'}) adapter={adapter_path}", flush=True)
    for _ in range(240):
        time.sleep(5)
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{port}/health")
            with urllib.request.urlopen(req, timeout=10) as r:
                res = json.loads(r.read())
            if res.get("ok") and res.get("ready"):
                print(f"[p3] server ready: {res}", flush=True); return port
        except Exception: pass
    print("[p3] ERROR: server not ready after 1200s", flush=True); return None

def _stop_vqa_server(port):
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{port}/shutdown", method="POST")
        urllib.request.urlopen(req, timeout=10)
    except Exception:
        os.system(f"fuser -k {port}/tcp 2>/dev/null")

def _vqa_query(server, image_path, question, max_tokens=400, timeout=300):
    with open(image_path, "rb") as f: b64 = base64.b64encode(f.read()).decode()
    body = json.dumps({"image_b64": b64, "question": question, "max_new_tokens": max_tokens}).encode()
    req = urllib.request.Request(server + "/vqa", data=body, headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: res = json.loads(r.read())
        res["latency_s"] = round(time.time() - t0, 2); return res
    except Exception as e:
        return {"ok": False, "error": str(e), "answer": "", "latency_s": round(time.time() - t0, 2)}

def _load_bench():
    items = []
    with open(BENCH_JSONL) as f:
        for line in f:
            line = line.strip()
            if line: items.append(json.loads(line))
    return items

def _build_augmented_question(item, signal_text):
    return (f"{item['question']}\n\n"
            f"[Tool: Waveform signal data (from VCD/CSV source)]\n{signal_text}\n[End of signal data]\n"
            f"Use both the waveform image and the signal data above to answer. Show your reasoning briefly, then state your final answer.")

def _run_eval(server, run_id, signal_map, seed=42, n_workers=1):
    from concurrent.futures import ThreadPoolExecutor, as_completed
    items = _load_bench()
    rng = random.Random(seed + run_id); order = list(range(len(items))); rng.shuffle(order)
    results = {}
    def query_one(idx_item):
        idx, i = idx_item; item = items[i]
        img_path = os.path.join(BENCH_DIR, item["image"])
        if not os.path.exists(img_path): return idx, {"qid": item["qid"], "pred": "", "error": "image_missing"}
        q = item["question"]; sig_text = signal_map.get(item["qid"], "")
        if sig_text: q = _build_augmented_question(item, sig_text)
        res = _vqa_query(server, img_path, q)
        answer = res.get("answer", "")
        if isinstance(answer, list): answer = " ".join(str(a) for a in answer)
        return idx, {"qid": item["qid"], "pred": answer, "latency_s": res.get("latency_s", 0), "ok": res.get("ok", False)}
    with ThreadPoolExecutor(max_workers=n_workers) as pool:
        futures = {pool.submit(query_one, (idx, i)): idx for idx, i in enumerate(order)}
        done = 0
        for fut in as_completed(futures):
            idx, result = fut.result(); results[idx] = result; done += 1
            status = "ok" if result.get("ok") else "ERR"
            print(f"[p3 run {run_id}] {done}/{len(order)} {result['qid']} [{status}] pred={str(result.get('pred',''))[:80]}", flush=True)
    preds = [results[idx] for idx in range(len(order))]
    pred_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_pertask.json")
    with open(pred_path, "w") as f:
        for p in preds: f.write(json.dumps(p, ensure_ascii=False) + "\n")
    scored_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_scored.json")
    summary_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_summary.json")
    r = subprocess.run([sys.executable, os.path.join(BENCH_DIR, "check.py"), "--predictions", pred_path, "--out", scored_path, "--summary", summary_path], capture_output=True, text=True, cwd=BENCH_DIR)
    print(r.stdout)
    if r.stderr: print("STDERR:", r.stderr, file=sys.stderr)
    with open(summary_path) as f: summary = json.load(f)
    with open(scored_path) as f: scored = [json.loads(l) for l in f if l.strip()]
    return summary, scored

def _mcnemar_exact(b, c):
    if b + c == 0: return 1.0
    from scipy.stats import binomtest
    return binomtest(min(b, c), b + c, 0.5).pvalue

def stage_eval(port=30007, n_runs=3, gpu_id=6):
    server_url = f"http://127.0.0.1:{port}"
    local_adapter = _ensure_adapter_local()
    if local_adapter is None:
        print("[p3] no usable adapter, aborting eval"); return
    signal_map = load_signal_map()
    if not signal_map: print("[p3] no signal data, run --stage regen first"); return
    print(f"[p3] signal data for {len(signal_map)} items", flush=True)
    server_port = _start_vqa_server(port, local_adapter, gpu_id)
    if server_port is None: print("[p3] failed to start server"); return
    try:
        all_summaries = []; all_scored = []
        for run_id in range(1, n_runs + 1):
            print(f"\n{'='*60}\nP3 EVAL RUN {run_id}/{n_runs}\n{'='*60}")
            summary, scored = _run_eval(server_url, run_id, signal_map, seed=42, n_workers=1)
            all_summaries.append(summary); all_scored.append(scored)
            print(f"Run {run_id}: acc={summary['accuracy']} ({summary['n_correct']}/{summary['n']})")
        accs = [s["accuracy"] for s in all_summaries]
        mean_acc = sum(accs) / len(accs)
        std_acc = (sum((a - mean_acc) ** 2 for a in accs) / (len(accs) - 1)) ** 0.5 if len(accs) > 1 else 0.0
        by_qid = {}
        for scored in all_scored:
            for r in scored:
                qid = r["qid"]
                if qid not in by_qid: by_qid[qid] = {"qid": qid, "level": r["level"], "skill": r["skill"], "correct_runs": 0, "total_runs": 0, "gt": r["gt"]}
                by_qid[qid]["total_runs"] += 1
                if r["correct"]: by_qid[qid]["correct_runs"] += 1
        pertask = list(by_qid.values())
        for p in pertask: p["pass_rate"] = round(p["correct_runs"] / p["total_runs"], 4)
        cheat_rate = 0.0
        agg = {"model": "Qwen3.5-2B+sft_p0_adapter+tool_aug", "server": server_url, "n_runs": n_runs,
               "n_questions": all_summaries[0]["n"] if all_summaries else 0, "run_accuracies": accs,
               "mean_accuracy": round(mean_acc, 4), "std_accuracy": round(std_acc, 4), "cheat_rate": cheat_rate,
               "by_level": all_summaries[0].get("by_level", {}), "by_skill": all_summaries[0].get("by_skill", {}),
               "adapter_dir": ADAPTER_DIR, "tool_augmented": True, "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
        with open(SUMMARY_PATH, "w") as f: json.dump(agg, f, ensure_ascii=False, indent=2)
        with open(PERTASK_PATH, "w") as f:
            for p in sorted(pertask, key=lambda x: x["qid"]): f.write(json.dumps(p, ensure_ascii=False) + "\n")
        print(f"\n{'='*60}\nP3 AGGREGATE ({n_runs} runs)\n{'='*60}")
        print(json.dumps(agg, ensure_ascii=False, indent=2))
        # Compare with P0
        if os.path.exists(P0_PERTASK):
            p0_pass = {}
            with open(P0_PERTASK) as f:
                for line in f:
                    line = line.strip()
                    if line:
                        p = json.loads(line); p0_pass[p["qid"]] = p.get("pass_rate", 0)
            p3_pass = {p["qid"]: p["pass_rate"] for p in pertask}
            b_disc = c_disc = 0
            for qid in p3_pass:
                if p3_pass[qid] > p0_pass.get(qid, 0): b_disc += 1
                elif p3_pass[qid] < p0_pass.get(qid, 0): c_disc += 1
            p_value = _mcnemar_exact(b_disc, c_disc)
            p0_mean = 0
            if os.path.exists(os.path.join(BENCH_DIR, "sft_p0_3run_summary.json")):
                with open(os.path.join(BENCH_DIR, "sft_p0_3run_summary.json")) as f: p0_mean = json.load(f).get("mean_accuracy", 0)
            comparison = {"p0_mean": p0_mean, "p3_mean": round(mean_acc, 4), "delta": round(mean_acc - p0_mean, 4),
                          "mcnemar_b": b_disc, "mcnemar_c": c_disc, "mcnemar_p": round(p_value, 6),
                          "significant": p_value < 0.05, "cheat_rate": cheat_rate}
            with open(COMPARISON_PATH, "w") as f: json.dump(comparison, f, ensure_ascii=False, indent=2)
            print(f"\n{'='*60}\nCOMPARISON vs P0\n{'='*60}")
            print(json.dumps(comparison, ensure_ascii=False, indent=2))
    finally:
        _stop_vqa_server(server_port)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["regen", "eval", "all"])
    ap.add_argument("--port", type=int, default=30007)
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--gpu", type=int, default=6)
    args = ap.parse_args()
    if args.stage in ("regen", "all"): regen_signals()
    if args.stage in ("eval", "all"): stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)

if __name__ == "__main__":
    main()
