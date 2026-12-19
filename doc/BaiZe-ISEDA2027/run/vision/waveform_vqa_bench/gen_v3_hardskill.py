#!/usr/bin/env python3
"""gen_v3_hardskill.py -- Generate expanded V3 eval set with more hard-skill questions.

Targets underrepresented hard skills:
  glitch_position (6 -> 20+), protocol_ack (20 -> 40+),
  amplitude_pp (23 -> 40+), duty_cycle (37 -> 50+)

Uses seed 789 (distinct from gen.py seed=42 and gen_expand.py seed=142).
Outputs bench_v3.jsonl = bench_v2.jsonl + new V3- items.
Anti-cheat: answers NEVER in PNG metadata. Fixed seed => reproducible.
"""
import argparse
import json
import os
import random
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

FIG_W, FIG_H, DPI = 8.0, 3.2, 110
X_DIVS = 10
ROOT = os.path.dirname(os.path.abspath(__file__))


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


def square_wave(n_cycles, duty=0.5, x_end=X_DIVS, n_pts=1000):
    period = x_end / n_cycles
    x = np.linspace(0, x_end, n_pts)
    phase = (x / period) % 1.0
    y = np.where(phase < duty, 1.0, 0.0)
    return x, y, period


def step_plot(ax, x, y, color="#1f77b4", label=None, lw=1.8):
    ax.step(x, y, where="post", color=color, linewidth=lw, label=label, zorder=3)
    if label:
        ax.legend(fontsize=8, loc="upper right")


def gen_glitch_position(rng):
    n = rng.randint(4, 10)
    glitch_cycle = rng.randint(1, max(2, n - 1))
    glitch_width = rng.choice([0.1, 0.15, 0.2, 0.25, 0.3])
    period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000)
    phase = (x / period) % 1.0
    y = np.where(phase < 0.5, 1.0, 0.0)
    g0 = glitch_cycle * period + rng.uniform(0.55, 0.75) * period
    g1 = g0 + glitch_width * period
    mask = (x >= g0) & (x < g1)
    y[mask] = 1.0
    tag = "V3-glp-%02d-%02d-%03d" % (n, glitch_cycle, int(glitch_width * 100))
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Signal: data", ylabel="logic")
    step_plot(ax, x, y, label="data")
    ax.set_ylim(-0.4, 1.4)
    _save(fig, os.path.join(ROOT, img))
    return [dict(qid="V3-L3-glp-%02d-%02d-%03d" % (n, glitch_cycle, int(glitch_width * 100)),
                 level="L3", skill="glitch_position", image=img,
                 question="In which cycle number (counting from 1) does the glitch occur? Answer with an integer.",
                 answer=glitch_cycle, answer_type="int", tolerance=1,
                 meta=dict(glitch_cycle=glitch_cycle, n=n, glitch_width=glitch_width))]


def gen_glitch_position_noisier(rng):
    """Glitch with more noise signals around to make position harder to identify."""
    n = rng.randint(5, 10)
    glitch_cycle = rng.randint(2, max(3, n - 1))
    glitch_width = rng.choice([0.08, 0.1, 0.12, 0.15, 0.2])
    duty = rng.choice([0.3, 0.4, 0.5, 0.6, 0.7])
    period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000)
    phase = (x / period) % 1.0
    y = np.where(phase < duty, 1.0, 0.0)
    g0 = glitch_cycle * period + rng.uniform(0.5, 0.8) * period
    g1 = g0 + glitch_width * period
    mask = (x >= g0) & (x < g1)
    y[mask] = 1.0
    tag = "V3-gln-%02d-%02d-%03d-%03d" % (n, glitch_cycle, int(glitch_width * 100), int(duty * 100))
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Signal: data", ylabel="logic")
    step_plot(ax, x, y, label="data")
    ax.set_ylim(-0.4, 1.4)
    _save(fig, os.path.join(ROOT, img))
    return [dict(qid="V3-L3-gln-%02d-%02d-%03d-%03d" % (n, glitch_cycle, int(glitch_width * 100), int(duty * 100)),
                 level="L3", skill="glitch_position", image=img,
                 question="In which cycle number (counting from 1) does the glitch occur? Answer with an integer.",
                 answer=glitch_cycle, answer_type="int", tolerance=1,
                 meta=dict(glitch_cycle=glitch_cycle, n=n, glitch_width=glitch_width, duty=duty))]


def gen_protocol_ack_varied(rng):
    """Varied valid/ready with more cycles and complex patterns."""
    n = rng.randint(4, 10)
    period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000)
    valid_pat = []
    ready_pat = []
    ack = 0
    for cyc in range(n):
        v = rng.choice([1, 1, 1, 1, 0])
        r = rng.choice([1, 1, 0, 0]) if v else rng.choice([0, 0, 0, 1])
        valid_pat.append(v)
        ready_pat.append(r)
        if v and r:
            ack += 1
    valid = np.zeros_like(x)
    ready = np.zeros_like(x)
    for cyc in range(n):
        x0 = cyc * period
        x1 = (cyc + 1) * period
        mask = (x >= x0) & (x < x1)
        valid[mask] = valid_pat[cyc]
        ready[mask] = ready_pat[cyc]
    tag = "V3-pro-%02d-%d" % (n, ack)
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="valid / ready handshake", ylabel="logic")
    ax.step(x, valid, where="post", color="#1f77b4", linewidth=1.6, label="valid")
    ax.step(x, ready, where="post", color="#2ca02c", linewidth=1.6, label="ready")
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc="upper right")
    _save(fig, os.path.join(ROOT, img))
    return [dict(qid="V3-L3-pro-%02d-%d" % (n, ack),
                 level="L3", skill="protocol_ack", image=img,
                 question="A transfer succeeds when BOTH valid and ready are HIGH in the same cycle. How many successful transfers occur? Answer with an integer.",
                 answer=ack, answer_type="int", tolerance=0,
                 meta=dict(n=n, ack=ack, valid_pat=valid_pat, ready_pat=ready_pat))]


def gen_protocol_ack_3signal(rng):
    """3-signal protocol: valid/ready + data_valid for harder reasoning."""
    n = rng.randint(4, 9)
    period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000)
    valid_pat = []
    ready_pat = []
    data_v_pat = []
    ack = 0
    for cyc in range(n):
        v = rng.choice([1, 1, 0])
        r = rng.choice([1, 0]) if v else rng.choice([0, 1])
        dv = rng.choice([1, 0]) if (v and r) else rng.choice([0, 0, 1])
        valid_pat.append(v)
        ready_pat.append(r)
        data_v_pat.append(dv)
        if v and r and dv:
            ack += 1
    valid = np.zeros_like(x)
    ready = np.zeros_like(x)
    data_v = np.zeros_like(x)
    for cyc in range(n):
        x0 = cyc * period
        x1 = (cyc + 1) * period
        mask = (x >= x0) & (x < x1)
        valid[mask] = valid_pat[cyc]
        ready[mask] = ready_pat[cyc]
        data_v[mask] = data_v_pat[cyc]
    tag = "V3-pr3-%02d-%d" % (n, ack)
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, 4.5), dpi=DPI)
    _base_ax(ax, title="3-signal handshake: valid / ready / data_valid", ylabel="logic")
    ax.step(x, valid, where="post", color="#1f77b4", linewidth=1.5, label="valid")
    ax.step(x, ready, where="post", color="#2ca02c", linewidth=1.5, label="ready")
    ax.step(x, data_v, where="post", color="#d62728", linewidth=1.5, label="data_valid")
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=7, loc="upper right")
    _save(fig, os.path.join(ROOT, img))
    return [dict(qid="V3-L3-pr3-%02d-%d" % (n, ack),
                 level="L3", skill="protocol_ack", image=img,
                 question="A data transfer completes only when ALL THREE signals (valid, ready, data_valid) are HIGH in the same cycle. How many complete data transfers occur? Answer with an integer.",
                 answer=ack, answer_type="int", tolerance=0,
                 meta=dict(n=n, ack=ack, valid_pat=valid_pat, ready_pat=ready_pat, data_v_pat=data_v_pat))]


def gen_amplitude_pp_analog(rng):
    """Analog signal (sine/triangle) with offset for harder pp measurement."""
    wave_type = rng.choice(["sine", "triangle"])
    n = rng.randint(2, 7)
    v_offset = rng.choice([-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5])
    amp = rng.choice([0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    x = np.linspace(0, X_DIVS, 1000)
    if wave_type == "sine":
        y = v_offset + amp * np.sin(2 * np.pi * n * x / X_DIVS)
    else:
        y = v_offset + amp * (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * n * x / X_DIVS))
    tag = "V3-app-%s-%02d-%03d-%03d" % (wave_type[:3], n, int(amp * 10), int(v_offset * 10))
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Analog signal: v(t)", ylabel="volts (div)")
    ax.plot(x, y, color="#2ca02c", linewidth=1.8, zorder=3)
    ax.axhline(0, color="#888", linewidth=0.6)
    y_min = v_offset - amp
    y_max = v_offset + amp
    ax.set_ylim(min(y_min - 1, -4.5), max(y_max + 1, 4.5))
    _save(fig, os.path.join(ROOT, img))
    pp = round(2 * amp, 2)
    return [dict(qid="V3-L2-app-%s-%02d-%03d-%03d" % (wave_type[:3], n, int(amp * 10), int(v_offset * 10)),
                 level="L2", skill="amplitude_pp", image=img,
                 question="What is the peak-to-peak amplitude of the signal, in grid divisions? Answer with a number.",
                 answer=pp, answer_type="float", tolerance=0.5,
                 meta=dict(wave_type=wave_type, amp=amp, v_offset=v_offset, pp=pp))]


def gen_amplitude_pp_square(rng):
    """Square wave with non-standard voltage levels for pp measurement."""
    n = rng.randint(2, 7)
    v_low = rng.choice([-2.0, -1.5, -1.0, -0.5, 0.0, 0.5])
    v_high = rng.choice([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5])
    if v_high <= v_low:
        v_high = v_low + 1.5
    duty = rng.choice([0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    x, y_base, _ = square_wave(n, duty)
    y = np.where(y_base > 0.5, v_high, v_low)
    tag = "V3-aps-%02d-%03d-%03d" % (n, int(v_high * 10), int(v_low * 10))
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Signal: v(t)", ylabel="volts (div)")
    ax.step(x, y, where="post", color="#1f77b4", linewidth=1.8, label="v(t)")
    ax.set_ylim(v_low - 1, v_high + 1)
    _save(fig, os.path.join(ROOT, img))
    pp = round(v_high - v_low, 2)
    return [dict(qid="V3-L2-aps-%02d-%03d-%03d" % (n, int(v_high * 10), int(v_low * 10)),
                 level="L2", skill="amplitude_pp", image=img,
                 question="What is the peak-to-peak amplitude in grid divisions? Answer with a number.",
                 answer=pp, answer_type="float", tolerance=0.5,
                 meta=dict(v_high=v_high, v_low=v_low, pp=pp, duty=duty))]


def gen_duty_cycle_varied(rng):
    """Non-standard duty cycles with varied cycle counts."""
    n = rng.randint(2, 10)
    duty = rng.choice([0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9])
    x, y, period = square_wave(n, duty)
    tag = "V3-dc-%02d-%03d" % (n, int(duty * 100))
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Signal: clk", ylabel="logic")
    step_plot(ax, x, y, label="clk")
    ax.set_ylim(-0.4, 1.4)
    _save(fig, os.path.join(ROOT, img))
    return [dict(qid="V3-L2-dc-%02d-%03d" % (n, int(duty * 100)),
                 level="L2", skill="duty_cycle", image=img,
                 question="What is the duty cycle of the clock, as a percentage (integer)?",
                 answer=int(round(duty * 100)), answer_type="int", tolerance=5,
                 meta=dict(cycles=n, duty=duty))]


def gen_duty_cycle_multi(rng):
    """Multi-signal with different duty cycles for comparison."""
    n = rng.randint(3, 8)
    duty1 = rng.choice([0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    duty2 = rng.choice([0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    while duty2 == duty1:
        duty2 = rng.choice([0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    x1, y1, _ = square_wave(n, duty1)
    x2, y2, _ = square_wave(n, duty2)
    tag = "V3-dcm-%02d-%03d-%03d" % (n, int(duty1 * 100), int(duty2 * 100))
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Two clocks: clk_a / clk_b", ylabel="logic")
    ax.step(x1, y1, where="post", color="#1f77b4", linewidth=1.6, label="clk_a")
    ax.step(x2, y2, where="post", color="#d62728", linewidth=1.6, label="clk_b")
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc="upper right")
    _save(fig, os.path.join(ROOT, img))
    return [dict(qid="V3-L2-dcm-%02d-%03d-%03d" % (n, int(duty1 * 100), int(duty2 * 100)),
                 level="L2", skill="duty_cycle", image=img,
                 question="What is the duty cycle of clk_a (the blue signal), as a percentage (integer)?",
                 answer=int(round(duty1 * 100)), answer_type="int", tolerance=5,
                 meta=dict(cycles=n, duty1=duty1, duty2=duty2))]


SCENARIOS = [
    (gen_glitch_position, 15),
    (gen_glitch_position_noisier, 10),
    (gen_protocol_ack_varied, 12),
    (gen_protocol_ack_3signal, 8),
    (gen_amplitude_pp_analog, 10),
    (gen_amplitude_pp_square, 10),
    (gen_duty_cycle_varied, 8),
    (gen_duty_cycle_multi, 7),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200, help="Target new items")
    ap.add_argument("--seed", type=int, default=789)
    ap.add_argument("--out", default=os.path.join(ROOT, "bench_v3.jsonl"))
    args = ap.parse_args()

    rng = random.Random(args.seed)
    all_items = []
    seen_qids = set()

    weighted = []
    for scn, w in SCENARIOS:
        weighted.extend([scn] * w)

    guard = 0
    while len(all_items) < args.n and guard < args.n * 15:
        guard += 1
        scn = rng.choice(weighted)
        try:
            got = scn(rng)
            for it in got:
                qid = it["qid"]
                if qid in seen_qids:
                    continue
                seen_qids.add(qid)
                all_items.append(it)
        except Exception as e:
            print("[gen_v3] scenario %s failed: %s" % (scn.__name__, e), flush=True)

    all_items = all_items[:args.n]

    v2_path = os.path.join(ROOT, "bench_v2.jsonl")
    merged = []
    if os.path.exists(v2_path):
        with open(v2_path) as f:
            for line in f:
                line = line.strip()
                if line:
                    it = json.loads(line)
                    if it["qid"] not in seen_qids:
                        merged.append(it)
                        seen_qids.add(it["qid"])
    merged.extend(all_items)
    all_items = merged

    with open(args.out, "w") as f:
        for it in all_items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")

    by_level = Counter(it["level"] for it in all_items)
    by_skill = Counter(it["skill"] for it in all_items)
    print("[gen_v3] wrote %d items to %s" % (len(all_items), args.out))
    print("[gen_v3] by level:", dict(by_level))
    print("[gen_v3] by skill:", dict(by_skill))
    print("[gen_v3] unique images:", len(set(it["image"] for it in all_items)))

    hard_skills = ["glitch_position", "protocol_ack", "amplitude_pp", "duty_cycle"]
    print("[gen_v3] hard skill counts:")
    for sk in hard_skills:
        print("  %s: %d" % (sk, by_skill.get(sk, 0)))


if __name__ == "__main__":
    main()
