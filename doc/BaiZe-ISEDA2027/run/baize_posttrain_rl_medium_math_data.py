#!/usr/bin/env python3
"""baize_posttrain_rl_medium_math_data.py — Medium-difficulty (2-3 step) math RL data.

Root cause v2 (wake1756): the synth data from wake1755 reused the SAME
single-step generator the model was SFT-coldstarted on (arith/percent/geometry/
rate/algebra, 1 op each). The SFT model solves those ~85-95% => GRPO reward
saturates at 1.0 (advantage ~0, no gradient) and DAPO dynamic-sampling drops the
acc==1 groups => ~all degenerate. The opposite failure of GSM8K (8% solve, too
hard).

Fix: MEDIUM difficulty = chain 2-3 of the primitive ops the SFT model already
knows individually (rate+rate, pct-of-pct, geometry+pct, two-step algebra, avg,
two-leg journey, profit, arithmetic series). Each requires holding an
intermediate result and combining => target ~40-60% solve rate => max gradient.

All answers are integers (clean \\boxed{} latex match, reward_fn v2).
EDA-Eval-PyAether 158 tasks are NOT used (pollution isolation 红线).
"""
from __future__ import annotations

import json
import random
import sys
from typing import Dict, List


def _gen_medium(rng: random.Random) -> Dict[str, str]:
    tpl = rng.choice([
        _two_leg, _pct_of_pct, _profit, _rect_scale, _algebra_2step,
        _avg_remaining, _age, _seq_sum, _discount_final, _combined_rate,
    ])
    return tpl(rng)


def _two_leg(rng: random.Random) -> Dict[str, str]:
    v1 = rng.randint(30, 90)
    t1 = rng.randint(2, 6)
    v2 = rng.randint(20, 70)
    t2 = rng.randint(2, 5)
    d1 = v1 * t1
    d2 = v2 * t2
    q = (f"A car travels at {v1} km/h for {t1} hours, then at {v2} km/h for "
         f"{t2} hours. What is the total distance traveled?")
    return {"question": q, "answer": str(d1 + d2)}


def _pct_of_pct(rng: random.Random) -> Dict[str, str]:
    # p1% of p2% of N, all integers.
    p1 = rng.choice([10, 20, 25, 50])
    p2 = rng.choice([10, 20, 25, 40, 50])
    # need N such that N*p1*p2/10000 is integer
    step = 10000 // (p1 * p2)
    k = rng.randint(2, 9)
    N = step * k
    r = N * p1 // 100
    r2 = r * p2 // 100
    q = (f"A store has {N} items. {p1}% of them are on sale, and {p2}% of those "
         f"on sale are discounted items. How many discounted items are there?")
    return {"question": q, "answer": str(r2)}


def _profit(rng: random.Random) -> Dict[str, str]:
    n = rng.randint(3, 40)
    c = rng.randint(4, 25)
    pct = rng.choice([10, 20, 25, 50, 75])
    total_cost = n * c
    profit = total_cost * pct // 100
    q = (f"A store buys {n} items at ${c} each and sells them at a {pct}% profit. "
         f"What is the total profit in dollars?")
    return {"question": q, "answer": str(profit)}


def _rect_scale(rng: random.Random) -> Dict[str, str]:
    pct = rng.choice([10, 20, 25, 50])
    # length must be divisible by 100/pct for integer new length
    base = 100 // pct if 100 % pct == 0 else 4
    L = base * rng.randint(2, 6)
    W = rng.randint(2, 15)
    newL = L * (100 + pct) // 100
    q = (f"A rectangle has length {L} cm and width {W} cm. If the length is "
         f"increased by {pct}%, what is the new area?")
    return {"question": q, "answer": str(newL * W)}


def _algebra_2step(rng: random.Random) -> Dict[str, str]:
    x = rng.randint(2, 20)
    a = rng.randint(2, 8)
    b = rng.randint(1, 15)
    c = a * (x + b)
    q = f"Solve for x: {a}(x + {b}) = {c}"
    return {"question": q, "answer": str(x)}


def _avg_remaining(rng: random.Random) -> Dict[str, str]:
    n = rng.randint(4, 10)
    # pick avg A and one value B such that sum is integer and remaining avg integer
    A = rng.randint(10, 80)
    B = rng.randint(1, A - 1)
    total = n * A
    # remaining avg = (n*A - B)/(n-1) must be integer
    rem = total - B
    while rem % (n - 1) != 0:
        B = rng.randint(1, A - 1)
        rem = total - B
    q = (f"The average of {n} numbers is {A}. If one of the numbers is {B}, "
         f"what is the average of the remaining {n - 1} numbers?")
    return {"question": q, "answer": str(rem // (n - 1))}


def _age(rng: random.Random) -> Dict[str, str]:
    A = rng.randint(6, 40)
    B = rng.randint(2, 25)
    C = rng.randint(2, 30)
    q = (f"Tom is {A} years old. Mary is {B} years older than Tom. In {C} years, "
         f"how old will Mary be?")
    return {"question": q, "answer": str(A + B + C)}


def _seq_sum(rng: random.Random) -> Dict[str, str]:
    n = rng.randint(3, 12)
    a1 = rng.randint(1, 20)
    d = rng.randint(1, 8)
    s = n * (2 * a1 + (n - 1) * d) // 2
    q = (f"An arithmetic sequence has first term {a1} and common difference {d}. "
         f"What is the sum of the first {n} terms?")
    return {"question": q, "answer": str(s)}


def _discount_final(rng: random.Random) -> Dict[str, str]:
    # price, D% off, then S% off, integer final price.
    price = rng.randint(20, 200) * 10  # multiple of 10
    d = rng.choice([10, 20, 25, 50])
    s = rng.choice([10, 20, 25, 50])
    p1 = price * (100 - d) // 100
    p2 = p1 * (100 - s) // 100
    q = (f"A jacket costs ${price}. It is first {d}% off, then an additional "
         f"{s}% off is applied. What is the final price?")
    return {"question": q, "answer": str(p2)}


def _combined_rate(rng: random.Random) -> Dict[str, str]:
    r1 = rng.randint(5, 30)
    r2 = rng.randint(5, 30)
    t = rng.randint(2, 8)
    q = (f"Pipe A fills at {r1} liters per hour and Pipe B fills at {r2} liters "
         f"per hour. Both pipes run together for {t} hours. How many liters are "
         f"filled in total?")
    return {"question": q, "answer": str((r1 + r2) * t)}


def build_medium_rl(output_path: str, math_n: int = 3000):
    rng = random.Random(20261215)
    math_problems = [_gen_medium(rng) for _ in range(math_n)]

    # Reuse the 20 simple code tasks (solvable, already have entry_point + tests).
    code_rows = []
    for line in open("rl_math_code_data_gsm8k.jsonl"):
        r = json.loads(line)
        if r["reward_model"].get("task_type") == "code":
            code_rows.append(r)

    records = []
    for p in math_problems:
        records.append({
            "prompt": [{"role": "user",
                        "content": f"Solve the following math problem step by step.\n\n{p['question']}"}],
            "reward_model": {
                "task_type": "math",
                "answer": p["answer"],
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
    print(f"Generated {len(records)} medium RL records ({n_math} math + {n_code} code) -> {output_path}")
    return records


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "rl_math_code_data_medium.jsonl"
    mn = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    build_medium_rl(out, mn)
