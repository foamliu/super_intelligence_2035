#!/usr/bin/env python3
"""stage3_p1_rft.py -- Stage 3 P1: Diversified SFT + RFT2 rejection fine-tuning.

P1 improvements over P0:
1. Targeted data augmentation for weak skills with wider params + rendering variations
2. RFT2: P0 model generates K samples, keep correct ones as high-quality CoT
3. Higher capacity: rank=32 (vs 16), alpha=64
4. More training: 3 epochs (vs 2)

Stages: data -> rft -> sft -> eval
"""
import argparse, base64, json, os, random, subprocess, sys, time, urllib.request
from collections import Counter
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
MODEL_PATH = os.environ.get("QWEN35_VQA_MODEL", "/nas_data/app.e0031982/models/Qwen3.5-2B")
P0_ADAPTER = os.path.join(ROOT, "sft_p0_adapter")
P1_ADAPTER = os.path.join(ROOT, "sft_p1_adapter")
P0_TRAIN_DIR = os.path.join(ROOT, "sft_train_data")
P1_TRAIN_DIR = os.path.join(ROOT, "sft_p1_train_data")
DIVERSE_JSONL = os.path.join(P1_TRAIN_DIR, "diverse_cot.jsonl")
RFT2_JSONL = os.path.join(P1_TRAIN_DIR, "rft2_correct.jsonl")
MIXED_JSONL = os.path.join(P1_TRAIN_DIR, "mixed_cot.jsonl")

sys.path.insert(0, ROOT)
from stage3_p0_sft import make_cot as p0_make_cot

X_DIVS = 10
COLORS = [
    ("#1f77b4", "#d62728", "#2ca02c"),
    ("#0072B2", "#D55E00", "#009E73"),
    ("#CC79A7", "#56B4E9", "#F0E442"),
    ("#E69F00", "#0072B2", "#D55E00"),
    ("#8e44ad", "#27ae60", "#e74c3c"),
]
NOISE = [0.0, 0.0, 0.02, 0.05]
FIGS = [(8.0, 3.2), (7.5, 3.0), (8.5, 3.5), (9.0, 3.0)]


def _ax_setup(ax, title, ylabel):
    ax.set_xlim(0, X_DIVS); ax.set_xticks(range(0, X_DIVS + 1))
    ax.grid(True, which="major", color="#cccccc", linewidth=0.6, zorder=0)
    ax.minorticks_on(); ax.set_xlabel("time (div)"); ax.set_ylabel(ylabel)
    if title: ax.set_title(title, fontsize=10)
    ax.tick_params(labelsize=8)


def _save(fig, path):
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def _rnd_id(rng):
    return rng.randint(0, 99999)


def scn_single_clock(rng):
    n = rng.randint(3, 12)
    duty = rng.choice([0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.7, 0.75, 0.8])
    cs = rng.choice(COLORS); noise = rng.choice(NOISE); fs = rng.choice(FIGS)
    x = np.linspace(0, X_DIVS, 1000)
    y = np.where((x / (X_DIVS / n)) % 1.0 < duty, 1.0, 0.0)
    if noise > 0: y = y + np.random.normal(0, noise, len(y))
    img = "assets/p1_clk_%05d.png" % _rnd_id(rng)
    fig, ax = plt.subplots(figsize=fs, dpi=110); _ax_setup(ax, "Signal: clk", "logic")
    ax.step(x, y, where="post", color=cs[0], linewidth=1.8, label="clk")
    ax.set_ylim(-0.4, 1.4); ax.legend(fontsize=8); _save(fig, os.path.join(ROOT, img))
    return [
        dict(qid="p1-clk-%05d" % _rnd_id(rng), level="L1", skill="cycle_count", image=img,
             question="How many complete clock cycles are shown in the waveform?",
             answer=n, answer_type="int", tolerance=0, meta=dict(cycles=n, duty=duty)),
        dict(qid="p1-rise-%05d" % _rnd_id(rng), level="L1", skill="rise_edge_count", image=img,
             question="How many rising edges does the signal have?",
             answer=n, answer_type="int", tolerance=0, meta=dict(cycles=n)),
        dict(qid="p1-fall-%05d" % _rnd_id(rng), level="L1", skill="fall_edge_count", image=img,
             question="How many falling edges does the signal have?",
             answer=n, answer_type="int", tolerance=0, meta=dict(cycles=n)),
        dict(qid="p1-duty-%05d" % _rnd_id(rng), level="L2", skill="duty_cycle", image=img,
             question="What is the duty cycle of the clock, as a percentage (integer)?",
             answer=int(round(duty * 100)), answer_type="int", tolerance=5, meta=dict(duty=duty)),
        dict(qid="p1-hf-%05d" % _rnd_id(rng), level="L2", skill="high_time_fraction", image=img,
             question="What fraction of the time is the signal HIGH? Answer as a decimal (e.g. 0.5).",
             answer=round(duty, 2), answer_type="float", tolerance=0.06, meta=dict(duty=duty)),
    ]


def scn_sine(rng):
    n = rng.randint(2, 9)
    amp = rng.choice([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5])
    cs = rng.choice(COLORS); noise = rng.choice(NOISE); fs = rng.choice(FIGS)
    x = np.linspace(0, X_DIVS, 1000)
    y = amp * np.sin(2 * np.pi * n * x / X_DIVS)
    if noise > 0: y = y + np.random.normal(0, noise * amp, len(y))
    img = "assets/p1_sine_%05d.png" % _rnd_id(rng)
    fig, ax = plt.subplots(figsize=fs, dpi=110); _ax_setup(ax, "Analog signal: v(t)", "volts (div)")
    ax.plot(x, y, color=cs[2], linewidth=1.8, zorder=3)
    ax.axhline(0, color="#888", linewidth=0.6); ax.set_ylim(-4.5, 4.5); _save(fig, os.path.join(ROOT, img))
    return [
        dict(qid="p1-amp-%05d" % _rnd_id(rng), level="L1", skill="amplitude_read", image=img,
             question="What is the peak amplitude of the sine wave, in grid divisions? Answer with a number.",
             answer=amp, answer_type="float", tolerance=0.3, meta=dict(amp=amp, cycles=n)),
        dict(qid="p1-ampp-%05d" % _rnd_id(rng), level="L1", skill="amplitude_pp", image=img,
             question="What is the peak-to-peak amplitude in grid divisions? Answer with a number.",
             answer=round(2 * amp, 2), answer_type="float", tolerance=0.5, meta=dict(amp=amp)),
        dict(qid="p1-cycs-%05d" % _rnd_id(rng), level="L1", skill="cycle_count", image=img,
             question="How many complete cycles of the sine wave are shown?",
             answer=n, answer_type="int", tolerance=0, meta=dict(cycles=n)),
        dict(qid="p1-per-%05d" % _rnd_id(rng), level="L2", skill="period_read", image=img,
             question="What is the period of the sine wave, in grid divisions? Answer with a number.",
             answer=round(X_DIVS / n, 2), answer_type="float", tolerance=0.4, meta=dict(cycles=n)),
    ]


def scn_protocol(rng):
    n = rng.randint(3, 8); cs = rng.choice(COLORS); fs = rng.choice(FIGS)
    period = X_DIVS / n; x = np.linspace(0, X_DIVS, 1000)
    valid = np.zeros_like(x); ready = np.zeros_like(x); ack = 0
    for cyc in range(n):
        x0, x1 = cyc * period, (cyc + 1) * period
        r = rng.choice([1, 1, 0, 1, 0])
        mask = (x >= x0) & (x < x1); valid[mask] = 1; ready[mask] = r
        if r: ack += 1
    img = "assets/p1_proto_%05d.png" % _rnd_id(rng)
    fig, ax = plt.subplots(figsize=fs, dpi=110); _ax_setup(ax, "valid / ready handshake", "logic")
    ax.step(x, valid, where="post", color=cs[0], linewidth=1.6, label="valid")
    ax.step(x, ready, where="post", color=cs[1], linewidth=1.6, label="ready")
    ax.set_ylim(-0.4, 1.4); ax.legend(fontsize=8); _save(fig, os.path.join(ROOT, img))
    return [dict(qid="p1-proto-%05d" % _rnd_id(rng), level="L3", skill="protocol_ack", image=img,
                 question="A transfer succeeds when BOTH valid and ready are HIGH in the same cycle. How many successful transfers occur? Answer with an integer.",
                 answer=ack, answer_type="int", tolerance=0, meta=dict(n=n, ack=ack))]


def scn_two_clock(rng):
    na = rng.randint(2, 5); nb = na * rng.choice([2, 3, 4])
    if nb > 12: nb = na * 2
    if nb > 12: nb = na
    cs = rng.choice(COLORS); fs = rng.choice(FIGS)
    xa = np.linspace(0, X_DIVS, 1000); ya = np.where((xa / (X_DIVS / na)) % 1.0 < 0.5, 1.0, 0.0)
    xb = np.linspace(0, X_DIVS, 1000); yb = np.where((xb / (X_DIVS / nb)) % 1.0 < 0.5, 1.0, 0.0)
    img = "assets/p1_2clk_%05d.png" % _rnd_id(rng)
    fig, ax = plt.subplots(figsize=fs, dpi=110); _ax_setup(ax, "Two clocks", "logic")
    ax.step(xa, ya, where="post", color=cs[0], linewidth=1.8, label="A")
    ax.step(xb, yb, where="post", color=cs[1], linewidth=1.8, label="B")
    ax.set_ylim(-0.4, 1.4); ax.legend(fontsize=8); _save(fig, os.path.join(ROOT, img))
    return [
        dict(qid="p1-fr-%05d" % _rnd_id(rng), level="L2", skill="freq_ratio", image=img,
             question="What is the frequency ratio A:B? Answer as a reduced fraction like '2:1' or '1:3'.",
             answer="%d:%d" % (na, nb), answer_type="frac", tolerance=0, meta=dict(na=na, nb=nb)),
        dict(qid="p1-pc-%05d" % _rnd_id(rng), level="L2", skill="period_compare", image=img,
             question="Which signal has the LONGER period, A or B? Answer with a single letter.",
             answer="A", answer_type="choice", tolerance=0, meta=dict(na=na, nb=nb)),
        dict(qid="p1-fc-%05d" % _rnd_id(rng), level="L2", skill="freq_compare", image=img,
             question="Which signal has the HIGHER frequency, A or B? Answer with a single letter.",
             answer="B", answer_type="choice", tolerance=0, meta=dict(na=na, nb=nb)),
    ]


def scn_counter(rng):
    bits = rng.choice([3, 4, 5]); n_cycles = rng.randint(bits + 1, 3 * bits + 2)
    cs = rng.choice(COLORS); period = X_DIVS / n_cycles
    clk_x = np.linspace(0, X_DIVS, 1000); clk_y = np.where((clk_x / period) % 1.0 < 0.5, 1.0, 0.0)
    bit_sigs = []
    for b in range(bits):
        bx = np.linspace(0, X_DIVS, 1000); by = np.zeros_like(bx)
        for cyc in range(n_cycles + 1):
            val = (cyc % (1 << bits)) >> b & 1
            mask = (bx >= cyc * period) & (bx < (cyc + 1) * period); by[mask] = val
        bit_sigs.append((bx, by))
    final = n_cycles % (1 << bits)
    img = "assets/p1_ctr_%05d.png" % _rnd_id(rng)
    fig, axes = plt.subplots(bits + 1, 1, figsize=(8.0, 2.0 + 0.7 * bits), dpi=110, sharex=True)
    ax = axes[0]; _ax_setup(ax, "clk", "clk")
    ax.step(clk_x, clk_y, where="post", color=cs[0], linewidth=1.6); ax.set_ylim(-0.4, 1.4)
    for b in range(bits):
        ax = axes[b + 1]; bx, by = bit_sigs[b]; _ax_setup(ax, "q%d" % b, "q%d" % b)
        ax.step(bx, by, where="post", color=cs[0], linewidth=1.6); ax.set_ylim(-0.4, 1.4)
    axes[-1].set_xlabel("time (div)"); _save(fig, os.path.join(ROOT, img))
    return [
        dict(qid="p1-ctrv-%05d" % _rnd_id(rng), level="L3", skill="counter_final_value", image=img,
             question="This is a %d-bit binary counter (q0=LSB, q%d=MSB) clocked by clk, incrementing by 1 each rising edge from 0. What is the final counter value in DECIMAL after all %d cycles?" % (bits, bits - 1, n_cycles),
             answer=final, answer_type="int", tolerance=0, meta=dict(bits=bits, n_cycles=n_cycles, final=final)),
        dict(qid="p1-ctrh-%05d" % _rnd_id(rng), level="L3", skill="counter_hex", image=img,
             question="What is the final counter value in HEXADECIMAL (e.g. 0x5)? Use the 0x prefix.",
             answer="0x%x" % final, answer_type="hex", tolerance=0, meta=dict(bits=bits, n_cycles=n_cycles, final=final)),
    ]


def scn_glitch(rng):
    n = rng.randint(4, 10); gc = rng.randint(1, n - 1); has = rng.choice([True, False])
    cs = rng.choice(COLORS); period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000); y = np.where((x / period) % 1.0 < 0.5, 1.0, 0.0)
    if has: y[(x >= gc * period + 0.62 * period) & (x < gc * period + 0.78 * period)] = 1.0
    img = "assets/p1_glh_%05d.png" % _rnd_id(rng)
    fig, ax = plt.subplots(figsize=(8.0, 3.2), dpi=110); _ax_setup(ax, "Signal: data", "logic")
    ax.step(x, y, where="post", color=cs[0], linewidth=1.8, label="data")
    ax.set_ylim(-0.4, 1.4); ax.legend(fontsize=8); _save(fig, os.path.join(ROOT, img))
    items = [dict(qid="p1-glh-%05d" % _rnd_id(rng), level="L3", skill="glitch_detect", image=img,
                  question="Does the signal contain a glitch (a narrow unexpected pulse that breaks the regular pattern)? Answer yes or no.",
                  answer="yes" if has else "no", answer_type="choice", tolerance=0,
                  meta=dict(has_glitch=has, glitch_cycle=gc))]
    if has:
        items.append(dict(qid="p1-glp-%05d" % _rnd_id(rng), level="L3", skill="glitch_position", image=img,
                          question="In which cycle number (counting from 1) does the glitch occur? Answer with an integer.",
                          answer=gc, answer_type="int", tolerance=1, meta=dict(glitch_cycle=gc)))
    return items


def scn_delay(rng):
    n = rng.randint(3, 7); dd = rng.choice([0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.5])
    cs = rng.choice(COLORS); period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000); clk = np.where((x / period) % 1.0 < 0.5, 1.0, 0.0)
    data = np.zeros_like(x)
    for cyc in range(n + 1): data[x >= cyc * period + dd] = cyc % 2
    img = "assets/p1_dly_%05d.png" % _rnd_id(rng)
    fig, ax = plt.subplots(figsize=(8.0, 3.2), dpi=110); _ax_setup(ax, "clk / data (propagation delay)", "logic")
    ax.step(x, clk, where="post", color=cs[0], linewidth=1.6, label="clk")
    ax.step(x, data, where="post", color=cs[1], linewidth=1.6, label="data")
    ax.set_ylim(-0.4, 1.4); ax.legend(fontsize=8); _save(fig, os.path.join(ROOT, img))
    viol = dd < 0.3
    return [
        dict(qid="p1-dly-%05d" % _rnd_id(rng), level="L3", skill="delay_measure", image=img,
             question="The data signal changes a fixed delay after each rising edge of clk. What is the propagation delay, in grid divisions? Answer with a number.",
             answer=round(dd, 2), answer_type="float", tolerance=0.2, meta=dict(delay_div=dd, n=n)),
        dict(qid="p1-stp-%05d" % _rnd_id(rng), level="L3", skill="setup_violation", image=img,
             question="Setup time requires data to be stable for at least 0.3 divisions after the clock rising edge before it may change. Is there a setup-time violation? Answer yes or no.",
             answer="yes" if viol else "no", answer_type="choice", tolerance=0, meta=dict(delay_div=dd, violated=viol)),
    ]


DIVERSE_SCNS = [
    (scn_single_clock, 5), (scn_sine, 5), (scn_protocol, 6),
    (scn_two_clock, 4), (scn_counter, 3), (scn_glitch, 3), (scn_delay, 4),
]
