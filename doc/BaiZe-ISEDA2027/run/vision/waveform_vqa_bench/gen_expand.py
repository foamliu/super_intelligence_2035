#!/usr/bin/env python3
"""gen_expand.py -- Expanded waveform VQA benchmark generator (300+ items).

Extends gen.py with:
  - Wider parameter ranges for existing scenarios
  - New scenario types targeting hard skills (duty_cycle, amplitude_read, protocol_ack)
  - Unique qids prefixed "V2-" to avoid collision with original 120 items

New scenarios:
  scenario_duty_varied   : non-standard duty cycles (0.1-0.9) -> duty_cycle, high_time_fraction
  scenario_triangle_wave : triangle wave -> amplitude_read, amplitude_pp, period_read
  scenario_square_amp    : square wave with voltage levels -> amplitude_read, amplitude_pp
  scenario_protocol_varied : varied valid/ready patterns -> protocol_ack
  scenario_pulse_width   : single/few pulses -> delay_measure, duty_cycle
  scenario_counter_updown: up/down counter -> counter_final_value, counter_hex
  scenario_multi_clock_delay : 3+ signals with delays -> delay_measure, setup_violation
  scenario_clock_divider : clock divider circuit -> freq_ratio, freq_compare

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


def scenario_duty_varied(rng):
    """Non-standard duty cycles to test duty_cycle / high_time_fraction."""
    n = rng.randint(3, 10)
    duty = rng.choice([0.1, 0.2, 0.3, 0.4, 0.6, 0.7, 0.8, 0.9])
    x, y, period = square_wave(n, duty)
    tag = "V2-dutyv-%02d-%03d" % (n, int(duty * 100))
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Signal: clk", ylabel="logic")
    step_plot(ax, x, y, label="clk")
    ax.set_ylim(-0.4, 1.4)
    _save(fig, os.path.join(ROOT, img))
    items = []
    items.append(dict(qid="V2-L2-duty-%02d-%03d" % (n, int(duty * 100)),
                      level="L2", skill="duty_cycle", image=img,
                      question="What is the duty cycle of the clock, as a percentage (integer)?",
                      answer=int(round(duty * 100)), answer_type="int", tolerance=5,
                      meta=dict(cycles=n, duty=duty)))
    items.append(dict(qid="V2-L2-hf-%02d-%03d" % (n, int(duty * 100)),
                      level="L2", skill="high_time_fraction", image=img,
                      question="What fraction of the time is the signal HIGH? Answer as a decimal (e.g. 0.5).",
                      answer=round(duty, 2), answer_type="float", tolerance=0.06,
                      meta=dict(cuty=duty)))
    items.append(dict(qid="V2-L1-cycle-dv-%02d-%03d" % (n, int(duty * 100)),
                      level="L1", skill="cycle_count", image=img,
                      question="How many complete clock cycles are shown in the waveform?",
                      answer=n, answer_type="int", tolerance=0,
                      meta=dict(cycles=n, duty=duty)))
    return items


def scenario_triangle_wave(rng):
    """Triangle wave for amplitude_read / amplitude_pp / period_read."""
    n = rng.randint(2, 8)
    amp = rng.choice([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5])
    x = np.linspace(0, X_DIVS, 1000)
    y = amp * (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * n * x / X_DIVS))
    tag = "V2-tri-%02d-%03d" % (n, int(amp * 10))
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Analog signal: v(t)", ylabel="volts (div)")
    ax.plot(x, y, color="#2ca02c", linewidth=1.8, zorder=3)
    ax.axhline(0, color="#888", linewidth=0.6)
    ax.set_ylim(-4.5, 4.5)
    _save(fig, os.path.join(ROOT, img))
    items = []
    items.append(dict(qid="V2-L1-triamp-%02d-%03d" % (n, int(amp * 10)),
                      level="L1", skill="amplitude_read", image=img,
                      question="What is the peak amplitude of the triangle wave, in grid divisions? Answer with a number.",
                      answer=amp, answer_type="float", tolerance=0.3,
                      meta=dict(amp=amp, cycles=n)))
    items.append(dict(qid="V2-L1-triamp-pp-%02d-%03d" % (n, int(amp * 10)),
                      level="L1", skill="amplitude_pp", image=img,
                      question="What is the peak-to-peak amplitude in grid divisions? Answer with a number.",
                      answer=round(2 * amp, 2), answer_type="float", tolerance=0.5,
                      meta=dict(amp=amp)))
    items.append(dict(qid="V2-L2-triperiod-%02d-%03d" % (n, int(amp * 10)),
                      level="L2", skill="period_read", image=img,
                      question="What is the period of the triangle wave, in grid divisions? Answer with a number.",
                      answer=round(X_DIVS / n, 2), answer_type="float", tolerance=0.4,
                      meta=dict(cycles=n)))
    return items


def scenario_square_amp(rng):
    """Square wave with voltage amplitude levels -> amplitude_read / amplitude_pp."""
    n = rng.randint(2, 7)
    v_low = rng.choice([0.0, 0.5, -1.0])
    v_high = rng.choice([1.0, 1.5, 2.0, 2.5, 3.0])
    if v_high <= v_low:
        v_high = v_low + 1.0
    duty = rng.choice([0.25, 0.5, 0.75])
    x, y_base, period = square_wave(n, duty)
    y = np.where(y_base > 0.5, v_high, v_low)
    tag = "V2-sqamp-%02d-%03d-%03d" % (n, int(v_high * 10), int(v_low * 10))
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Signal: v(t)", ylabel="volts (div)")
    ax.step(x, y, where="post", color="#1f77b4", linewidth=1.8, label="v(t)")
    ax.set_ylim(v_low - 1, v_high + 1)
    _save(fig, os.path.join(ROOT, img))
    amp_pp = round(v_high - v_low, 2)
    items = []
    items.append(dict(qid="V2-L1-sqamp-vh-%02d-%03d" % (n, int(v_high * 10)),
                      level="L1", skill="amplitude_read", image=img,
                      question="What is the HIGH voltage level of the signal, in grid divisions? Answer with a number.",
                      answer=v_high, answer_type="float", tolerance=0.3,
                      meta=dict(v_high=v_high, v_low=v_low)))
    items.append(dict(qid="V2-L1-sqamp-pp-%02d-%03d" % (n, int(v_high * 10)),
                      level="L1", skill="amplitude_pp", image=img,
                      question="What is the peak-to-peak amplitude in grid divisions? Answer with a number.",
                      answer=amp_pp, answer_type="float", tolerance=0.5,
                      meta=dict(v_high=v_high, v_low=v_low)))
    return items


def scenario_protocol_varied(rng):
    """Varied valid/ready patterns -> protocol_ack."""
    n = rng.randint(3, 8)
    period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000)
    valid_pat = []
    ready_pat = []
    ack = 0
    for cyc in range(n):
        v = rng.choice([1, 1, 1, 0])
        r = rng.choice([1, 1, 0]) if v else rng.choice([0, 0, 1])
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
    tag = "V2-protov-%02d-%d" % (n, ack)
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="valid / ready handshake", ylabel="logic")
    ax.step(x, valid, where="post", color="#1f77b4", linewidth=1.6, label="valid")
    ax.step(x, ready, where="post", color="#2ca02c", linewidth=1.6, label="ready")
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc="upper right")
    _save(fig, os.path.join(ROOT, img))
    items = []
    items.append(dict(qid="V2-L3-protov-%02d-%d" % (n, ack),
                      level="L3", skill="protocol_ack", image=img,
                      question="A transfer succeeds when BOTH valid and ready are HIGH in the same cycle. How many successful transfers occur? Answer with an integer.",
                      answer=ack, answer_type="int", tolerance=0,
                      meta=dict(n=n, ack=ack, valid_pat=valid_pat, ready_pat=ready_pat)))
    return items


def scenario_pulse_width(rng):
    """Single or few pulses -> delay_measure / duty_cycle."""
    n_pulses = rng.randint(1, 4)
    base_period = X_DIVS / rng.randint(3, 7)
    pulses = []
    x = np.linspace(0, X_DIVS, 1000)
    y = np.zeros_like(x)
    for i in range(n_pulses):
        start = rng.uniform(0.5, X_DIVS - 2)
        width = rng.choice([0.3, 0.5, 0.8, 1.0, 1.2, 1.5, 2.0])
        if start + width > X_DIVS:
            width = X_DIVS - start - 0.2
        mask = (x >= start) & (x < start + width)
        y[mask] = 1.0
        pulses.append(dict(start=round(start, 2), width=round(width, 2)))
    tag = "V2-pulse-%d-%03d" % (n_pulses, int(pulses[0]["width"] * 100))
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Signal: pulse", ylabel="logic")
    ax.step(x, y, where="post", color="#1f77b4", linewidth=1.8, label="pulse")
    ax.set_ylim(-0.4, 1.4)
    _save(fig, os.path.join(ROOT, img))
    items = []
    if n_pulses == 1:
        items.append(dict(qid="V2-L2-pulsew-%03d" % int(pulses[0]["width"] * 100),
                          level="L2", skill="delay_measure", image=img,
                          question="What is the pulse width, in grid divisions? Answer with a number.",
                          answer=pulses[0]["width"], answer_type="float", tolerance=0.2,
                          meta=dict(pulses=pulses)))
    else:
        avg_duty = sum(p["width"] for p in pulses) / X_DIVS
        items.append(dict(qid="V2-L2-pulsed-%d-%03d" % (n_pulses, int(avg_duty * 100)),
                          level="L2", skill="duty_cycle", image=img,
                          question="What is the overall duty cycle (total HIGH time / total time) as a percentage? Answer with an integer.",
                          answer=int(round(avg_duty * 100)), answer_type="int", tolerance=5,
                          meta=dict(pulses=pulses)))
    return items


def scenario_counter_updown(rng):
    """Up/down counter -> counter_final_value / counter_hex."""
    bits = rng.choice([3, 4])
    direction = rng.choice(["up", "down"])
    n_cycles = rng.randint(bits + 1, 2 * bits + 2)
    period = X_DIVS / n_cycles
    clk_x, clk_y, _ = square_wave(n_cycles)
    final_val = rng.randint(0, (1 << bits) - 1)
    values = []
    for cyc in range(n_cycles + 1):
        if direction == "up":
            val = (final_val + cyc) % (1 << bits)
        else:
            val = (final_val - cyc) % (1 << bits)
        values.append(val)
    actual_final = values[-1]
    bit_signals = []
    for b in range(bits):
        bx = np.linspace(0, X_DIVS, 1000)
        by = np.zeros_like(bx)
        for cyc in range(n_cycles + 1):
            val = values[cyc]
            x0 = cyc * period
            x1 = (cyc + 1) * period
            mask = (bx >= x0) & (bx < x1)
            by[mask] = (val >> b) & 1
        bit_signals.append((bx, by))
    tag = "V2-ctr-%s%d-%02d" % (direction[0], bits, n_cycles)
    img = os.path.join("assets", tag + ".png")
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
    dir_word = "incrementing" if direction == "up" else "decrementing"
    items = []
    items.append(dict(qid="V2-L3-ctrf-%s%d-%02d" % (direction[0], bits, n_cycles),
                      level="L3", skill="counter_final_value", image=img,
                      question="This is a %d-bit binary %s counter (q0=LSB, q%d=MSB) clocked by clk, %s by 1 each rising edge from an initial value. What is the final counter value in DECIMAL after all %d cycles?" % (bits, direction, bits - 1, dir_word, n_cycles),
                      answer=actual_final, answer_type="int", tolerance=0,
                      meta=dict(bits=bits, n_cycles=n_cycles, final=actual_final, direction=direction)))
    items.append(dict(qid="V2-L3-ctrh-%s%d-%02d" % (direction[0], bits, n_cycles),
                      level="L3", skill="counter_hex", image=img,
                      question="What is the final counter value in HEXADECIMAL (e.g. 0x5)? Use the 0x prefix.",
                      answer="0x%x" % actual_final, answer_type="hex", tolerance=0,
                      meta=dict(bits=bits, n_cycles=n_cycles, final=actual_final, direction=direction)))
    return items


def scenario_multi_clock_delay(rng):
    """clk -> data with delay, testing delay_measure / setup_violation with varied delays."""
    n = rng.randint(3, 7)
    delay_div = rng.choice([0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2, 1.5])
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
    tag = "V2-mcd-%02d-%03d" % (n, int(delay_div * 100))
    img = os.path.join("assets", tag + ".png")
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
    items.append(dict(qid="V2-L3-mcd-delay-%02d-%03d" % (n, int(delay_div * 100)),
                      level="L3", skill="delay_measure", image=img,
                      question="The data signal changes a fixed delay after each rising edge of clk. What is the propagation delay, in grid divisions? Answer with a number.",
                      answer=round(delay_div, 2), answer_type="float", tolerance=0.2,
                      meta=dict(delay_div=delay_div, n=n)))
    items.append(dict(qid="V2-L3-mcd-setup-%02d-%03d" % (n, int(delay_div * 100)),
                      level="L3", skill="setup_violation", image=img,
                      question="Setup time requires data to be stable for at least 0.3 divisions after the clock rising edge before it may change. Is there a setup-time violation? Answer yes or no.",
                      answer="yes" if violated else "no", answer_type="choice",
                      tolerance=0, meta=dict(delay_div=delay_div, violated=violated)))
    return items


def scenario_clock_divider(rng):
    """Clock divider: clk_in -> clk_out (divide by N) -> freq_ratio / freq_compare."""
    div_ratio = rng.choice([2, 3, 4, 5])
    n_in = div_ratio * rng.randint(1, 3)
    if n_in > 9:
        n_in = div_ratio * 1
    period_in = X_DIVS / n_in
    xa, ya, _ = square_wave(n_in)
    n_out = n_in // div_ratio
    xb, yb, _ = square_wave(n_out)
    tag = "V2-div-%02d-%02d" % (n_in, n_out)
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Clock divider (in / out)", ylabel="logic")
    ax.step(xa, ya, where="post", color="#1f77b4", linewidth=1.6, label="clk_in")
    ax.step(xb, yb, where="post", color="#d62728", linewidth=1.6, label="clk_out")
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc="upper right")
    _save(fig, os.path.join(ROOT, img))
    items = []
    items.append(dict(qid="V2-L2-divratio-%02d-%02d" % (n_in, n_out),
                      level="L2", skill="freq_ratio", image=img,
                      question="What is the frequency ratio clk_in:clk_out? Answer as a reduced fraction like '2:1' or '3:1'.",
                      answer="%d:%d" % (n_in, n_out) if n_in % n_out == 0 else "%d:%d" % (div_ratio, 1),
                      answer_type="frac", tolerance=0,
                      meta=dict(n_in=n_in, n_out=n_out, div_ratio=div_ratio)))
    items.append(dict(qid="V2-L2-divcmp-%02d-%02d" % (n_in, n_out),
                      level="L2", skill="freq_compare", image=img,
                      question="Which signal has the HIGHER frequency, clk_in or clk_out? Answer with 'A' for clk_in or 'B' for clk_out.",
                      answer="A", answer_type="choice", tolerance=0,
                      meta=dict(n_in=n_in, n_out=n_out)))
    return items


def scenario_glitch_varied(rng):
    """Glitch detection with more varied positions and types."""
    n = rng.randint(4, 10)
    glitch_cycle = rng.randint(1, n - 1) if n > 2 else 1
    has_glitch = rng.choice([True, False])
    glitch_width = rng.choice([0.1, 0.15, 0.2, 0.25])
    period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000)
    phase = (x / period) % 1.0
    y = np.where(phase < 0.5, 1.0, 0.0)
    if has_glitch:
        g0 = glitch_cycle * period + rng.uniform(0.55, 0.75) * period
        g1 = g0 + glitch_width * period
        mask = (x >= g0) & (x < g1)
        y[mask] = 1.0
    tag = "V2-glv-%02d-%d" % (n, int(has_glitch))
    img = os.path.join("assets", tag + ".png")
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    _base_ax(ax, title="Signal: data", ylabel="logic")
    ax.step(x, y, where="post", color="#1f77b4", linewidth=1.8, label="data")
    ax.set_ylim(-0.4, 1.4)
    _save(fig, os.path.join(ROOT, img))
    items = []
    items.append(dict(qid="V2-L3-glv-detect-%02d-%d" % (n, int(has_glitch)),
                      level="L3", skill="glitch_detect", image=img,
                      question="Does the signal contain a glitch (a narrow unexpected pulse that breaks the regular pattern)? Answer yes or no.",
                      answer="yes" if has_glitch else "no", answer_type="choice",
                      tolerance=0,
                      meta=dict(has_glitch=has_glitch, glitch_cycle=glitch_cycle)))
    if has_glitch:
        items.append(dict(qid="V2-L3-glv-pos-%02d-%d" % (n, int(has_glitch)),
                          level="L3", skill="glitch_position", image=img,
                          question="In which cycle number (counting from 1) does the glitch occur? Answer with an integer.",
                          answer=glitch_cycle, answer_type="int", tolerance=1,
                          meta=dict(glitch_cycle=glitch_cycle)))
    return items


NEW_SCENARIOS = [
    scenario_duty_varied,
    scenario_triangle_wave,
    scenario_square_amp,
    scenario_protocol_varied,
    scenario_pulse_width,
    scenario_counter_updown,
    scenario_multi_clock_delay,
    scenario_clock_divider,
    scenario_glitch_varied,
]

WEIGHTS = {
    scenario_duty_varied: 5,
    scenario_triangle_wave: 4,
    scenario_square_amp: 4,
    scenario_protocol_varied: 5,
    scenario_pulse_width: 3,
    scenario_counter_updown: 3,
    scenario_multi_clock_delay: 4,
    scenario_clock_divider: 3,
    scenario_glitch_varied: 3,
}

_WSCEN = []
for _s in NEW_SCENARIOS:
    _WSCEN.extend([_s] * WEIGHTS[_s])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200,
                    help="Number of NEW items to generate (on top of original 120)")
    ap.add_argument("--seed", type=int, default=142,
                    help="RNG seed (different from original 42 to avoid overlap)")
    ap.add_argument("--out", default=os.path.join(ROOT, "bench_v2.jsonl"))
    ap.add_argument("--assets-dir", default=os.path.join(ROOT, "assets"))
    ap.add_argument("--merge", action="store_true",
                    help="Merge with original bench.jsonl into bench_v2.jsonl")
    args = ap.parse_args()
    os.makedirs(args.assets_dir, exist_ok=True)
    rng = random.Random(args.seed)
    all_items = []
    seen_qids = set()
    guard = 0
    while len(all_items) < args.n and guard < args.n * 10:
        guard += 1
        scn = rng.choice(_WSCEN)
        try:
            got = scn(rng)
            for it in got:
                qid = it["qid"]
                if qid in seen_qids:
                    continue
                seen_qids.add(qid)
                all_items.append(it)
            print("[gen_expand] %s -> %d items (total %d/%d)" % (
                scn.__name__, len(got), len(all_items), args.n), flush=True)
        except Exception as e:
            print("[gen_expand] scenario %s failed: %s" % (scn.__name__, e), flush=True)

    all_items = all_items[:args.n]

    if args.merge:
        orig_path = os.path.join(ROOT, "bench.jsonl")
        merged = []
        if os.path.exists(orig_path):
            with open(orig_path) as f:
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
    print("[gen_expand] wrote %d items to %s" % (len(all_items), args.out))
    print("[gen_expand] by level:", dict(by_level))
    print("[gen_expand] by skill:", dict(by_skill))
    print("[gen_expand] unique images:", len(set(it["image"] for it in all_items)))


if __name__ == "__main__":
    main()
