#!/usr/bin/env python3
"""baize_posttrain_rl_synth_math_data.py — Solvable math RL data for BaiZe-2B DAPO/GRPO.

Root cause (wake1755): GSM8K multi-step word problems are too hard for the
SFT-coldstart 2.2B model (~8% solve rate) => DAPO dynamic sampling drops
acc==0/acc==1 groups => ~100% degenerate, no gradient updates.

Fix: reuse the SAME simple-math generator the model was SFT-coldstarted on
(simple arith / algebra / percent / geometry / rate), but generate FRESH
problems (slice off the first 500 that overlap the SFT train set) so RL tests
generalization, not memorization.  Answer format = latex (\\boxed{}), matching
the SFT output format, verified by baize_posttrain_rl_math_code_rewards_v2.py.

Pollution isolation: EDA-Eval-PyAether 158 tasks are NOT used (红线).
"""
from __future__ import annotations

import json
import random
import sys

import baize_posttrain_sft_coldstart_data as gen


def build_rl_synth(output_path: str, math_n: int = 3000, sft_skip: int = 500):
    # Generate sft_skip + math_n problems from the SAME seeded generator, then
    # drop the first sft_skip (which overlap the SFT train set).
    all_math = gen.gen_math_problems(sft_skip + math_n)
    fresh_math = all_math[sft_skip:]

    # Reuse the 20 simple code tasks from the gsm8k jsonl (simple, solvable,
    # already have entry_point + tests).
    code_rows = []
    for line in open("rl_math_code_data_gsm8k.jsonl"):
        r = json.loads(line)
        if r["reward_model"].get("task_type") == "code":
            code_rows.append(r)

    records = []
    for p in fresh_math:
        q = p["question"]
        ans = p["answer"]
        records.append({
            "prompt": [
                {"role": "user",
                 "content": f"Solve the following math problem step by step.\n\n{q}"},
            ],
            "reward_model": {
                "task_type": "math",
                "answer": ans,
                "answer_format": "latex",
                "test": "",
                "entry_point": "",
            },
        })

    for c in code_rows:
        records.append({
            "prompt": [{"role": "user", "content": c["prompt"][0]["content"]}],
            "reward_model": c["reward_model"],
        })

    random.Random(0).shuffle(records)

    with open(output_path, "w") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    n_math = sum(1 for r in records if r["reward_model"]["task_type"] == "math")
    n_code = sum(1 for r in records if r["reward_model"]["task_type"] == "code")
    print(f"Generated {len(records)} RL records ({n_math} math + {n_code} code) -> {output_path}")
    return records


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "rl_math_code_data_synth.jsonl"
    mn = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    build_rl_synth(out, mn)
