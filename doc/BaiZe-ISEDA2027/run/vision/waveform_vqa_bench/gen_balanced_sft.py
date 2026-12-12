#!/usr/bin/env python3
"""gen_balanced_sft.py -- Generate balanced SFT training data to fix answer distribution biases.

Root cause (2026-12-13 analysis):
  - freq_compare: 554/554 training items → B (100% bias). V2 divider questions have A.
  - period_compare: 324/324 → A (100% bias). No B questions in training or eval.
  - freq_ratio: only first<second (2:4, 2:6...). V2 has reversed (4:2, 5:1...).
  - duty_cycle: only 25/50/75. V2 has 30/40/60/70 etc.

This script generates balanced training data for these biased skills:
  - Two-clock with A > B (freq_compare→A, period_compare→B, freq_ratio reversed)
  - Clock divider (freq_compare→A, freq_ratio→N:1)
  - Diverse duty_cycle values (20,30,40,60,70,80)

Uses seed 7000+ to avoid overlap with eval bench (seed 42/142) and existing
training data (seed 5000).
"""
import json
import os
import random
from math import gcd
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
FIG_W, FIG_H, DPI = 8.0, 3.2, 110
X_DIVS = 10


def square_wave(n_cycles, duty=0.5, x_end=X_DIVS, n_pts=1000):
    period = x_end / n_cycles
    x = np.linspace(0, x_end, n_pts)
    phase = (x / period) % 1.0
    y = np.where(phase < duty, 1.0, 0.0)
    return x, y, period


def _base_ax(ax, title=None, ylabel=None):
    ax.set_xlim(0, X_DIVS)
    ax.set_xticks(range(0, X_DIVS + 1))
    ax.grid(True, which="major", color="#cccccc", linewidth=0.6, zorder=0)
    ax.grid(True, which="minor", color="#eeeeee", linewidth=0.3, zorder=0)
    ax.minorticks_on()
    ax.set_xlabel("time (div)")
    if ylabel:
        ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title, fontsize=10)
    ax.tick_params(labelsize=8)


def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=DPI)
    plt.close(fig)


def gen_two_clock_a_higher(rng):
    """Two clocks where A has MORE cycles (higher freq) than B.
    Fixes: freq_compare→A, period_compare→B, freq_ratio reversed."""
    na = rng.randint(4, 9)
    nb_options = [n for n in range(1, na) if n != na]
    nb = rng.choice(nb_options) if nb_options else max(1, na - 1)
    tag = "bal_ahigh_%02d_%02d" % (na, nb)
    xa, ya, _ = square_wave(na)
    xb, yb, _ = square_wave(nb)
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Two clocks", ylabel="logic")
    ax.step(xa, ya, where="post", color="#1f77b4", linewidth=1.8, label="A", zorder=3)
    ax.step(xb, yb, where="post", color="#d62728", linewidth=1.8, label="B", zorder=3)
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc="upper right")
    _save(fig, os.path.join(ROOT, img))
    g = gcd(na, nb)
    items = []
    items.append(dict(qid="bal-freqratio-ah-%02d%02d" % (na, nb),
                      level="L2", skill="freq_ratio", image=img,
                      question="What is the frequency ratio A:B? Answer as a reduced fraction like '2:1' or '1:3'.",
                      answer="%d:%d" % (na // g, nb // g), answer_type="frac", tolerance=0,
                      meta=dict(na=na, nb=nb)))
    items.append(dict(qid="bal-periodcmp-ah-%02d%02d" % (na, nb),
                      level="L2", skill="period_compare", image=img,
                      question="Which signal has the LONGER period, A or B? Answer with a single letter.",
                      answer="B", answer_type="choice", tolerance=0,
                      meta=dict(na=na, nb=nb)))
    items.append(dict(qid="bal-freqcmp-ah-%02d%02d" % (na, nb),
                      level="L2", skill="freq_compare", image=img,
                      question="Which signal has the HIGHER frequency, A or B? Answer with a single letter.",
                      answer="A", answer_type="choice", tolerance=0,
                      meta=dict(na=na, nb=nb)))
    return items


def gen_clock_divider(rng):
    """Clock divider: clk_in (A) has higher freq than clk_out (B).
    Fixes: freq_compare→A, freq_ratio→N:1."""
    div_ratio = rng.choice([2, 3, 4, 5])
    n_in = div_ratio * rng.randint(1, 3)
    if n_in > 9:
        n_in = div_ratio
    n_out = n_in // div_ratio
    tag = "bal_div_%02d_%02d" % (n_in, n_out)
    xa, ya, _ = square_wave(n_in)
    xb, yb, _ = square_wave(n_out)
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Clock divider (in / out)", ylabel="logic")
    ax.step(xa, ya, where="post", color="#1f77b4", linewidth=1.6, label="clk_in")
    ax.step(xb, yb, where="post", color="#d62728", linewidth=1.6, label="clk_out")
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc="upper right")
    _save(fig, os.path.join(ROOT, img))
    items = []
    items.append(dict(qid="bal-divratio-%02d-%02d" % (n_in, n_out),
                      level="L2", skill="freq_ratio", image=img,
                      question="What is the frequency ratio clk_in:clk_out? Answer as a reduced fraction like '2:1' or '3:1'.",
                      answer="%d:%d" % (div_ratio, 1), answer_type="frac", tolerance=0,
                      meta=dict(n_in=n_in, n_out=n_out, div_ratio=div_ratio)))
    items.append(dict(qid="bal-divcmp-%02d-%02d" % (n_in, n_out),
                      level="L2", skill="freq_compare", image=img,
                      question="Which signal has the HIGHER frequency, clk_in or clk_out? Answer with 'A' for clk_in or 'B' for clk_out.",
                      answer="A", answer_type="choice", tolerance=0,
                      meta=dict(n_in=n_in, n_out=n_out)))
    return items


def gen_two_clock_b_higher(rng):
    """Two clocks where B has MORE cycles (higher freq) than A.
    Keeps existing pattern but with more diverse ratios."""
    na = rng.randint(1, 5)
    nb = na * rng.choice([2, 3, 4])
    if nb > 9:
        nb = na * 2
    if nb == na:
        nb = na + 1
    tag = "bal_bhigh_%02d_%02d" % (na, nb)
    xa, ya, _ = square_wave(na)
    xb, yb, _ = square_wave(nb)
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Two clocks", ylabel="logic")
    ax.step(xa, ya, where="post", color="#1f77b4", linewidth=1.8, label="A", zorder=3)
    ax.step(xb, yb, where="post", color="#d62728", linewidth=1.8, label="B", zorder=3)
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc="upper right")
    _save(fig, os.path.join(ROOT, img))
    g = gcd(na, nb)
    items = []
    items.append(dict(qid="bal-freqratio-bh-%02d%02d" % (na, nb),
                      level="L2", skill="freq_ratio", image=img,
                      question="What is the frequency ratio A:B? Answer as a reduced fraction like '2:1' or '1:3'.",
                      answer="%d:%d" % (na // g, nb // g), answer_type="frac", tolerance=0,
                      meta=dict(na=na, nb=nb)))
    items.append(dict(qid="bal-periodcmp-bh-%02d%02d" % (na, nb),
                      level="L2", skill="period_compare", image=img,
                      question="Which signal has the LONGER period, A or B? Answer with a single letter.",
                      answer="A", answer_type="choice", tolerance=0,
                      meta=dict(na=na, nb=nb)))
    items.append(dict(qid="bal-freqcmp-bh-%02d%02d" % (na, nb),
                      level="L2", skill="freq_compare", image=img,
                      question="Which signal has the HIGHER frequency, A or B? Answer with a single letter.",
                      answer="B", answer_type="choice", tolerance=0,
                      meta=dict(na=na, nb=nb)))
    return items


def gen_diverse_duty(rng):
    """Single clock with diverse duty cycle values (not just 25/50/75)."""
    duty_pct = rng.choice([20, 30, 40, 60, 70, 80])
    duty = duty_pct / 100.0
    n = rng.randint(3, 9)
    tag = "bal_duty_%03d_%02d" % (duty_pct, n)
    x, y, _ = square_wave(n, duty)
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Signal: clk", ylabel="logic")
    ax.step(x, y, where="post", color="#1f77b4", linewidth=1.8, label="clk", zorder=3)
    ax.set_ylim(-0.4, 1.4)
    _save(fig, os.path.join(ROOT, img))
    items = []
    items.append(dict(qid="bal-duty-%03d-%02d" % (duty_pct, n),
                      level="L2", skill="duty_cycle", image=img,
                      question="What is the duty cycle of the clock, as a percentage (integer)?",
                      answer=duty_pct, answer_type="int", tolerance=5,
                      meta=dict(duty=duty, duty_pct=duty_pct, cycles=n)))
    items.append(dict(qid="bal-highfrac-%03d-%02d" % (duty_pct, n),
                      level="L2", skill="high_time_fraction", image=img,
                      question="What fraction of the time is the signal HIGH? Answer as a decimal (e.g. 0.5).",
                      answer=round(duty, 2), answer_type="float", tolerance=0.06,
                      meta=dict(duty=duty, cycles=n)))
    return items


def main():
    ap = __import__("argparse").ArgumentParser()
    ap.add_argument("--n", type=int, default=500, help="Target number of items")
    ap.add_argument("--seed", type=int, default=7000, help="RNG seed (7000, avoids eval 42/142 and train 5000)")
    ap.add_argument("--out", default=os.path.join(ROOT, "balanced_sft_data.jsonl"))
    args = ap.parse_args()

    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    rng = random.Random(args.seed)
    all_items = []
    seen_qids = set()
    guard = 0

    scenarios = [
        (gen_two_clock_a_higher, 1.0),
        (gen_two_clock_b_higher, 1.0),
        (gen_clock_divider, 1.0),
        (gen_diverse_duty, 1.0),
    ]
    weights = [w for _, w in scenarios]
    total_w = sum(weights)

    while len(all_items) < args.n and guard < args.n * 10:
        guard += 1
        r = rng.random() * total_w
        cum = 0
        for scn, w in scenarios:
            cum += w
            if r <= cum:
                break
        try:
            got = scn(rng)
            for it in got:
                qid = it["qid"]
                if qid in seen_qids:
                    continue
                seen_qids.add(qid)
                all_items.append(it)
        except Exception as e:
            print("[gen_balanced] scenario %s failed: %s" % (scn.__name__, e))

    all_items = all_items[:args.n]
    with open(args.out, "w") as f:
        for it in all_items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")

    by_skill = Counter(it["skill"] for it in all_items)
    print("[gen_balanced] wrote %d items to %s" % (len(all_items), args.out))
    print("[gen_balanced] by_skill:", dict(by_skill))

    for skill in ["freq_compare", "period_compare", "freq_ratio", "duty_cycle", "high_time_fraction"]:
        items_s = [it for it in all_items if it["skill"] == skill]
        if items_s:
            answers = [str(it["answer"]) for it in items_s]
            c = Counter(answers)
            print("  %s: n=%d dist=%s" % (skill, len(items_s), dict(c)))


if __name__ == "__main__":
    main()
