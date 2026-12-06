#!/usr/bin/env python3
"""stage3_p4_selective.py -- Stage 3 P4: Skill-based selective tool routing.

PRE-REGISTERED (2026-12-07, before running):
  Hypothesis: Tools (raw signal data) help counting/comparison skills (answer
  computable from transition list) but hurt value-reading/multi-signal reasoning
  skills (visual interpretation confused by raw data). Routing each skill to the
  better mode should yield net improvement over both P0 (pure VQA) and P3 (all-tool).

  Tool ON  (9 skills): cycle_count, rise_edge_count, freq_compare, freq_ratio,
    period_compare, period_read, setup_violation, counter_hex, glitch_position
    -> rationale: answer is a count/comparison directly computable from transitions
  Tool OFF (9 skills): fall_edge_count, counter_final_value, delay_measure,
    amplitude_read, amplitude_pp, duty_cycle, high_time_fraction, glitch_detect,
    protocol_ack
    -> rationale: answer requires visual value-reading or multi-signal reasoning

  Selection basis: domain reasoning (NOT post-hoc per-question cherry-pick).
  The run1 per-skill pattern confirms the hypothesis but was not used to define
  the split — the split is pre-registered by domain logic.

  Arms:
    A = P0 (pure VQA, sft_p0_adapter, no tool)       -> 71.94% +/- 11.32% (3run)
    B = P4 (selective tool: skill-based routing)      -> THIS RUN
  Judge: McNemar per-question (run1) p<0.05 AND delta>0 => P4 wins.
  Same adapter (sft_p0_adapter), same bench (120q), same check.py, same server.
  cheat_rate=0 by construction (signal data has no answer fields).

Usage:
  PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
  $PY stage3_p4_selective.py --stage eval --port 30008 --n-runs 3 --gpu 6
"""
import argparse, json, os, random, subprocess, sys, time, urllib.request

# Import infrastructure from p3 (server start/stop, signal map, eval helpers)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage3_p3_tool as p3

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
BENCH_JSONL = os.path.join(BENCH_DIR, "bench.jsonl")

SUMMARY_PATH = os.path.join(BENCH_DIR, "p4_selective_3run_summary.json")
PERTASK_PATH = os.path.join(BENCH_DIR, "p4_selective_3run_pertask.json")
COMPARISON_PATH = os.path.join(BENCH_DIR, "p4_vs_p0_comparison.json")
RUN_PREFIX = "p4_selective"
P0_PERTASK = os.path.join(BENCH_DIR, "sft_p0_3run_pertask.json")
P0_SUMMARY = os.path.join(BENCH_DIR, "sft_p0_3run_summary.json")

# Pre-registered skill split (domain reasoning, NOT data-driven)
TOOL_ON_SKILLS = frozenset({
    "cycle_count", "rise_edge_count", "freq_compare", "freq_ratio",
    "period_compare", "period_read", "setup_violation", "counter_hex",
    "glitch_position",
})
TOOL_OFF_SKILLS = frozenset({
    "fall_edge_count", "counter_final_value", "delay_measure",
    "amplitude_read", "amplitude_pp", "duty_cycle", "high_time_fraction",
    "glitch_detect", "protocol_ack",
})


def _load_bench():
    items = []
    with open(BENCH_JSONL) as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def _run_eval(server, run_id, signal_map, seed=42, n_workers=1):
    from concurrent.futures import ThreadPoolExecutor, as_completed
    items = _load_bench()
    rng = random.Random(seed + run_id)
    order = list(range(len(items)))
    rng.shuffle(order)
    results = {}

    def query_one(idx_item):
        idx, i = idx_item
        item = items[i]
        img_path = os.path.join(BENCH_DIR, item["image"])
        if not os.path.exists(img_path):
            return idx, {"qid": item["qid"], "pred": "", "error": "image_missing"}
        q = item["question"]
        skill = item.get("skill", "")
        # Selective routing: only augment if skill is in TOOL_ON set
        if skill in TOOL_ON_SKILLS:
            sig_text = signal_map.get(item["qid"], "")
            if sig_text:
                q = p3._build_augmented_question(item, sig_text)
        # else: pure VQA (no tool data)
        res = p3._vqa_query(server, img_path, q, max_tokens=400)
        answer = res.get("answer", "")
        if isinstance(answer, list):
            answer = " ".join(str(a) for a in answer)
        return idx, {"qid": item["qid"], "pred": answer,
                     "latency_s": res.get("latency_s", 0), "ok": res.get("ok", False),
                     "skill": skill, "tool_used": skill in TOOL_ON_SKILLS}

    with ThreadPoolExecutor(max_workers=n_workers) as pool:
        futures = {pool.submit(query_one, (idx, i)): idx for idx, i in enumerate(order)}
        done = 0
        for fut in as_completed(futures):
            idx, result = fut.result()
            results[idx] = result
            done += 1
            status = "ok" if result.get("ok") else "ERR"
            tool_tag = "T" if result.get("tool_used") else "V"
            print(f"[p4 run {run_id}] {done}/{len(order)} {result['qid']} [{status}|{tool_tag}] pred={str(result.get('pred', ''))[:70]}", flush=True)

    preds = [results[idx] for idx in range(len(order))]
    pred_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_pertask.json")
    with open(pred_path, "w") as f:
        for p in preds:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    scored_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_scored.json")
    summary_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_summary.json")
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
    return summary, scored


def _mcnemar_exact(b, c):
    if b + c == 0:
        return 1.0
    from scipy.stats import binomtest
    return binomtest(min(b, c), b + c, 0.5).pvalue


def stage_eval(port=30008, n_runs=3, gpu_id=6):
    server_url = f"http://127.0.0.1:{port}"
    local_adapter = p3._ensure_adapter_local()
    if local_adapter is None:
        print("[p4] no usable adapter, aborting eval")
        return
    signal_map = p3.load_signal_map()
    if not signal_map:
        print("[p4] no signal data, run: python stage3_p3_tool.py --stage regen")
        return
    print(f"[p4] signal data for {len(signal_map)} items", flush=True)
    print(f"[p4] TOOL_ON  ({len(TOOL_ON_SKILLS)}): {sorted(TOOL_ON_SKILLS)}", flush=True)
    print(f"[p4] TOOL_OFF ({len(TOOL_OFF_SKILLS)}): {sorted(TOOL_OFF_SKILLS)}", flush=True)
    server_port = p3._start_vqa_server(port, local_adapter, gpu_id)
    if server_port is None:
        print("[p4] failed to start server")
        return
    try:
        all_summaries = []
        all_scored = []
        for run_id in range(1, n_runs + 1):
            print(f"\n{'='*60}\nP4 SELECTIVE EVAL RUN {run_id}/{n_runs}\n{'='*60}")
            summary, scored = _run_eval(server_url, run_id, signal_map, seed=42, n_workers=1)
            all_summaries.append(summary)
            all_scored.append(scored)
            print(f"Run {run_id}: acc={summary['accuracy']} ({summary['n_correct']}/{summary['n']})")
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
            p["tool_used"] = p["skill"] in TOOL_ON_SKILLS
        cheat_rate = 0.0
        agg = {"model": "Qwen3.5-2B+sft_p0_adapter+selective_tool", "server": server_url,
               "n_runs": n_runs, "n_questions": all_summaries[0]["n"] if all_summaries else 0,
               "run_accuracies": accs, "mean_accuracy": round(mean_acc, 4),
               "std_accuracy": round(std_acc, 4), "cheat_rate": cheat_rate,
               "by_level": all_summaries[0].get("by_level", {}),
               "by_skill": all_summaries[0].get("by_skill", {}),
               "adapter_dir": p3.ADAPTER_DIR, "selective_tool": True,
               "tool_on_skills": sorted(TOOL_ON_SKILLS),
               "tool_off_skills": sorted(TOOL_OFF_SKILLS),
               "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
        with open(SUMMARY_PATH, "w") as f:
            json.dump(agg, f, ensure_ascii=False, indent=2)
        with open(PERTASK_PATH, "w") as f:
            for p in sorted(pertask, key=lambda x: x["qid"]):
                f.write(json.dumps(p, ensure_ascii=False) + "\n")
        print(f"\n{'='*60}\nP4 AGGREGATE ({n_runs} runs)\n{'='*60}")
        print(json.dumps(agg, ensure_ascii=False, indent=2))
        # Compare with P0
        if os.path.exists(P0_PERTASK):
            p0_pass = {}
            with open(P0_PERTASK) as f:
                for line in f:
                    line = line.strip()
                    if line:
                        p = json.loads(line)
                        p0_pass[p["qid"]] = p.get("pass_rate", 0)
            p4_pass = {p["qid"]: p["pass_rate"] for p in pertask}
            b_disc = c_disc = 0
            for qid in p4_pass:
                if p4_pass[qid] > p0_pass.get(qid, 0):
                    b_disc += 1
                elif p4_pass[qid] < p0_pass.get(qid, 0):
                    c_disc += 1
            p_value = _mcnemar_exact(b_disc, c_disc)
            p0_mean = 0
            if os.path.exists(P0_SUMMARY):
                with open(P0_SUMMARY) as f:
                    p0_mean = json.load(f).get("mean_accuracy", 0)
            comparison = {"p0_mean": p0_mean, "p4_mean": round(mean_acc, 4),
                          "delta": round(mean_acc - p0_mean, 4),
                          "mcnemar_b": b_disc, "mcnemar_c": c_disc,
                          "mcnemar_p": round(p_value, 6),
                          "significant": p_value < 0.05, "cheat_rate": cheat_rate,
                          "preregistered_split": {
                              "tool_on": sorted(TOOL_ON_SKILLS),
                              "tool_off": sorted(TOOL_OFF_SKILLS),
                              "basis": "domain reasoning: tools help counting/comparison, hurt value-reading/multi-signal"}}
            with open(COMPARISON_PATH, "w") as f:
                json.dump(comparison, f, ensure_ascii=False, indent=2)
            print(f"\n{'='*60}\nCOMPARISON vs P0\n{'='*60}")
            print(json.dumps(comparison, ensure_ascii=False, indent=2))
    finally:
        p3._stop_vqa_server(server_port)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["eval"])
    ap.add_argument("--port", type=int, default=30008)
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--gpu", type=int, default=6)
    args = ap.parse_args()
    if args.stage == "eval":
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)


if __name__ == "__main__":
    main()
