#!/usr/bin/env python3
"""gen.py -- Synthetic waveform VQA benchmark generator (Stage 1).

Produces deterministic waveform PNGs + JSONL QA pairs with ground truth computed
directly from generation parameters (no LLM in the loop).  Coverage:
  L1 perception: cycle_count, rise_edge_count, fall_edge_count, amplitude_read,
        amplitude_pp, period_read
  L2 understanding: duty_cycle, freq_ratio, period_compare, freq_compare,
        high_time_fraction
  L3 reasoning: counter_final_value, counter_hex, glitch_detect, glitch_position,
        delay_measure, setup_violation, protocol_ack

Anti-cheat: answers are NEVER written into PNG metadata.  Fixed RNG seed =>
reproducible.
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


def scenario_single_clock(rng):
    n = rng.randint(3, 9)
    duty = rng.choice([0.25, 0.5, 0.75])
    x, y, period = square_wave(n, duty)
    img = os.path.join("assets", "single_clock_%02d.png" % n)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Signal: clk", ylabel="logic")
    step_plot(ax, x, y, label="clk")
    ax.set_ylim(-0.4, 1.4)
    _save(fig, os.path.join(ROOT, img))
    items = []
    items.append(dict(qid="L1-cycle-%02d" % n, level="L1", skill="cycle_count",
                      image=img,
                      question="How many complete clock cycles are shown in the waveform?",
                      answer=n, answer_type="int", tolerance=0,
                      meta=dict(cycles=n, duty=duty)))
    items.append(dict(qid="L1-rise-%02d" % n, level="L1", skill="rise_edge_count",
                      image=img,
                      question="How many rising edges does the signal have?",
                      answer=n, answer_type="int", tolerance=0, meta=dict(cycles=n)))
    items.append(dict(qid="L1-fall-%02d" % n, level="L1", skill="fall_edge_count",
                      image=img,
                      question="How many falling edges does the signal have?",
                      answer=n, answer_type="int", tolerance=0, meta=dict(cycles=n)))
    items.append(dict(qid="L2-duty-%02d" % n, level="L2", skill="duty_cycle",
                      image=img,
                      question="What is the duty cycle of the clock, as a percentage (integer)?",
                      answer=int(round(duty * 100)), answer_type="int", tolerance=5,
                      meta=dict(duty=duty)))
    items.append(dict(qid="L2-highfrac-%02d" % n, level="L2", skill="high_time_fraction",
                      image=img,
                      question="What fraction of the time is the signal HIGH? Answer as a decimal (e.g. 0.5).",
                      answer=round(duty, 2), answer_type="float", tolerance=0.06,
                      meta=dict(duty=duty)))
    return items


def scenario_two_clock(rng):
    na = rng.randint(2, 4)
    nb = na * rng.choice([2, 3])
    if nb > 9:
        nb = na * 2
    if nb > 9:
        nb = na
    xa, ya, _ = square_wave(na)
    xb, yb, _ = square_wave(nb)
    img = os.path.join("assets", "two_clock_%02d_%02d.png" % (na, nb))
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Two clocks", ylabel="logic")
    step_plot(ax, xa, ya, color="#1f77b4", label="A")
    step_plot(ax, xb, yb, color="#d62728", label="B")
    ax.set_ylim(-0.4, 1.4)
    _save(fig, os.path.join(ROOT, img))
    items = []
    items.append(dict(qid="L2-freqratio-%02d%02d" % (na, nb), level="L2",
                      skill="freq_ratio", image=img,
                      question="What is the frequency ratio A:B? Answer as a reduced fraction like '2:1' or '1:3'.",
                      answer="%d:%d" % (na, nb), answer_type="frac", tolerance=0,
                      meta=dict(na=na, nb=nb)))
    items.append(dict(qid="L2-periodcmp-%02d%02d" % (na, nb), level="L2",
                      skill="period_compare", image=img,
                      question="Which signal has the LONGER period, A or B? Answer with a single letter.",
                      answer="A", answer_type="choice", tolerance=0,
                      meta=dict(na=na, nb=nb)))
    items.append(dict(qid="L2-freqcmp-%02d%02d" % (na, nb), level="L2",
                      skill="freq_compare", image=img,
                      question="Which signal has the HIGHER frequency, A or B? Answer with a single letter.",
                      answer="B", answer_type="choice", tolerance=0,
                      meta=dict(na=na, nb=nb)))
    return items


def scenario_analog_sine(rng):
    n = rng.randint(2, 7)
    amp = rng.choice([1.0, 1.5, 2.0, 2.5, 3.0])
    x = np.linspace(0, X_DIVS, 1000)
    y = amp * np.sin(2 * np.pi * n * x / X_DIVS)
    img = os.path.join("assets", "sine_%02d.png" % n)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Analog signal: v(t)", ylabel="volts (div)")
    ax.plot(x, y, color="#2ca02c", linewidth=1.8, zorder=3)
    ax.axhline(0, color="#888", linewidth=0.6)
    ax.set_ylim(-4, 4)
    _save(fig, os.path.join(ROOT, img))
    items = []
    items.append(dict(qid="L1-amp-%02d" % n, level="L1", skill="amplitude_read",
                      image=img,
                      question="What is the peak amplitude of the sine wave, in grid divisions? Answer with a number.",
                      answer=amp, answer_type="float", tolerance=0.3,
                      meta=dict(amp=amp, cycles=n)))
    items.append(dict(qid="L1-amp-pp-%02d" % n, level="L1", skill="amplitude_pp",
                      image=img,
                      question="What is the peak-to-peak amplitude in grid divisions? Answer with a number.",
                      answer=round(2 * amp, 2), answer_type="float", tolerance=0.5,
                      meta=dict(amp=amp)))
    items.append(dict(qid="L1-cyclesine-%02d" % n, level="L1", skill="cycle_count",
                      image=img,
                      question="How many complete cycles of the sine wave are shown?",
                      answer=n, answer_type="int", tolerance=0, meta=dict(cycles=n)))
    items.append(dict(qid="L2-periodsine-%02d" % n, level="L2", skill="period_read",
                      image=img,
                      question="What is the period of the sine wave, in grid divisions? Answer with a number.",
                      answer=round(X_DIVS / n, 2), answer_type="float", tolerance=0.4,
                      meta=dict(cycles=n)))
    return items


def scenario_counter(rng):
    bits = rng.choice([3, 4])
    n_cycles = rng.randint(bits + 1, 2 * bits + 2)
    period = X_DIVS / n_cycles
    clk_x, clk_y, _ = square_wave(n_cycles)
    bit_signals = []
    for b in range(bits):
        bx = np.linspace(0, X_DIVS, 1000)
        by = np.zeros_like(bx)
        for cyc in range(n_cycles + 1):
            val = (cyc % (1 << bits)) >> b & 1
            x0 = cyc * period
            x1 = (cyc + 1) * period
            mask = (bx >= x0) & (bx < x1)
            by[mask] = val
        bit_signals.append((bx, by))
    final_val = n_cycles % (1 << bits)
    img = os.path.join("assets", "counter_%dbit_%02d.png" % (bits, n_cycles))
    fig, axes = plt.subplots(bits + 1, 1, figsize=(FIG_W, 2.0 + 0.7 * bits),
                             dpi=DPI, sharex=True)
    ax = axes[0]
    _base_ax(ax, title="clk", ylabel="clk")
    ax.step(clk_x, clk_y, where="post", color="#1f77b4", linewidth=1.6)
    ax.set_ylim(-0.4, 1.4)
    for b in range(bits):
        ax = axes[b + 1]
        bx, by = bit_signals[b]
        _base_ax(ax, title="q%d" % b, ylabel="q%d" % b)
        ax.step(bx, by, where="post", color="#9467bd", linewidth=1.6)
        ax.set_ylim(-0.4, 1.4)
    axes[-1].set_xlabel("time (div)")
    _save(fig, os.path.join(ROOT, img))
    items = []
    items.append(dict(qid="L3-counter-%02d" % n_cycles, level="L3",
                      skill="counter_final_value", image=img,
                      question="This is a %d-bit binary counter (q0=LSB, q%d=MSB) clocked by clk, incrementing by 1 each rising edge from 0. What is the final counter value in DECIMAL after all %d cycles?" % (bits, bits - 1, n_cycles),
                      answer=final_val, answer_type="int", tolerance=0,
                      meta=dict(bits=bits, n_cycles=n_cycles, final=final_val)))
    items.append(dict(qid="L3-counter-hex-%02d" % n_cycles, level="L3",
                      skill="counter_hex", image=img,
                      question="What is the final counter value in HEXADECIMAL (e.g. 0x5)? Use the 0x prefix.",
                      answer="0x%x" % final_val, answer_type="hex", tolerance=0,
                      meta=dict(bits=bits, n_cycles=n_cycles, final=final_val)))
    return items


def scenario_glitch(rng):
    n = rng.randint(4, 8)
    glitch_cycle = rng.randint(1, n - 1)
    has_glitch = rng.choice([True, False])
    period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000)
    phase = (x / period) % 1.0
    y = np.where(phase < 0.5, 1.0, 0.0)
    if has_glitch:
        g0 = glitch_cycle * period + 0.62 * period
        g1 = glitch_cycle * period + 0.78 * period
        mask = (x >= g0) & (x < g1)
        y[mask] = 1.0
    img = os.path.join("assets", "glitch_%02d_%d.png" % (n, int(has_glitch)))
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Signal: data", ylabel="logic")
    ax.step(x, y, where="post", color="#1f77b4", linewidth=1.8, label="data")
    ax.set_ylim(-0.4, 1.4)
    _save(fig, os.path.join(ROOT, img))
    items = []
    items.append(dict(qid="L3-glitch-%02d" % n, level="L3", skill="glitch_detect",
                      image=img,
                      question="Does the signal contain a glitch (a narrow unexpected pulse that breaks the regular pattern)? Answer yes or no.",
                      answer="yes" if has_glitch else "no", answer_type="choice",
                      tolerance=0,
                      meta=dict(has_glitch=has_glitch, glitch_cycle=glitch_cycle)))
    if has_glitch:
        items.append(dict(qid="L3-glitchpos-%02d" % n, level="L3",
                          skill="glitch_position", image=img,
                          question="In which cycle number (counting from 1) does the glitch occur? Answer with an integer.",
                          answer=glitch_cycle, answer_type="int", tolerance=1,
                          meta=dict(glitch_cycle=glitch_cycle)))
    return items


def scenario_delay(rng):
    n = rng.randint(3, 6)
    delay_div = rng.choice([0.2, 0.4, 0.6, 0.8, 1.0, 1.2])
    period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000)
    phase_clk = (x / period) % 1.0
    clk = np.where(phase_clk < 0.5, 1.0, 0.0)
    data = np.zeros_like(x)
    for cyc in range(n + 1):
        edge = cyc * period + delay_div
        val = cyc % 2
        mask = x >= edge
        data[mask] = val
    img = os.path.join("assets", "delay_%02d_%d.png" % (n, int(delay_div * 10)))
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="clk / data (propagation delay)", ylabel="logic")
    ax.step(x, clk, where="post", color="#1f77b4", linewidth=1.6, label="clk")
    ax.step(x, data, where="post", color="#d62728", linewidth=1.6, label="data")
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc="upper right")
    _save(fig, os.path.join(ROOT, img))
    threshold = 0.3
    violated = delay_div < threshold
    items = []
    items.append(dict(qid="L3-delay-%02d" % n, level="L3", skill="delay_measure",
                      image=img,
                      question="The data signal changes a fixed delay after each rising edge of clk. What is the propagation delay, in grid divisions? Answer with a number.",
                      answer=round(delay_div, 2), answer_type="float", tolerance=0.2,
                      meta=dict(delay_div=delay_div, n=n)))
    items.append(dict(qid="L3-setup-%02d" % n, level="L3", skill="setup_violation",
                      image=img,
                      question="Setup time requires data to be stable for at least 0.3 divisions after the clock rising edge before it may change. Is there a setup-time violation? Answer yes or no.",
                      answer="yes" if violated else "no", answer_type="choice",
                      tolerance=0, meta=dict(delay_div=delay_div, violated=violated)))
    return items


def scenario_protocol(rng):
    n = rng.randint(3, 6)
    period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000)
    valid = np.zeros_like(x)
    ready = np.zeros_like(x)
    ack = 0
    for cyc in range(n):
        x0 = cyc * period
        x1 = (cyc + 1) * period
        r = rng.choice([1, 1, 0])
        mask = (x >= x0) & (x < x1)
        valid[mask] = 1
        ready[mask] = r
        if 1 and r:
            ack += 1
    img = os.path.join("assets", "proto_%02d.png" % n)
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="valid / ready handshake", ylabel="logic")
    ax.step(x, valid, where="post", color="#1f77b4", linewidth=1.6, label="valid")
    ax.step(x, ready, where="post", color="#2ca02c", linewidth=1.6, label="ready")
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc="upper right")
    _save(fig, os.path.join(ROOT, img))
    items = []
    items.append(dict(qid="L3-proto-%02d" % n, level="L3", skill="protocol_ack",
                      image=img,
                      question="A transfer succeeds when BOTH valid and ready are HIGH in the same cycle. How many successful transfers occur? Answer with an integer.",
                      answer=ack, answer_type="int", tolerance=0, meta=dict(n=n, ack=ack)))
    return items


SCENARIOS = [
    scenario_single_clock, scenario_two_clock, scenario_analog_sine,
    scenario_counter, scenario_glitch, scenario_delay, scenario_protocol,
]

# weights so L1/L2/L3 are roughly balanced (L1/L2 scenarios produce more
# items per call, so they need a modest boost; L3 scenarios are weighted down)
WEIGHTS = {
    scenario_single_clock: 4,
    scenario_two_clock: 4,
    scenario_analog_sine: 3,
    scenario_counter: 3,
    scenario_glitch: 3,
    scenario_delay: 3,
    scenario_protocol: 2,
}
_WSCEN = []
for _s in SCENARIOS:
    _WSCEN.extend([_s] * WEIGHTS[_s])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=120)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default=os.path.join(ROOT, "bench.jsonl"))
    ap.add_argument("--assets-dir", default=os.path.join(ROOT, "assets"))
    args = ap.parse_args()
    os.makedirs(args.assets_dir, exist_ok=True)
    rng = random.Random(args.seed)
    all_items = []
    guard = 0
    while len(all_items) < args.n and guard < args.n * 5:
        guard += 1
        scn = rng.choice(_WSCEN)
        try:
            got = scn(rng)
            all_items.extend(got)
            print("[gen] %s -> %d items (total %d/%d)" % (scn.__name__, len(got), len(all_items), args.n), flush=True)
        except Exception as e:
            print("[gen] scenario %s failed: %s" % (scn.__name__, e), flush=True)
    all_items = all_items[:args.n]
    seen = set()
    dedup = []
    for it in all_items:
        qid = it["qid"]
        if qid in seen:
            qid = qid + "x%d" % guard
            it = dict(it, qid=qid)
        seen.add(qid)
        dedup.append(it)
    all_items = dedup
    with open(args.out, "w") as f:
        for it in all_items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    by_level = Counter(it["level"] for it in all_items)
    by_skill = Counter(it["skill"] for it in all_items)
    print("[gen] wrote %d items to %s" % (len(all_items), args.out))
    print("[gen] by level:", dict(by_level))
    print("[gen] by skill:", dict(by_skill))
    print("[gen] unique images:", len(set(it["image"] for it in all_items)))


if __name__ == "__main__":
    main()
