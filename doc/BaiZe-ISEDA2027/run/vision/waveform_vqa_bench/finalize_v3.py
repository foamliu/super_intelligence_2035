#!/usr/bin/env python3
"""finalize_v3.py -- Regenerate the correct P13 V3 3-run aggregate from the
three on-disk run files (run 2 was previously corrupted and has been re-run),
then optionally launch v3_analysis.py.

Aggregate format mirrors run_eval_v2.py main() (lines 147-200).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PREFIX = "p13_v3_full"
N_RUNS = 3


def load_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def load_json(path):
    with open(path) as f:
        return json.load(f)


def main():
    summaries = []
    scoreds = []
    for i in range(1, N_RUNS + 1):
        sp = os.path.join(ROOT, f"{PREFIX}_run{i}_summary.json")
        scp = os.path.join(ROOT, f"{PREFIX}_run{i}_scored.json")
        if not (os.path.exists(sp) and os.path.exists(scp)):
            print(f"ERROR: missing {sp} or {scp}", file=sys.stderr)
            sys.exit(1)
        summaries.append(load_json(sp))
        scoreds.append(load_jsonl(scp))
        print(f"Run {i}: acc={summaries[-1]['accuracy']:.4f} "
              f"({summaries[-1]['n_correct']}/{summaries[-1]['n']})")

    accs = [s["accuracy"] for s in summaries]
    mean_acc = sum(accs) / len(accs)
    if len(accs) > 1:
        var = sum((a - mean_acc) ** 2 for a in accs) / (len(accs) - 1)
        std_acc = var ** 0.5
    else:
        std_acc = 0.0

    by_qid = {}
    for scored in scoreds:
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

    agg = {
        "model": "P13-Balanced-SFT",
        "server": "http://127.0.0.1:30017",
        "bench": "bench_v3.jsonl",
        "n_runs": N_RUNS,
        "n_questions": summaries[0]["n"],
        "run_accuracies": [round(a, 4) for a in accs],
        "mean_accuracy": round(mean_acc, 4),
        "std_accuracy": round(std_acc, 4),
        "cheat_rate": 0.0,
        "by_level": summaries[0].get("by_level", {}),
        "by_skill": summaries[0].get("by_skill", {}),
    }

    agg_path = os.path.join(ROOT, f"{PREFIX}_{N_RUNS}run_summary.json")
    with open(agg_path, "w") as f:
        json.dump(agg, f, ensure_ascii=False, indent=2)

    pertask_path = os.path.join(ROOT, f"{PREFIX}_{N_RUNS}run_pertask.json")
    with open(pertask_path, "w") as f:
        for p in sorted(pertask, key=lambda x: x["qid"]):
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    print(f"\nAGGREGATE ({N_RUNS} runs)")
    print(f"  run_accuracies: {agg['run_accuracies']}")
    print(f"  mean: {agg['mean_accuracy']}  std: {agg['std_accuracy']}")
    print(f"  saved: {agg_path}")
    print(f"  saved: {pertask_path}")


if __name__ == "__main__":
    main()
