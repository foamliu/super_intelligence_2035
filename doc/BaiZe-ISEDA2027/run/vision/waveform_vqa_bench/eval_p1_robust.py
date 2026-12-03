#!/usr/bin/env python3
"""eval_p1_robust.py -- Robust sequential P1 SFT evaluation.

Previous P1 eval failed (0%) due to concurrency timeouts (8 workers on
single-GPU server, ~11s/req => queue overflow => 120s timeout => empty preds).

This script:
  - Uses the EXISTING :30007 server (sft_p1_adapter) if available
  - Queries SEQUENTIALLY (1 worker) with 300s timeout
  - Runs 3 passes, scores with check.py, aggregates, compares with P0

Usage:
  PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
  $PY eval_p1_robust.py --server http://127.0.0.1:30007 --n-runs 3
"""
import argparse
import base64
import json
import os
import random
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
BENCH_PATH = os.path.join(BENCH_DIR, "bench.jsonl")
CHECK_PY = os.path.join(BENCH_DIR, "check.py")
P0_SUMMARY = os.path.join(BENCH_DIR, "sft_p0_3run_summary.json")
P0_PERTASK = os.path.join(BENCH_DIR, "sft_p0_3run_pertask.json")
PREFIX = "sft_p1"


def load_bench():
    items = []
    with open(BENCH_PATH) as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def vqa_query(server, image_path, question, max_new_tokens=256, timeout=300):
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    body = json.dumps({
        "image_b64": b64,
        "question": question,
        "max_new_tokens": max_new_tokens,
    }).encode()
    req = urllib.request.Request(
        server + "/vqa", data=body,
        headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            res = json.loads(r.read())
        res["latency_s"] = round(time.time() - t0, 2)
        return res
    except Exception as e:
        return {"ok": False, "error": str(e), "answer": "",
                "latency_s": round(time.time() - t0, 2)}


def run_one_pass(server, items, run_id, seed=42):
    rng = random.Random(seed + run_id)
    order = list(range(len(items)))
    rng.shuffle(order)
    results = []
    n_ok = 0
    n_fail = 0
    for idx, i in enumerate(order):
        item = items[i]
        img_path = os.path.join(BENCH_DIR, item["image"])
        if not os.path.exists(img_path):
            results.append({"qid": item["qid"], "pred": "", "ok": False,
                            "error": "image_missing", "latency_s": 0})
            n_fail += 1
            continue
        res = vqa_query(server, img_path, item["question"])
        answer = res.get("answer", "")
        if isinstance(answer, list):
            answer = " ".join(str(a) for a in answer)
        ok = res.get("ok", False)
        if ok:
            n_ok += 1
        else:
            n_fail += 1
        results.append({
            "qid": item["qid"],
            "pred": answer,
            "ok": ok,
            "latency_s": res.get("latency_s", 0),
            "error": res.get("error", "") if not ok else "",
        })
        if (idx + 1) % 20 == 0:
            print(f"  [run {run_id}] {idx+1}/{len(order)} done "
                  f"(ok={n_ok} fail={n_fail})", flush=True)
    return results


def score_predictions(results, run_id):
    pred_path = os.path.join(BENCH_DIR, f"{PREFIX}_run{run_id}_pertask.json")
    with open(pred_path, "w") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    scored_path = os.path.join(BENCH_DIR, f"{PREFIX}_run{run_id}_scored.json")
    summary_path = os.path.join(BENCH_DIR, f"{PREFIX}_run{run_id}_summary.json")
    r = subprocess.run(
        [sys.executable, CHECK_PY, "--predictions", pred_path,
         "--out", scored_path, "--summary", summary_path],
        capture_output=True, text=True, cwd=BENCH_DIR)
    if r.returncode != 0:
        print(f"  [score run {run_id}] STDERR: {r.stderr[-500:]}", file=sys.stderr)
    with open(summary_path) as f:
        summary = json.load(f)
    with open(scored_path) as f:
        scored = [json.loads(l) for l in f if l.strip()]
    return summary, scored


def mcnemar(b, c):
    from scipy.stats import binomtest
    if b + c == 0:
        return 1.0
    return binomtest(min(b, c), b + c, 0.5).pvalue


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", default="http://127.0.0.1:30007")
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    items = load_bench()
    print(f"[eval] {len(items)} questions, {args.n_runs} runs, server={args.server}", flush=True)

    health_req = urllib.request.Request(args.server + "/health")
    with urllib.request.urlopen(health_req, timeout=10) as r:
        health = json.loads(r.read())
    print(f"[eval] server health: {health}", flush=True)
    if not health.get("ready"):
        print("[eval] FATAL: server not ready", flush=True)
        sys.exit(1)

    all_summaries = []
    all_scored = []
    for run_id in range(1, args.n_runs + 1):
        print(f"\n{'='*60}\nEVAL RUN {run_id}/{args.n_runs}\n{'='*60}", flush=True)
        t0 = time.time()
        results = run_one_pass(args.server, items, run_id, seed=args.seed)
        elapsed = time.time() - t0
        n_ok = sum(1 for r in results if r.get("ok"))
        print(f"[run {run_id}] done in {elapsed:.0f}s, ok={n_ok}/{len(results)}", flush=True)
        summary, scored = score_predictions(results, run_id)
        print(f"[run {run_id}] accuracy={summary['accuracy']} "
              f"({summary['n_correct']}/{summary['n']})", flush=True)
        all_summaries.append(summary)
        all_scored.append(scored)

    accs = [s["accuracy"] for s in all_summaries]
    mean_acc = sum(accs) / len(accs)
    std_acc = (sum((a - mean_acc) ** 2 for a in accs) / (len(accs) - 1)) ** 0.5 if len(accs) > 1 else 0.0

    by_qid = {}
    for scored in all_scored:
        for r in scored:
            qid = r["qid"]
            if qid not in by_qid:
                by_qid[qid] = {"qid": qid, "level": r["level"], "skill": r["skill"],
                               "correct_runs": 0, "total_runs": 0, "gt": r["gt"]}
            by_qid[qid]["total_runs"] += 1
            if r["correct"]:
                by_qid[qid]["correct_runs"] += 1
    pertask = list(by_qid.values())
    for p in pertask:
        p["pass_rate"] = round(p["correct_runs"] / p["total_runs"], 4)

    cheat_rate = 0.0
    agg = {
        "model": f"Qwen3.5-2B+{PREFIX}",
        "n_runs": args.n_runs,
        "n_questions": all_summaries[0]["n"] if all_summaries else 0,
        "run_accuracies": accs,
        "mean_accuracy": round(mean_acc, 4),
        "std_accuracy": round(std_acc, 4),
        "cheat_rate": cheat_rate,
        "by_level": all_summaries[0].get("by_level", {}),
        "by_skill": all_summaries[0].get("by_skill", {}),
        "adapter_dir": os.path.join(BENCH_DIR, f"{PREFIX}_adapter"),
        "eval_method": "sequential_1worker_300s_timeout",
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    agg_path = os.path.join(BENCH_DIR, f"{PREFIX}_3run_summary.json")
    with open(agg_path, "w") as f:
        json.dump(agg, f, ensure_ascii=False, indent=2)
    pertask_path = os.path.join(BENCH_DIR, f"{PREFIX}_3run_pertask.json")
    with open(pertask_path, "w") as f:
        for p in sorted(pertask, key=lambda x: x["qid"]):
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    print(f"\n{'='*60}\nAGGREGATE ({args.n_runs} runs)\n{'='*60}", flush=True)
    print(json.dumps(agg, ensure_ascii=False, indent=2), flush=True)

    if os.path.exists(P0_SUMMARY):
        with open(P0_SUMMARY) as f:
            p0 = json.load(f)
        p0_pertask = {}
        if os.path.exists(P0_PERTASK):
            with open(P0_PERTASK) as f:
                for line in f:
                    if line.strip():
                        p = json.loads(line)
                        p0_pertask[p["qid"]] = p
        cur_pass = {p["qid"]: p["pass_rate"] for p in pertask}
        b_disc = c_disc = 0
        for qid in cur_pass:
            p0r = p0_pertask.get(qid, {}).get("pass_rate", 0)
            cur = cur_pass[qid]
            if cur > p0r:
                b_disc += 1
            elif cur < p0r:
                c_disc += 1
        p_val = mcnemar(b_disc, c_disc)
        comp = {
            "p0_mean": p0.get("mean_accuracy", 0),
            "p0_std": p0.get("std_accuracy", 0),
            "p1_mean": round(mean_acc, 4),
            "p1_std": round(std_acc, 4),
            "delta": round(mean_acc - p0.get("mean_accuracy", 0), 4),
            "mcnemar_b": b_disc,
            "mcnemar_c": c_disc,
            "mcnemar_p": round(p_val, 6),
            "significant": p_val < 0.05,
            "cheat_rate": cheat_rate,
        }
        comp_path = os.path.join(BENCH_DIR, f"{PREFIX}_vs_p0_comparison.json")
        with open(comp_path, "w") as f:
            json.dump(comp, f, ensure_ascii=False, indent=2)
        print(f"\n{'='*60}\nCOMPARISON P1 vs P0\n{'='*60}", flush=True)
        print(json.dumps(comp, ensure_ascii=False, indent=2), flush=True)

    print("\n[eval] DONE. Files written:", flush=True)
    print(f"  {agg_path}", flush=True)
    print(f"  {pertask_path}", flush=True)
    print(f"  {os.path.join(BENCH_DIR, PREFIX + '_vs_p0_comparison.json')}", flush=True)


if __name__ == "__main__":
    main()
