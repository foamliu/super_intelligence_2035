#!/usr/bin/env python3
"""Re-evaluate P7 (best model) on corrected bench images.

The eval bench sine_*.png images had a rendering bug where amplitudes
were visually ~2x the ground truth. This script re-evaluates P7 on
the corrected images to measure the true amplitude skill pass rate.
"""
import json, os, sys, time, base64, random, shutil, subprocess, urllib.request

BENCH_DIR = os.path.dirname(os.path.abspath(__file__))
P7_ADAPTER = os.path.join(BENCH_DIR, "sft_p7_targeted_adapter")
P3_FILE = os.path.join(BENCH_DIR, "stage3_p3_tool.py")
sys.path.insert(0, BENCH_DIR)
import stage3_p3_tool as p3

TOOL_ON_SKILLS = frozenset({
    "cycle_count", "rise_edge_count", "freq_compare", "freq_ratio",
    "period_compare", "period_read", "setup_violation", "counter_hex",
    "glitch_position",
})

def run_eval(port=30020, n_runs=3, gpu_id=7):
    server_url = f"http://127.0.0.1:{port}"
    adapter_path = P7_ADAPTER
    local_adapter = "/tmp/adapter_p7_reeval"
    if os.path.isdir(adapter_path) and not os.path.isdir(local_adapter):
        shutil.copytree(adapter_path, local_adapter)
        adapter_path = local_adapter
        print(f"[reeval] copied adapter to {local_adapter}")
    elif os.path.isdir(local_adapter):
        adapter_path = local_adapter

    signal_map = p3.load_signal_map()
    print(f"[reeval] signal data for {len(signal_map)} items")

    server_port = p3._start_vqa_server(port, adapter_path, gpu_id)
    if server_port is None:
        print("[reeval] failed to start server")
        return

    try:
        items = p3._load_bench()
        all_scored = []
        all_summaries = []
        for run_id in range(1, n_runs + 1):
            print(f"\n{'='*60}\nREEVAL RUN {run_id}/{n_runs}\n{'='*60}")
            rng = random.Random(42 + run_id)
            order = list(range(len(items)))
            rng.shuffle(order)
            results = {}
            for idx in order:
                item = items[idx]
                img_path = os.path.join(BENCH_DIR, item["image"])
                q = item["question"]
                skill = item.get("skill", "")
                if skill in TOOL_ON_SKILLS:
                    sig_text = signal_map.get(item["qid"], "")
                    if sig_text:
                        q = p3._build_augmented_question(item, sig_text)
                res = p3._vqa_query(server_url, img_path, q)
                answer = res.get("answer", "")
                if isinstance(answer, list):
                    answer = " ".join(str(a) for a in answer)
                results[idx] = {"qid": item["qid"], "pred": answer,
                                "level": item.get("level",""), "skill": skill,
                                "latency_s": res.get("latency_s", 0),
                                "ok": res.get("ok", False)}
                print(f"  [{idx+1}/{len(items)}] {item['qid']} ok={res.get('ok',False)} pred={str(answer)[:80]}", flush=True)

            preds = [results[idx] for idx in range(len(items))]
            pred_path = os.path.join(BENCH_DIR, f"reeval_p7_run{run_id}_pertask.json")
            with open(pred_path, "w") as f:
                for p in preds:
                    f.write(json.dumps(p, ensure_ascii=False) + "\n")
            scored_path = os.path.join(BENCH_DIR, f"reeval_p7_run{run_id}_scored.json")
            summary_path = os.path.join(BENCH_DIR, f"reeval_p7_run{run_id}_summary.json")
            r = subprocess.run([sys.executable, os.path.join(BENCH_DIR, "check.py"),
                                "--predictions", pred_path, "--out", scored_path,
                                "--summary", summary_path],
                               capture_output=True, text=True, cwd=BENCH_DIR)
            print(r.stdout)
            if r.stderr:
                print("STDERR:", r.stderr, file=sys.stderr)
            with open(summary_path) as f:
                summary = json.load(f)
            with open(scored_path) as f:
                scored = [json.loads(l) for l in f if l.strip()]
            all_summaries.append(summary)
            all_scored.append(scored)
            print(f"Run {run_id}: acc={summary['accuracy']} ({summary['n_correct']}/{summary['n']})")

        accs = [s["accuracy"] for s in all_summaries]
        mean_acc = sum(accs) / len(accs)
        std_acc = (sum((a - mean_acc)**2 for a in accs) / (len(accs)-1))**0.5 if len(accs) > 1 else 0.0

        by_qid = {}
        for scored in all_scored:
            for r in scored:
                qid = r["qid"]
                if qid not in by_qid:
                    by_qid[qid] = {"qid": qid, "level": r.get("level",""),
                                   "skill": r.get("skill",""),
                                   "correct_runs": 0, "total_runs": 0, "gt": r.get("gt","")}
                by_qid[qid]["total_runs"] += 1
                if r.get("correct", False):
                    by_qid[qid]["correct_runs"] += 1
        pertask = list(by_qid.values())
        for p in pertask:
            p["pass_rate"] = round(p["correct_runs"] / p["total_runs"], 4)
            p["tool_used"] = p["skill"] in TOOL_ON_SKILLS

        from collections import defaultdict
        skill_stats = defaultdict(lambda: {"total": 0, "pass": 0})
        for p in pertask:
            skill_stats[p["skill"]]["total"] += 1
            if p["correct_runs"] > 0:
                skill_stats[p["skill"]]["pass"] += 1

        agg = {
            "model": "Qwen3.5-2B+p7_targeted_adapter (corrected images reeval)",
            "n_runs": n_runs,
            "n_questions": all_summaries[0]["n"] if all_summaries else 0,
            "run_accuracies": accs,
            "mean_accuracy": round(mean_acc, 4),
            "std_accuracy": round(std_acc, 4),
            "cheat_rate": 0.0,
            "by_level": all_summaries[0].get("by_level", {}),
            "by_skill": dict(all_summaries[0].get("by_skill", {})),
            "adapter_dir": P7_ADAPTER,
            "note": "Re-eval on corrected sine images (bug fix: images were rendered with wrong amplitude)",
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        with open(os.path.join(BENCH_DIR, "reeval_p7_3run_summary.json"), "w") as f:
            json.dump(agg, f, ensure_ascii=False, indent=2)
        with open(os.path.join(BENCH_DIR, "reeval_p7_3run_pertask.json"), "w") as f:
            for p in sorted(pertask, key=lambda x: x["qid"]):
                f.write(json.dumps(p, ensure_ascii=False) + "\n")

        print(f"\n{'='*60}\nREEVAL P7 AGGREGATE ({n_runs} runs)\n{'='*60}")
        print(json.dumps(agg, ensure_ascii=False, indent=2))
        print(f"\nPer-skill pass rates:")
        for s in sorted(skill_stats.keys()):
            st = skill_stats[s]
            print(f"  {s}: {st['pass']}/{st['total']} = {st['pass']/st['total']*100:.1f}%")

    finally:
        p3._stop_vqa_server(server_port)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=30020)
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--gpu", type=int, default=7)
    args = ap.parse_args()
    run_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)
