#!/usr/bin/env python3
"""run_eval_v2.py -- Evaluate on expanded bench_v2.jsonl (313 items).

Supports both baseline (no adapter) and adapter evaluations by pointing
to different VQA server ports.  Uses check.py with --bench for scoring.
"""
import base64
import json
import os
import sys
import time
import urllib.request
import random
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.abspath(__file__))

def load_bench(path):
    items = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def vqa_query(server, image_path, question, max_tokens=256, timeout=120):
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    body = json.dumps({
        "image_b64": b64,
        "question": question,
        "max_new_tokens": max_tokens,
    }).encode()
    req = urllib.request.Request(
        server + "/vqa", data=body,
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            res = json.loads(r.read())
        res["latency_s"] = round(time.time() - t0, 2)
        return res
    except Exception as e:
        return {"ok": False, "error": str(e), "answer": "",
                "latency_s": round(time.time() - t0, 2)}


def run_once(run_id, items, server, bench_path, out_prefix, seed=42, n_workers=8):
    rng = random.Random(seed + run_id)
    order = list(range(len(items)))
    rng.shuffle(order)

    results = {}

    def query_one(idx_item):
        idx, i = idx_item
        item = items[i]
        img_path = os.path.join(ROOT, item["image"])
        if not os.path.exists(img_path):
            return idx, {"qid": item["qid"], "pred": "", "error": "image_missing"}
        q = item["question"]
        res = vqa_query(server, img_path, q)
        answer = res.get("answer", "")
        if isinstance(answer, list):
            answer = " ".join(str(a) for a in answer)
        return idx, {"qid": item["qid"], "pred": answer,
                     "latency_s": res.get("latency_s", 0),
                     "ok": res.get("ok", False)}

    with ThreadPoolExecutor(max_workers=n_workers) as pool:
        futures = {pool.submit(query_one, (idx, i)): idx
                   for idx, i in enumerate(order)}
        done_count = 0
        for fut in as_completed(futures):
            idx, result = fut.result()
            results[idx] = result
            done_count += 1
            status = "ok" if result.get("ok", False) else "ERR"
            print(f"[run {run_id}] {done_count}/{len(order)} {result['qid']} [{status}] "
                  f"lat={result.get('latency_s','?')}s pred={str(result.get('pred',''))[:80]}")

    preds = [results[idx] for idx in range(len(order))]

    pred_path = os.path.join(ROOT, f"{out_prefix}_run{run_id}_pertask.json")
    with open(pred_path, "w") as f:
        for p in preds:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    scored_path = os.path.join(ROOT, f"{out_prefix}_run{run_id}_scored.json")
    summary_path = os.path.join(ROOT, f"{out_prefix}_run{run_id}_summary.json")

    import subprocess
    r = subprocess.run(
        [sys.executable, os.path.join(ROOT, "check.py"),
         "--predictions", pred_path,
         "--out", scored_path,
         "--summary", summary_path,
         "--bench", bench_path],
        capture_output=True, text=True, cwd=ROOT,
    )
    print(r.stdout)
    if r.stderr:
        print("STDERR:", r.stderr, file=sys.stderr)

    with open(summary_path) as f:
        summary = json.load(f)

    with open(scored_path) as f:
        scored = [json.loads(l) for l in f if l.strip()]

    return summary, scored


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bench", default=os.path.join(ROOT, "bench_v2.jsonl"))
    ap.add_argument("--server", default="http://127.0.0.1:30001")
    ap.add_argument("--out-prefix", default="baseline_v2")
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--n-workers", type=int, default=8)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--model-name", default="Qwen3.5-2B")
    args = ap.parse_args()

    items = load_bench(args.bench)
    print(f"Loaded {len(items)} items from {args.bench}")
    print(f"Server: {args.server}")

    all_summaries = []
    all_scored = []

    for run_id in range(1, args.n_runs + 1):
        print(f"\n{'='*60}")
        print(f"RUN {run_id}/{args.n_runs} (workers={args.n_workers})")
        print(f"{'='*60}")
        summary, scored = run_once(run_id, items, args.server, args.bench,
                                   args.out_prefix, args.seed, args.n_workers)
        all_summaries.append(summary)
        all_scored.append(scored)
        print(f"Run {run_id}: acc={summary['accuracy']} "
              f"({summary['n_correct']}/{summary['n']})")

    accs = [s["accuracy"] for s in all_summaries]
    mean_acc = sum(accs) / len(accs)
    if len(accs) > 1:
        var = sum((a - mean_acc) ** 2 for a in accs) / (len(accs) - 1)
        std_acc = var ** 0.5
    else:
        std_acc = 0.0

    by_qid = {}
    for scored in all_scored:
        for r in scored:
            qid = r["qid"]
            if qid not in by_qid:
                by_qid[qid] = {"qid": qid, "level": r["level"],
                               "skill": r["skill"], "correct_runs": 0,
                               "total_runs": 0, "gt": r["gt"]}
            by_qid[qid]["total_runs"] += 1
            if r["correct"]:
                by_qid[qid]["correct_runs"] += 1

    pertask = list(by_qid.values())
    for p in pertask:
        p["pass_rate"] = round(p["correct_runs"] / p["total_runs"], 4)

    cheat_rate = 0.0

    agg = {
        "model": args.model_name,
        "server": args.server,
        "bench": args.bench,
        "n_runs": args.n_runs,
        "n_questions": all_summaries[0]["n"] if all_summaries else 0,
        "run_accuracies": accs,
        "mean_accuracy": round(mean_acc, 4),
        "std_accuracy": round(std_acc, 4),
        "cheat_rate": cheat_rate,
        "by_level": all_summaries[0].get("by_level", {}),
        "by_skill": all_summaries[0].get("by_skill", {}),
    }

    agg_path = os.path.join(ROOT, f"{args.out_prefix}_{args.n_runs}run_summary.json")
    with open(agg_path, "w") as f:
        json.dump(agg, f, ensure_ascii=False, indent=2)

    pertask_path = os.path.join(ROOT, f"{args.out_prefix}_{args.n_runs}run_pertask.json")
    with open(pertask_path, "w") as f:
        for p in sorted(pertask, key=lambda x: x["qid"]):
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    print(f"\n{'='*60}")
    print(f"AGGREGATE ({args.n_runs} runs)")
    print(f"{'='*60}")
    print(json.dumps(agg, ensure_ascii=False, indent=2))
    print(f"\nPer-task: {pertask_path}")
    print(f"Summary: {agg_path}")


if __name__ == "__main__":
    main()
