#!/usr/bin/env python3
"""McNemar paired test: P0 r=16 vs P2 r=64 (per-question pass/fail on run1).

Pre-registered A/B:
  Arm A = P0  : r=16, alpha=32  -> sft_p0_adapter   (71.94% +/- 11.32%)
  Arm B = P2  : r=64, alpha=128 -> sft_p2_r64_adapter

Same data/model/eval protocol. Only variable = LoRA rank/alpha.
Decision: p<0.05 AND delta>0 => P2 wins; else negative result.
"""
import json, os
from scipy.stats import binomtest

ROOT = os.path.dirname(os.path.abspath(__file__))

def load_pertask(path):
    d = {}
    if not os.path.exists(path):
        return d
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                p = json.loads(line)
                d[p["qid"]] = p
    return d

p0 = load_pertask(os.path.join(ROOT, "sft_p0_3run_pertask.json"))
p2 = load_pertask(os.path.join(ROOT, "sft_p2_r64_3run_pertask.json"))

if not p0:
    print("ERROR: P0 pertask not found")
if not p2:
    print("ERROR: P2 pertask not found. Eval still running?")
if not p0 or not p2:
    raise SystemExit(1)

common = sorted(set(p0.keys()) & set(p2.keys()))
b = c = 0
for qid in common:
    p0_pass = p0[qid]["pass_rate"] > 0.5
    p2_pass = p2[qid]["pass_rate"] > 0.5
    if p2_pass and not p0_pass:
        b += 1
    elif p0_pass and not p2_pass:
        c += 1

p_val = binomtest(min(b, c), b + c, 0.5, alternative="two-sided").pvalue

p0_mean = sum(p["pass_rate"] for p in p0.values()) / len(p0)
p2_mean = sum(p["pass_rate"] for p in p2.values()) / len(p2)

result = {
    "arm_a": "P0 r=16 alpha=32",
    "arm_b": "P2 r=64 alpha=128",
    "n_common_questions": len(common),
    "p0_mean_pass_rate": round(p0_mean, 4),
    "p2_mean_pass_rate": round(p2_mean, 4),
    "delta": round(p2_mean - p0_mean, 4),
    "mcnemar_b": b,
    "mcnemar_c": c,
    "mcnemar_p": round(p_val, 6),
    "significant": p_val < 0.05,
    "p2_wins": p_val < 0.05 and (p2_mean - p0_mean) > 0,
}

out_path = os.path.join(ROOT, "p2_vs_p0_mcnemar.json")
with open(out_path, "w") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(json.dumps(result, ensure_ascii=False, indent=2))
