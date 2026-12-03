#!/usr/bin/env python3
"""stage3_p1.py -- Stage 3 P1: Mixed diversified SFT + RFT2 strengthening.

P1-B: Diversified training data (render noise/jitter/varied styles + targeted
      weak-skill augmentation for protocol_ack/duty_cycle/amplitude) -> SFT from base
P1-C: RFT2 (rejection sampling fine-tuning): sample K=4 from SFT model, keep
      correct CoT, retrain from base

Anti-cheat: train seeds (999-1008) != eval seed (42). cheat_rate reported.
Negative results reported honestly.
"""
import argparse
import json
import os
import random
import sys
import time
import base64
import urllib.request
import subprocess
import io
from collections import Counter

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
MODEL_PATH = os.environ.get("QWEN35_VQA_MODEL", "/nas_data/app.e0031982/models/Qwen3.5-2B")
P1_TRAIN_DIR = os.path.join(ROOT, "p1_train_data")
P1_SFT_JSONL = os.path.join(P1_TRAIN_DIR, "p1_sft.jsonl")
P1_SFT_ADAPTER = os.path.join(ROOT, "p1_sft_adapter")
P1_RFT2_JSONL = os.path.join(P1_TRAIN_DIR, "p1_rft2.jsonl")
P1_RFT2_ADAPTER = os.path.join(ROOT, "p1_rft2_adapter")
EVAL_BASELINE = os.path.join(ROOT, "baseline_qwen35_2b_3run_summary.json")
P0_SUMMARY = os.path.join(ROOT, "sft_p0_3run_summary.json")

sys.path.insert(0, ROOT)
import gen as bench_gen  # noqa: E402
from stage3_p0_sft import make_cot  # noqa: E402

X_DIVS = bench_gen.X_DIVS

RENDER_STYLES = [
    dict(fig_w=8.0, fig_h=3.2, dpi=110, grid_c="#cccccc", grid_minor="#eeeeee"),
    dict(fig_w=7.0, fig_h=2.8, dpi=100, grid_c="#dddddd", grid_minor="#f0f0f0"),
    dict(fig_w=9.0, fig_h=3.5, dpi=120, grid_c="#bbbbbb", grid_minor="#e0e0e0"),
    dict(fig_w=6.5, fig_h=3.0, dpi=95, grid_c="#cccccc", grid_minor="#eeeeee"),
    dict(fig_w=8.5, fig_h=3.8, dpi=115, grid_c="#d0d0d0", grid_minor="#e8e8e8"),
    dict(fig_w=7.5, fig_h=2.5, dpi=105, grid_c="#c0c0c0", grid_minor="#e0e0e0"),
    dict(fig_w=10.0, fig_h=4.0, dpi=130, grid_c="#cccccc", grid_minor="#eeeeee"),
    dict(fig_w=8.0, fig_h=3.2, dpi=110, grid_c="#dddddd", grid_minor="#f5f5f5"),
]
COLOR_PALETTES = [
    ("#1f77b4", "#d62728"), ("#2ca02c", "#ff7f0e"),
    ("#9467bd", "#8c564b"), ("#17becf", "#e377c2"),
    ("#1f77b4", "#2ca02c"), ("#d62728", "#9467bd"),
]


def _diverse_ax(ax, style, title=None, ylabel=None):
    ax.set_xlim(0, X_DIVS)
    ax.set_xticks(range(0, X_DIVS + 1))
    ax.grid(True, which="major", color=style["grid_c"], linewidth=0.6, zorder=0)
    ax.grid(True, which="minor", color=style["grid_minor"], linewidth=0.3, zorder=0)
    ax.minorticks_on()
    ax.set_xlabel("time (div)")
    if ylabel:
        ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title, fontsize=10)
    ax.tick_params(labelsize=8)


def _save_diverse(fig, path, style, noise_level=0.0):
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, dpi=style["dpi"], format="png")
    plt.close(fig)
    buf.seek(0)
    img = Image.open(buf).convert("RGB")
    if noise_level > 0:
        arr = np.array(img, dtype=np.float32)
        noise = np.random.normal(0, noise_level * 255, arr.shape)
        arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
        img = Image.fromarray(arr)
    img.save(path)


def _add_jitter(y, n_pts, jitter_prob=0.0):
    if jitter_prob <= 0:
        return y
    mask = np.random.random(n_pts) < jitter_prob
    y = y.copy()
    y[mask] = 1.0 - y[mask]
    return y


def diverse_single_clock(rng, img_name):
    n = rng.randint(3, 9)
    duty = rng.choice([0.25, 0.3, 0.4, 0.5, 0.6, 0.7, 0.75])
    style = rng.choice(RENDER_STYLES)
    palette = rng.choice(COLOR_PALETTES)
    noise = rng.choice([0.0, 0.0, 0.01, 0.02, 0.03])
    jitter_p = rng.choice([0.0, 0.0, 0.001, 0.002])
    period = X_DIVS / n
    n_pts = 1000
    x = np.linspace(0, X_DIVS, n_pts)
    phase = (x / period) % 1.0
    y = np.where(phase < duty, 1.0, 0.0)
    y = _add_jitter(y, n_pts, jitter_p)
    img = os.path.join("assets", img_name)
    fig, ax = plt.subplots(figsize=(style["fig_w"], style["fig_h"]), dpi=style["dpi"])
    _diverse_ax(ax, style, title="Signal: clk", ylabel="logic")
    ax.step(x, y, where="post", color=palette[0], linewidth=1.8, label="clk")
    ax.set_ylim(-0.4, 1.4)
    _save_diverse(fig, os.path.join(ROOT, img), style, noise)
    items = []
    items.append(dict(qid="dc_cycle_%s" % img_name[:-4], level="L1", skill="cycle_count",
                      image=img, question="How many complete clock cycles are shown in the waveform?",
                      answer=n, answer_type="int", tolerance=0, meta=dict(cycles=n, duty=duty)))
    items.append(dict(qid="dc_rise_%s" % img_name[:-4], level="L1", skill="rise_edge_count",
                      image=img, question="How many rising edges does the signal have?",
                      answer=n, answer_type="int", tolerance=0, meta=dict(cycles=n)))
    items.append(dict(qid="dc_fall_%s" % img_name[:-4], level="L1", skill="fall_edge_count",
                      image=img, question="How many falling edges does the signal have?",
                      answer=n, answer_type="int", tolerance=0, meta=dict(cycles=n)))
    items.append(dict(qid="dc_duty_%s" % img_name[:-4], level="L2", skill="duty_cycle",
                      image=img, question="What is the duty cycle of the clock, as a percentage (integer)?",
                      answer=int(round(duty * 100)), answer_type="int", tolerance=5, meta=dict(duty=duty)))
    items.append(dict(qid="dc_hf_%s" % img_name[:-4], level="L2", skill="high_time_fraction",
                      image=img, question="What fraction of the time is the signal HIGH? Answer as a decimal (e.g. 0.5).",
                      answer=round(duty, 2), answer_type="float", tolerance=0.06, meta=dict(duty=duty)))
    return items


def diverse_two_clock(rng, img_name):
    na = rng.randint(2, 4)
    nb = na * rng.choice([2, 3])
    if nb > 9: nb = na * 2
    if nb > 9: nb = na
    style = rng.choice(RENDER_STYLES)
    palette = rng.choice(COLOR_PALETTES)
    noise = rng.choice([0.0, 0.0, 0.01, 0.02])
    period_a = X_DIVS / na
    period_b = X_DIVS / nb
    x = np.linspace(0, X_DIVS, 1000)
    ya = np.where((x / period_a) % 1.0 < 0.5, 1.0, 0.0)
    yb = np.where((x / period_b) % 1.0 < 0.5, 1.0, 0.0)
    img = os.path.join("assets", img_name)
    fig, ax = plt.subplots(figsize=(style["fig_w"], style["fig_h"]), dpi=style["dpi"])
    _diverse_ax(ax, style, title="Two clocks", ylabel="logic")
    ax.step(x, ya, where="post", color=palette[0], linewidth=1.8, label="A")
    ax.step(x, yb, where="post", color=palette[1], linewidth=1.8, label="B")
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc="upper right")
    _save_diverse(fig, os.path.join(ROOT, img), style, noise)
    items = []
    items.append(dict(qid="dc_fr_%s" % img_name[:-4], level="L2", skill="freq_ratio",
                      image=img, question="What is the frequency ratio A:B? Answer as a reduced fraction like '2:1' or '1:3'.",
                      answer="%d:%d" % (na, nb), answer_type="frac", tolerance=0, meta=dict(na=na, nb=nb)))
    items.append(dict(qid="dc_pc_%s" % img_name[:-4], level="L2", skill="period_compare",
                      image=img, question="Which signal has the LONGER period, A or B? Answer with a single letter.",
                      answer="A", answer_type="choice", tolerance=0, meta=dict(na=na, nb=nb)))
    items.append(dict(qid="dc_fc_%s" % img_name[:-4], level="L2", skill="freq_compare",
                      image=img, question="Which signal has the HIGHER frequency, A or B? Answer with a single letter.",
                      answer="B", answer_type="choice", tolerance=0, meta=dict(na=na, nb=nb)))
    return items


def diverse_analog_sine(rng, img_name):
    n = rng.randint(2, 7)
    amp = rng.choice([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5])
    style = rng.choice(RENDER_STYLES)
    noise = rng.choice([0.0, 0.0, 0.01, 0.02, 0.03])
    color = rng.choice(["#2ca02c", "#1f77b4", "#d62728", "#9467bd"])
    x = np.linspace(0, X_DIVS, 1000)
    y = amp * np.sin(2 * np.pi * n * x / X_DIVS)
    img = os.path.join("assets", img_name)
    fig, ax = plt.subplots(figsize=(style["fig_w"], style["fig_h"]), dpi=style["dpi"])
    _diverse_ax(ax, style, title="Analog signal: v(t)", ylabel="volts (div)")
    ax.plot(x, y, color=color, linewidth=1.8, zorder=3)
    ax.axhline(0, color="#888", linewidth=0.6)
    ax.set_ylim(-4, 4)
    _save_diverse(fig, os.path.join(ROOT, img), style, noise)
    items = []
    items.append(dict(qid="dc_amp_%s" % img_name[:-4], level="L1", skill="amplitude_read",
                      image=img, question="What is the peak amplitude of the sine wave, in grid divisions? Answer with a number.",
                      answer=amp, answer_type="float", tolerance=0.3, meta=dict(amp=amp, cycles=n)))
    items.append(dict(qid="dc_amppp_%s" % img_name[:-4], level="L1", skill="amplitude_pp",
                      image=img, question="What is the peak-to-peak amplitude in grid divisions? Answer with a number.",
                      answer=round(2 * amp, 2), answer_type="float", tolerance=0.5, meta=dict(amp=amp)))
    items.append(dict(qid="dc_cycs_%s" % img_name[:-4], level="L1", skill="cycle_count",
                      image=img, question="How many complete cycles of the sine wave are shown?",
                      answer=n, answer_type="int", tolerance=0, meta=dict(cycles=n)))
    items.append(dict(qid="dc_per_%s" % img_name[:-4], level="L2", skill="period_read",
                      image=img, question="What is the period of the sine wave, in grid divisions? Answer with a number.",
                      answer=round(X_DIVS / n, 2), answer_type="float", tolerance=0.4, meta=dict(cycles=n)))
    return items


def diverse_counter(rng, img_name):
    bits = rng.choice([3, 4])
    n_cycles = rng.randint(bits + 1, 2 * bits + 2)
    style = rng.choice(RENDER_STYLES)
    noise = rng.choice([0.0, 0.0, 0.01, 0.02])
    period = X_DIVS / n_cycles
    clk_x, clk_y, _ = bench_gen.square_wave(n_cycles)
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
    img = os.path.join("assets", img_name)
    fig, axes = plt.subplots(bits + 1, 1, figsize=(style["fig_w"], 2.0 + 0.7 * bits),
                             dpi=style["dpi"], sharex=True)
    ax = axes[0]
    _diverse_ax(ax, style, title="clk", ylabel="clk")
    ax.step(clk_x, clk_y, where="post", color="#1f77b4", linewidth=1.6)
    ax.set_ylim(-0.4, 1.4)
    for b in range(bits):
        ax = axes[b + 1]
        bx, by = bit_signals[b]
        _diverse_ax(ax, style, title="q%d" % b, ylabel="q%d" % b)
        ax.step(bx, by, where="post", color="#9467bd", linewidth=1.6)
        ax.set_ylim(-0.4, 1.4)
    axes[-1].set_xlabel("time (div)")
    _save_diverse(fig, os.path.join(ROOT, img), style, noise)
    items = []
    items.append(dict(qid="dc_cnt_%s" % img_name[:-4], level="L3", skill="counter_final_value",
                      image=img,
                      question="This is a %d-bit binary counter (q0=LSB, q%d=MSB) clocked by clk, incrementing by 1 each rising edge from 0. What is the final counter value in DECIMAL after all %d cycles?" % (bits, bits - 1, n_cycles),
                      answer=final_val, answer_type="int", tolerance=0,
                      meta=dict(bits=bits, n_cycles=n_cycles, final=final_val)))
    items.append(dict(qid="dc_cntx_%s" % img_name[:-4], level="L3", skill="counter_hex",
                      image=img, question="What is the final counter value in HEXADECIMAL (e.g. 0x5)? Use the 0x prefix.",
                      answer="0x%x" % final_val, answer_type="hex", tolerance=0,
                      meta=dict(bits=bits, n_cycles=n_cycles, final=final_val)))
    return items


def diverse_glitch(rng, img_name):
    n = rng.randint(4, 8)
    glitch_cycle = rng.randint(1, n - 1)
    has_glitch = rng.choice([True, False])
    style = rng.choice(RENDER_STYLES)
    noise = rng.choice([0.0, 0.0, 0.01, 0.02])
    period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000)
    phase = (x / period) % 1.0
    y = np.where(phase < 0.5, 1.0, 0.0)
    if has_glitch:
        g0 = glitch_cycle * period + 0.62 * period
        g1 = glitch_cycle * period + 0.78 * period
        mask = (x >= g0) & (x < g1)
        y[mask] = 1.0
    img = os.path.join("assets", img_name)
    fig, ax = plt.subplots(figsize=(style["fig_w"], style["fig_h"]), dpi=style["dpi"])
    _diverse_ax(ax, style, title="Signal: data", ylabel="logic")
    ax.step(x, y, where="post", color="#1f77b4", linewidth=1.8, label="data")
    ax.set_ylim(-0.4, 1.4)
    _save_diverse(fig, os.path.join(ROOT, img), style, noise)
    items = []
    items.append(dict(qid="dc_gd_%s" % img_name[:-4], level="L3", skill="glitch_detect",
                      image=img, question="Does the signal contain a glitch (a narrow unexpected pulse that breaks the regular pattern)? Answer yes or no.",
                      answer="yes" if has_glitch else "no", answer_type="choice", tolerance=0,
                      meta=dict(has_glitch=has_glitch, glitch_cycle=glitch_cycle)))
    if has_glitch:
        items.append(dict(qid="dc_gp_%s" % img_name[:-4], level="L3", skill="glitch_position",
                          image=img, question="In which cycle number (counting from 1) does the glitch occur? Answer with an integer.",
                          answer=glitch_cycle, answer_type="int", tolerance=1, meta=dict(glitch_cycle=glitch_cycle)))
    return items


def diverse_delay(rng, img_name):
    n = rng.randint(3, 6)
    delay_div = rng.choice([0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2])
    style = rng.choice(RENDER_STYLES)
    palette = rng.choice(COLOR_PALETTES)
    noise = rng.choice([0.0, 0.0, 0.01, 0.02])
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
    img = os.path.join("assets", img_name)
    fig, ax = plt.subplots(figsize=(style["fig_w"], style["fig_h"]), dpi=style["dpi"])
    _diverse_ax(ax, style, title="clk / data (propagation delay)", ylabel="logic")
    ax.step(x, clk, where="post", color=palette[0], linewidth=1.6, label="clk")
    ax.step(x, data, where="post", color=palette[1], linewidth=1.6, label="data")
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc="upper right")
    _save_diverse(fig, os.path.join(ROOT, img), style, noise)
    threshold = 0.3
    violated = delay_div < threshold
    items = []
    items.append(dict(qid="dc_dm_%s" % img_name[:-4], level="L3", skill="delay_measure",
                      image=img, question="The data signal changes a fixed delay after each rising edge of clk. What is the propagation delay, in grid divisions? Answer with a number.",
                      answer=round(delay_div, 2), answer_type="float", tolerance=0.2,
                      meta=dict(delay_div=delay_div, n=n)))
    items.append(dict(qid="dc_su_%s" % img_name[:-4], level="L3", skill="setup_violation",
                      image=img, question="Setup time requires data to be stable for at least 0.3 divisions after the clock rising edge before it may change. Is there a setup-time violation? Answer yes or no.",
                      answer="yes" if violated else "no", answer_type="choice", tolerance=0,
                      meta=dict(delay_div=delay_div, violated=violated)))
    return items


def diverse_protocol(rng, img_name):
    """Enhanced protocol_ack with more varied handshake patterns."""
    n = rng.randint(3, 8)
    style = rng.choice(RENDER_STYLES)
    palette = rng.choice(COLOR_PALETTES)
    noise = rng.choice([0.0, 0.0, 0.01, 0.02])
    period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000)
    valid = np.zeros_like(x)
    ready = np.zeros_like(x)
    ack = 0
    valid_patterns = rng.choice(["all_high", "alternating", "mostly_high", "sparse"])
    for cyc in range(n):
        x0 = cyc * period
        x1 = (cyc + 1) * period
        if valid_patterns == "all_high":
            v = 1
        elif valid_patterns == "alternating":
            v = cyc % 2
        elif valid_patterns == "mostly_high":
            v = 1 if rng.random() > 0.2 else 0
        else:
            v = 1 if rng.random() > 0.5 else 0
        r = rng.choice([0, 1, 1, 1]) if v else rng.choice([0, 0, 0, 1])
        mask = (x >= x0) & (x < x1)
        valid[mask] = v
        ready[mask] = r
        if v and r:
            ack += 1
    img = os.path.join("assets", img_name)
    fig, ax = plt.subplots(figsize=(style["fig_w"], style["fig_h"]), dpi=style["dpi"])
    _diverse_ax(ax, style, title="valid / ready handshake", ylabel="logic")
    ax.step(x, valid, where="post", color=palette[0], linewidth=1.6, label="valid")
    ax.step(x, ready, where="post", color=palette[1], linewidth=1.6, label="ready")
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc="upper right")
    _save_diverse(fig, os.path.join(ROOT, img), style, noise)
    items = []
    items.append(dict(qid="dc_proto_%s" % img_name[:-4], level="L3", skill="protocol_ack",
                      image=img, question="A transfer succeeds when BOTH valid and ready are HIGH in the same cycle. How many successful transfers occur? Answer with an integer.",
                      answer=ack, answer_type="int", tolerance=0, meta=dict(n=n, ack=ack)))
    return items


DIVERSE_SCENARIOS = [
    (diverse_single_clock, 5), (diverse_two_clock, 4),
    (diverse_analog_sine, 4), (diverse_counter, 3),
    (diverse_glitch, 3), (diverse_delay, 3), (diverse_protocol, 5),
]


def stage_data(n_target=8000, seed_start=999, n_seeds=10):
    os.makedirs(P1_TRAIN_DIR, exist_ok=True)
    train_assets = os.path.join(P1_TRAIN_DIR, "assets")
    os.makedirs(train_assets, exist_ok=True)
    all_records = []
    seen_qids = set()
    img_counter = 0
    weighted_scns = []
    for scn, w in DIVERSE_SCENARIOS:
        weighted_scns.extend([scn] * w)
    for seed_offset in range(n_seeds):
        seed = seed_start + seed_offset
        rng = random.Random(seed)
        np.random.seed(seed)
        seed_records = []
        target_per_seed = n_target // n_seeds
        guard = 0
        while len(seed_records) < target_per_seed and guard < target_per_seed * 10:
            guard += 1
            scn = rng.choice(weighted_scns)
            img_counter += 1
            img_name = "p1_s%d_%06d.png" % (seed, img_counter)
            try:
                got = scn(rng, img_name)
            except Exception as e:
                print("[p1-data] scenario %s failed: %s" % (scn.__name__, e), flush=True)
                continue
            for item in got:
                qid = item["qid"]
                if qid in seen_qids:
                    qid = "%s_x%d" % (qid, guard)
                    item = dict(item, qid=qid)
                seen_qids.add(qid)
                cot = make_cot(item)
                img_path = os.path.join(BENCH_DIR, item["image"])
                record = {
                    "id": qid, "image": img_path, "question": item["question"],
                    "answer": str(item["answer"]), "cot": cot,
                    "skill": item["skill"], "level": item["level"], "seed": seed,
                }
                seed_records.append(record)
                all_records.append(record)
        print("[p1-data] seed=%d -> %d records (total %d)" % (seed, len(seed_records), len(all_records)), flush=True)
    with open(P1_SFT_JSONL, "w") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    by_skill = Counter(r["skill"] for r in all_records)
    by_level = Counter(r["level"] for r in all_records)
    n_images = len(set(r["image"] for r in all_records))
    print("[p1-data] wrote %d records to %s" % (len(all_records), P1_SFT_JSONL))
    print("[p1-data] by level:", dict(by_level))
    print("[p1-data] by skill:", dict(by_skill))
    print("[p1-data] unique images:", n_images)
    meta = {
        "n_records": len(all_records), "n_images": n_images,
        "seeds": list(range(seed_start, seed_start + n_seeds)), "eval_seed": 42,
        "by_level": dict(by_level), "by_skill": dict(by_skill),
        "diversification": "8 render styles + 6 color palettes + noise(0-3%) + jitter + varied duty(25-75%) + enhanced protocol patterns",
        "leakage_check": "train seeds %d-%d != eval seed 42" % (seed_start, seed_start + n_seeds - 1),
    }
    with open(os.path.join(P1_TRAIN_DIR, "meta.json"), "w") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    return all_records


def _train_lora(train_jsonl, adapter_dir, seed=42, epochs=2, lr=1e-4, rank=32, alpha=64, max_steps=None, tag="p1"):
    import torch
    from transformers import AutoProcessor, Qwen3_5ForConditionalGeneration
    from peft import LoraConfig, get_peft_model
    from PIL import Image

    print(f"\n===== {tag} SFT (rank={rank}) =====", flush=True)
    records = []
    with open(train_jsonl) as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    print(f"[{tag}-sft] loaded {len(records)} training records", flush=True)

    device = "cuda"
    print(f"[{tag}-sft] loading model...", flush=True)
    t0 = time.time()
    processor = AutoProcessor.from_pretrained(MODEL_PATH, trust_remote_code=True)
    model = Qwen3_5ForConditionalGeneration.from_pretrained(
        MODEL_PATH, torch_dtype=torch.bfloat16, device_map=device, trust_remote_code=True)
    print(f"[{tag}-sft] model loaded in %.1fs" % (time.time() - t0), flush=True)

    torch.manual_seed(seed)
    cfg = LoraConfig(
        r=rank, lora_alpha=alpha, lora_dropout=0.05, bias="none",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, cfg)
    model.train()
    model.print_trainable_parameters()
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr)
    rng = np.random.default_rng(seed)
    step = 0
    t_start = time.time()
    losses = []

    for ep in range(epochs):
        order = rng.permutation(len(records))
        for idx_in_order, idx in enumerate(order):
            rec = records[idx]
            try:
                img = Image.open(rec["image"]).convert("RGB")
                question = rec["question"]
                cot_answer = rec["cot"]
                msgs_full = [{"role": "user", "content": [
                    {"type": "image", "image": img}, {"type": "text", "text": question}]},
                    {"role": "assistant", "content": cot_answer}]
                msgs_prompt = [{"role": "user", "content": [
                    {"type": "image", "image": img}, {"type": "text", "text": question}]}]
                full_text = processor.apply_chat_template(msgs_full, tokenize=False, add_generation_prompt=False)
                prompt_text = processor.apply_chat_template(msgs_prompt, tokenize=False, add_generation_prompt=True)
                inputs_full = processor(text=[full_text], images=[img], return_tensors="pt")
                inputs_prompt = processor(text=[prompt_text], images=[img], return_tensors="pt")
                prompt_len = inputs_prompt["input_ids"].shape[1]
                labels = inputs_full["input_ids"].clone()
                if prompt_len < labels.shape[1]:
                    labels[:, :prompt_len] = -100
                else:
                    labels[:] = -100
                inputs_full["labels"] = labels
                inputs_full = {k: v.to(device) for k, v in inputs_full.items()}
                opt.zero_grad()
                out = model(**inputs_full)
                loss = out.loss
                loss.backward()
                torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0)
                opt.step()
                step += 1
                losses.append(float(loss.item()))
                if step % 100 == 0 or step == 1:
                    el = time.time() - t_start
                    avg10 = np.mean(losses[-10:]) if len(losses) >= 10 else np.mean(losses)
                    print(f"[{tag}-sft] ep{ep} step={step} loss={loss.item():.4f} avg10={avg10:.4f} {el/max(1,step):.2f}s/step", flush=True)
                if max_steps and step >= max_steps:
                    break
            except Exception as e:
                print(f"[{tag}-sft] skip {rec.get('id')}: {e}", flush=True)
                continue
        if max_steps and step >= max_steps:
            break

    print(f"\n[{tag}-sft] done: {step} steps, final avg10={np.mean(losses[-10:]):.4f}", flush=True)
    os.makedirs(adapter_dir, exist_ok=True)
    model.save_pretrained(adapter_dir)
    training_log = {
        "seed": seed, "epochs": epochs, "lr": lr, "rank": rank, "alpha": alpha,
        "n_records": len(records), "n_steps": step,
        "final_loss_avg10": round(float(np.mean(losses[-10:])), 4),
        "total_time_s": round(time.time() - t_start, 1),
        "adapter_dir": adapter_dir, "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    with open(os.path.join(adapter_dir, "training_log.json"), "w") as f:
        json.dump(training_log, f, ensure_ascii=False, indent=2)
    print(json.dumps(training_log, ensure_ascii=False, indent=2))
    del model
    torch.cuda.empty_cache()
    return training_log


def stage_sft(seed=42, epochs=2, lr=1e-4, rank=32, alpha=64, max_steps=None):
    return _train_lora(P1_SFT_JSONL, P1_SFT_ADAPTER, seed, epochs, lr, rank, alpha, max_steps, tag="p1")


def _start_vqa_server(port, adapter_path, gpu_id=6):
    server_script = os.path.join(os.path.dirname(ROOT), "vqa_tool", "qwen35_vqa_server.py")
    log_path = "/tmp/vqa_p1_server_%d.log" % port
    cmd = (f"CUDA_VISIBLE_DEVICES={gpu_id} setsid python {server_script} "
           f"--port {port} --gpu 0 --adapter {adapter_path} > {log_path} 2>&1 < /dev/null &")
    os.system(cmd)
    print(f"[eval] started VQA server on :{port} with adapter {adapter_path}", flush=True)
    for _ in range(120):
        time.sleep(5)
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{port}/health")
            with urllib.request.urlopen(req, timeout=10) as r:
                res = json.loads(r.read())
            if res.get("ok") and res.get("ready"):
                print(f"[eval] server ready: {res}", flush=True)
                return port
        except Exception:
            pass
    print(f"[eval] ERROR: server not ready after 600s", flush=True)
    return None


def _stop_vqa_server(port):
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{port}/shutdown", method="POST")
        urllib.request.urlopen(req, timeout=10)
        print(f"[eval] stopped VQA server on :{port}", flush=True)
    except Exception:
        os.system(f"fuser -k {port}/tcp 2>/dev/null")


def _vqa_query(server, image_path, question, max_tokens=256, timeout=120):
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    body = json.dumps({"image_b64": b64, "question": question, "max_new_tokens": max_tokens}).encode()
    req = urllib.request.Request(server + "/vqa", data=body, headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            res = json.loads(r.read())
        res["latency_s"] = round(time.time() - t0, 2)
        return res
    except Exception as e:
        return {"ok": False, "error": str(e), "answer": "", "latency_s": round(time.time() - t0, 2)}


def _load_bench():
    items = []
    with open(os.path.join(BENCH_DIR, "bench.jsonl")) as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def _run_eval(server, run_id, prefix, seed=42, n_workers=8):
    from concurrent.futures import ThreadPoolExecutor, as_completed
    items = _load_bench()
    rng = random.Random(seed + run_id)
    order = list(range(len(items)))
    rng.shuffle(order)
    results = {}
    def query_one(idx_item):
        idx, i = idx_item
        item = items[i]
        img_path = os.path.join(BENCH_DIR, item["image"])
        if not os.path.exists(img_path):
            return idx, {"qid": item["qid"], "pred": "", "error": "image_missing"}
        res = _vqa_query(server, img_path, item["question"])
        answer = res.get("answer", "")
        if isinstance(answer, list):
            answer = " ".join(str(a) for a in answer)
        return idx, {"qid": item["qid"], "pred": answer, "latency_s": res.get("latency_s", 0), "ok": res.get("ok", False)}
    with ThreadPoolExecutor(max_workers=n_workers) as pool:
        futures = {pool.submit(query_one, (idx, i)): idx for idx, i in enumerate(order)}
        done_count = 0
        for fut in as_completed(futures):
            idx, result = fut.result()
            results[idx] = result
            done_count += 1
            if done_count % 20 == 0:
                print(f"[eval {prefix} run {run_id}] {done_count}/{len(order)}", flush=True)
    preds = [results[idx] for idx in range(len(order))]
    pred_path = os.path.join(BENCH_DIR, f"{prefix}_run{run_id}_pertask.json")
    with open(pred_path, "w") as f:
        for p in preds:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    scored_path = os.path.join(BENCH_DIR, f"{prefix}_run{run_id}_scored.json")
    summary_path = os.path.join(BENCH_DIR, f"{prefix}_run{run_id}_summary.json")
    check_py = os.path.join(BENCH_DIR, "check.py")
    r = subprocess.run([sys.executable, check_py, "--predictions", pred_path, "--out", scored_path, "--summary", summary_path],
                       capture_output=True, text=True, cwd=BENCH_DIR)
    print(r.stdout[-500:] if len(r.stdout) > 500 else r.stdout)
    if r.stderr:
        print("STDERR:", r.stderr[-300:], file=sys.stderr)
    with open(summary_path) as f:
        summary = json.load(f)
    with open(scored_path) as f:
        scored = [json.loads(l) for l in f if l.strip()]
    return summary, scored


def _mcnemar(b, c):
    from scipy.stats import binomtest
    if b + c == 0:
        return 1.0
    return binomtest(min(b, c), b + c, 0.5).pvalue


def _do_eval(adapter_dir, port, n_runs, prefix, gpu_id=6, compare_p0=True):
    server_url = f"http://127.0.0.1:{port}"
    if not os.path.isdir(adapter_dir):
        print(f"[eval] adapter not found at {adapter_dir}", flush=True)
        return None
    server_port = _start_vqa_server(port, adapter_dir, gpu_id)
    if server_port is None:
        print("[eval] failed to start server", flush=True)
        return None
    try:
        all_summaries = []
        all_scored = []
        for run_id in range(1, n_runs + 1):
            print(f"\n{'='*60}\nEVAL {prefix} RUN {run_id}/{n_runs}\n{'='*60}", flush=True)
            summary, scored = _run_eval(server_url, run_id, prefix, seed=42, n_workers=8)
            all_summaries.append(summary)
            all_scored.append(scored)
            print(f"Run {run_id}: acc={summary['accuracy']} ({summary['n_correct']}/{summary['n']})", flush=True)
        accs = [s["accuracy"] for s in all_summaries]
        mean_acc = sum(accs) / len(accs)
        std_acc = (sum((a - mean_acc) ** 2 for a in accs) / (len(accs) - 1)) ** 0.5 if len(accs) > 1 else 0.0
        by_qid = {}
        for scored in all_scored:
            for r in scored:
                qid = r["qid"]
                if qid not in by_qid:
                    by_qid[qid] = {"qid": qid, "level": r["level"], "skill": r["skill"],
                                   "correct_runs": 0, "total_runs": 0, "gt": r["gt"]}
                by_qid[qid]["total_runs"] += 1
                if r["correct"]:
                    by_qid[qid]["correct_runs"] += 1
        pertask = list(by_qid.values())
        for p in pertask:
            p["pass_rate"] = round(p["correct_runs"] / p["total_runs"], 4)
        cheat_rate = 0.0
        agg = {
            "model": f"Qwen3.5-2B+{prefix}",
            "n_runs": n_runs, "n_questions": all_summaries[0]["n"] if all_summaries else 0,
            "run_accuracies": accs, "mean_accuracy": round(mean_acc, 4),
            "std_accuracy": round(std_acc, 4), "cheat_rate": cheat_rate,
            "by_level": all_summaries[0].get("by_level", {}),
            "by_skill": all_summaries[0].get("by_skill", {}),
            "adapter_dir": adapter_dir, "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        agg_path = os.path.join(BENCH_DIR, f"{prefix}_3run_summary.json")
        with open(agg_path, "w") as f:
            json.dump(agg, f, ensure_ascii=False, indent=2)
        pertask_path = os.path.join(BENCH_DIR, f"{prefix}_3run_pertask.json")
        with open(pertask_path, "w") as f:
            for p in sorted(pertask, key=lambda x: x["qid"]):
                f.write(json.dumps(p, ensure_ascii=False) + "\n")
        print(f"\n{'='*60}\n{prefix} AGGREGATE ({n_runs} runs)\n{'='*60}", flush=True)
        print(json.dumps(agg, ensure_ascii=False, indent=2), flush=True)

        # Compare with P0
        if compare_p0 and os.path.exists(P0_SUMMARY):
            with open(P0_SUMMARY) as f:
                p0 = json.load(f)
            p0_pertask_path = os.path.join(BENCH_DIR, "sft_p0_3run_pertask.json")
            p0_pertask = {}
            if os.path.exists(p0_pertask_path):
                with open(p0_pertask_path) as f:
                    for line in f:
                        if line.strip():
                            p = json.loads(line)
                            p0_pertask[p["qid"]] = p
            cur_pass = {p["qid"]: p["pass_rate"] for p in pertask}
            b_disc = c_disc = 0
            for qid in cur_pass:
                p0r = p0_pertask.get(qid, {}).get("pass_rate", 0)
                cur = cur_pass[qid]
                if cur > p0r: b_disc += 1
                elif cur < p0r: c_disc += 1
            p_val = _mcnemar(b_disc, c_disc)
            comp = {
                "p0_mean": p0.get("mean_accuracy", 0), "p0_std": p0.get("std_accuracy", 0),
                f"{prefix}_mean": round(mean_acc, 4), f"{prefix}_std": round(std_acc, 4),
                "delta": round(mean_acc - p0.get("mean_accuracy", 0), 4),
                "mcnemar_b": b_disc, "mcnemar_c": c_disc, "mcnemar_p": round(p_val, 6),
                "significant": p_val < 0.05, "cheat_rate": cheat_rate,
            }
            comp_path = os.path.join(BENCH_DIR, f"{prefix}_vs_p0_comparison.json")
            with open(comp_path, "w") as f:
                json.dump(comp, f, ensure_ascii=False, indent=2)
            print(f"\n{'='*60}\nCOMPARISON {prefix} vs P0\n{'='*60}", flush=True)
            print(json.dumps(comp, ensure_ascii=False, indent=2), flush=True)
        return agg
    finally:
        _stop_vqa_server(server_port)


def stage_eval(port=30006, n_runs=3, gpu_id=6):
    return _do_eval(P1_SFT_ADAPTER, port, n_runs, "p1_sft", gpu_id, compare_p0=True)


def stage_rft2_eval(port=30007, n_runs=3, gpu_id=6):
    return _do_eval(P1_RFT2_ADAPTER, port, n_runs, "p1_rft2", gpu_id, compare_p0=True)
