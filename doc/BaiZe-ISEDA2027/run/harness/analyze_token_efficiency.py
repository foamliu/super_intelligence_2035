#!/usr/bin/env python3
"""Token efficiency analysis for run1 report v2.
Computes per-problem token metrics + McNemar paired tests.
Read-only: does not touch any run1/run2 original artifacts.
"""
import json, os, math

BASE = os.path.dirname(os.path.abspath(__file__))
SVF  = os.path.join(BASE, "swebench_verified_full")
EVAL_DIR  = os.path.join(SVF, "reports")
SUMMARY_F = os.path.join(BASE, "reports", "run1_usage_summary.json")

summary = json.load(open(SUMMARY_F))

# ── Per-problem token metrics ──
print("=" * 90)
print("TOKEN EFFICIENCY ANALYSIS (run1, 8-way doubao-pro, SWE-bench Verified 500)")
print("=" * 90)

print(f"\n{'harness':20s} {'input/题':>12s} {'output/题':>12s} {'in:out':>8s} {'calls/题':>10s} {'Pass@1':>8s} {'in/call':>10s} {'out/call':>10s}")
print("-" * 90)

for h in ["cline-patched", "zhulong", "opencode", "pi", "claude-code", "hermes", "deepseek-harness", "codex"]:
    s = summary[h]
    hu = s["has_usage"]
    inp_per = s["input_tokens"] / hu
    out_per = s["output_tokens"] / hu
    calls_per = s["n_api_calls"] / hu
    in_out_ratio = s["input_tokens"] / s["output_tokens"] if s["output_tokens"] else 0
    in_per_call = s["input_tokens"] / s["n_api_calls"] if s["n_api_calls"] else 0
    out_per_call = s["output_tokens"] / s["n_api_calls"] if s["n_api_calls"] else 0
    print(f"{h:20s} {inp_per:>12,.0f} {out_per:>12,.0f} {in_out_ratio:>8.1f} {calls_per:>10.1f} {s['pass_at_1']:>7.1f}% {in_per_call:>10,.0f} {out_per_call:>10,.0f}")

# ── Focus comparison: cline-patched vs zhulong vs opencode ──
print("\n" + "=" * 90)
print("FOCUS: cline-patched vs zhulong(无policy) vs opencode")
print("=" * 90)

for ref, cmp_h in [("cline-patched", "zhulong"), ("cline-patched", "opencode"), ("zhulong", "opencode")]:
    r, c = summary[ref], summary[cmp_h]
    inp_ratio = r["input_tokens"] / c["input_tokens"] if c["input_tokens"] else 0
    out_ratio = r["output_tokens"] / c["output_tokens"] if c["output_tokens"] else 0
    call_ratio = r["n_api_calls"] / c["n_api_calls"] if c["n_api_calls"] else 0
    print(f"\n  {ref} vs {cmp_h}:")
    print(f"    input ratio:   {inp_ratio:.2f}x   ({r['input_tokens']:,} vs {c['input_tokens']:,})")
    print(f"    output ratio:  {out_ratio:.2f}x   ({r['output_tokens']:,} vs {c['output_tokens']:,})")
    print(f"    calls ratio:   {call_ratio:.2f}x   ({r['n_api_calls']:,} vs {c['n_api_calls']:,})")
    print(f"    per-call input: {r['input_tokens']/r['n_api_calls']:,.0f} vs {c['input_tokens']/c['n_api_calls']:,.0f}")
    print(f"    per-call output: {r['output_tokens']/r['n_api_calls']:,.0f} vs {c['output_tokens']/c['n_api_calls']:,.0f}")

# ── McNemar paired tests ──
print("\n" + "=" * 90)
print("McNEMAR PAIRED TESTS (resolved sets from eval JSON)")
print("=" * 90)

def load_eval(h):
    f = os.path.join(EVAL_DIR, f"eval_doubao_pro_{h}_run1.json")
    d = json.load(open(f))
    resolved = set(d.get("resolved", []))
    infra = set(d.get("infra_or_quota", []))
    # All evaluated = resolved + infra + (failed but evaluated)
    # The eval JSON has "resolved" and "infra_or_quota". Problems not in either = failed (evaluated but not resolved)
    n = d.get("n", 0)
    return resolved, infra, n

evals = {}
for h in ["cline-patched", "zhulong", "opencode"]:
    evals[h] = load_eval(h)
    print(f"  {h}: n={evals[h][2]}, resolved={len(evals[h][0])}, infra={len(evals[h][1])}")

def mcnemar(h1, h2):
    r1, i1, n1 = evals[h1]
    r2, i2, n2 = evals[h2]
    # Only consider problems evaluated by BOTH (exclude infra from either)
    excluded = i1 | i2
    # Problems resolved by h1 but not h2 (and not infra in either)
    b = len((r1 - r2) - excluded)  # h1 pass, h2 fail
    c = len((r2 - r1) - excluded)  # h1 fail, h2 pass
    both_pass = len((r1 & r2) - excluded)
    both_fail = n1 - len(r1 | i1)  # approx; we'll compute from union
    # More precise: total common = problems in both evals minus excluded
    # Actually, let's use the full 500 set minus excluded
    total_common = 500 - len(excluded)
    both_fail = total_common - both_pass - b - c
    # McNemar with continuity correction
    if b + c == 0:
        return b, c, both_pass, both_fail, float('nan'), float('nan')
    chi2 = (abs(b - c) - 1) ** 2 / (b + c) if (b + c) > 0 else 0
    # p-value from chi-square with 1 df
    # p = exp(-chi2/2) approximation (for 1 df, survival function)
    from math import erfc, sqrt
    p = erfc(sqrt(chi2 / 2))
    return b, c, both_pass, both_fail, chi2, p

for h1, h2 in [("cline-patched", "zhulong"), ("cline-patched", "opencode"), ("zhulong", "opencode")]:
    b, c, bp, bf, chi2, p = mcnemar(h1, h2)
    print(f"\n  {h1} vs {h2}:")
    print(f"    both pass={bp}, both fail={bf}")
    print(f"    {h1} pass / {h2} fail (b) = {b}")
    print(f"    {h1} fail / {h2} pass (c) = {c}")
    print(f"    McNemar χ² = {chi2:.4f}, p = {p:.6f}")
    if p < 0.05:
        print(f"    → SIGNIFICANT (p<0.05)")
    else:
        print(f"    → NOT significant (p≥0.05)")

print("\n" + "=" * 90)
print("DONE")
