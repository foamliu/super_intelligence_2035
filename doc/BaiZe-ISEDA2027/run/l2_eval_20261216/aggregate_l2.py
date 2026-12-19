#!/usr/bin/env python3
"""L2 six-set aggregation: scan results/<tag>/results.json, extract per-task score, print per-model table + l2_avg.

Score keys (verified per task):
  gsm8k / math / mmlu -> accuracy (0..1)
  humaneval / mbpp    -> pass_at_1 (0..1)
  bbh                 -> overall_accuracy (0..1)

Model tag = result dir name with trailing `_<task>` stripped.

Usage: python3 aggregate_l2.py [results_dir]
"""
import json
import os
import sys

TASKS = ["gsm8k", "math", "humaneval", "mbpp", "bbh", "mmlu"]
KEY = {
    "gsm8k": "accuracy", "math": "accuracy", "mmlu": "accuracy",
    "humaneval": "pass_at_1", "mbpp": "pass_at_1",
    "bbh": "overall_accuracy",
}


def norm_task(t):
    return t.replace("math-500", "math")


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "results")
    dirs = sorted(d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)))
    models = {}
    for dname in dirs:
        p = os.path.join(base, dname, "results.json")
        if not os.path.isfile(p):
            continue
        with open(p) as f:
            d = json.load(f)
        task = norm_task(d.get("task", ""))
        if task not in KEY:
            continue
        model = dname[:-len(task) - 1] if dname.endswith("_" + task) else dname
        models.setdefault(model, {})[task] = d.get(KEY[task])

    hdr = "model".ljust(28) + "".join(t.rjust(10) for t in TASKS) + "l2_avg".rjust(9)
    print(hdr)
    print("-" * len(hdr))
    for model in sorted(models):
        r = models[model]
        cells = []
        for t in TASKS:
            v = r.get(t)
            cells.append("     NA" if v is None else f"{v*100:8.1f}")
        done = [r[t] for t in TASKS if r.get(t) is not None]
        avg = sum(done) / len(done) * 100 if done else float("nan")
        avg_s = "     NA" if not done else f"{avg:7.1f}"
        print(model.ljust(28) + "".join(cells) + avg_s + (f" ({len(done)}/6)" if len(done) < 6 else ""))


if __name__ == "__main__":
    main()
