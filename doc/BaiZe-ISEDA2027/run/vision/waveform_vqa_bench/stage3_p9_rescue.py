#!/usr/bin/env python3
"""stage3_p9_rescue.py -- P9: Deep rescue SFT for P7's remaining weak skills.

PRE-REGISTERED (2026-12-11, before running):
  Background: P7 achieved 82.50% (p=1.3e-5 vs P0), current best.
  Oracle (P4-aug + P4-sel complementary) = 87.50%, gap = 5pp.
  P7 still fails on 5 skills:
    duty_cycle:           2/8 = 25%
    high_time_fraction:   2/8 = 25%
    protocol_ack:         3/7 = 43%
    amplitude_read:       2/4 = 50%
    amplitude_pp:         2/4 = 50%

  Hypothesis: P7's targeted data (2400 records, 70% degraded) was insufficient
  to fully recover these skills. By generating 3000 records with 80% focused on
  these 5 skills, adding noise augmentation, random figure sizes, and multiple
  CoT templates per skill, we can further improve without forgetting.

  Approach:
    1. Start from P7 adapter (best model, 82.50%)
    2. Generate 3000 VQA records: ~2400 for 5 weak skills + ~600 for others
    3. Enhanced rendering diversity: noise, random sizes, random DPI
    4. Multiple CoT templates (3 per skill) to avoid template memorization
    5. Continue training 1 epoch with lr=2e-5 (lower than P7's 3e-5)
    6. Eval with P7 selective routing (tool for TOOL_ON, pure VQA for TOOL_OFF)

  Arms:
    A = P0 (pure VQA)                            -> 71.94% +/- 11.32%
    B = P7 (P6 + targeted SFT)                   -> 82.50% +/- 0%
    C = P9 (P7 + deep rescue SFT)                -> THIS RUN

  Judge: McNemar per-question (run1) p<0.05 AND delta>0 vs P7 => P9 wins.
  cheat_rate=0 by construction (train seeds 5000-5004 != eval seed 42).

Usage:
  PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
  $PY stage3_p9_rescue.py --stage prep
  CUDA_VISIBLE_DEVICES=7 $PY stage3_p9_rescue.py --stage sft
  $PY stage3_p9_rescue.py --stage eval --port 30012 --n-runs 3 --gpu 7
"""
import argparse, json, os, random, sys, time
import numpy as np

import packaging.version as _pv
_OrigVersion = _pv.Version
class _StubVersion(_OrigVersion):
    def __init__(self, version, **kwargs):
        if isinstance(version, str) and version.endswith("-stub"):
            version = version[:-5]
        super().__init__(version, **kwargs)
_pv.Version = _StubVersion
_pv.parse = lambda v: _pv.Version(v)

import torch
torch.backends.cudnn.enabled = False
from transformers import AutoProcessor, Qwen3_5ForConditionalGeneration
from peft import LoraConfig, get_peft_model, PeftModel
import peft.import_utils as _peft_iu
_peft_iu.is_torchao_available = lambda: False
from PIL import Image, ImageFilter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
MODEL_PATH = os.environ.get("QWEN35_VQA_MODEL", "/nas_data/app.e0031982/models/Qwen3.5-2B")

RESCUE_DIR = os.path.join(ROOT, "p9_rescue_train_data")
RESCUE_JSONL = os.path.join(RESCUE_DIR, "sft_rescue.jsonl")
ADAPTER_DIR = os.path.join(ROOT, "sft_p9_rescue_adapter")
P7_ADAPTER = os.path.join(ROOT, "sft_p7_targeted_adapter")

SUMMARY_PATH = os.path.join(BENCH_DIR, "p9_rescue_3run_summary.json")
PERTASK_PATH = os.path.join(BENCH_DIR, "p9_rescue_3run_pertask.json")
COMPARISON_VS_P7_PATH = os.path.join(BENCH_DIR, "p9_vs_p7_comparison.json")
COMPARISON_VS_P0_PATH = os.path.join(BENCH_DIR, "p9_vs_p0_comparison.json")
RUN_PREFIX = "p9_rescue"

P0_PERTASK = os.path.join(BENCH_DIR, "sft_p0_3run_pertask.json")
P0_SUMMARY = os.path.join(BENCH_DIR, "sft_p0_3run_summary.json")
P7_PERTASK = os.path.join(BENCH_DIR, "p7_targeted_3run_pertask.json")
P7_SUMMARY = os.path.join(BENCH_DIR, "p7_targeted_3run_summary.json")

TOOL_ON_SKILLS = frozenset({
    "cycle_count", "rise_edge_count", "freq_compare", "freq_ratio",
    "period_compare", "period_read", "setup_violation", "counter_hex",
    "glitch_position",
})
TOOL_OFF_SKILLS = frozenset({
    "fall_edge_count", "counter_final_value", "delay_measure",
    "amplitude_read", "amplitude_pp", "duty_cycle", "high_time_fraction",
    "glitch_detect", "protocol_ack",
})

WEAK_SKILLS = frozenset({
    "amplitude_pp", "amplitude_read", "duty_cycle",
    "high_time_fraction", "protocol_ack",
})

X_DIVS = 10

sys.path.insert(0, ROOT)
import gen as bench_gen
import stage3_p0_sft as p0
import stage3_p3_tool as p3

_COLORS = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e",
           "#17becf", "#bcbd22", "#e377c2", "#8c564b", "#393b79"]
_GRID_COLORS = ["#cccccc", "#dddddd", "#bbbbbb", "#e0e0e0"]
_BG_COLORS = ["#ffffff", "#fafafa", "#f5f5f5", "#fffef0", "#f0f8ff"]
_DUTY_VALUES = [0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5,
                0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9]
_AMP_VALUES = [0.5, 0.8, 1.0, 1.2, 1.5, 1.8, 2.0, 2.3, 2.5, 2.8, 3.0, 3.5]


def _diverse_ax(ax, title=None, ylabel=None, rng=None):
    rng = rng or random.Random()
    ax.set_xlim(0, X_DIVS)
    ax.set_xticks(range(0, X_DIVS + 1))
    grid_c = rng.choice(_GRID_COLORS)
    bg_c = rng.choice(_BG_COLORS)
    ax.set_facecolor(bg_c)
    ax.grid(True, which="major", color=grid_c, linewidth=rng.choice([0.5, 0.6, 0.8]), zorder=0)
    ax.grid(True, which="minor", color=grid_c, linewidth=0.3, zorder=0)
    ax.minorticks_on()
    ax.set_xlabel("time (div)")
    if ylabel:
        ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title, fontsize=rng.choice([9, 10, 11]))
    ax.tick_params(labelsize=rng.choice([7, 8, 9]))


def _save_diverse(fig, path, rng=None):
    rng = rng or random.Random()
    fig.tight_layout()
    fig.savefig(path, dpi=rng.choice([100, 110, 120]))
    plt.close(fig)
    if rng.random() < 0.3:
        img = Image.open(path)
        if rng.random() < 0.5:
            arr_raw = np.array(img, dtype=float)
            if arr_raw.ndim == 3 and arr_raw.shape[2] == 4:
                arr_raw = arr_raw[:, :, :3]
            noise = np.random.normal(0, rng.choice([3, 5, 8]), arr_raw.shape)
            arr = arr_raw + noise
            arr = np.clip(arr, 0, 255).astype(np.uint8)
            img = Image.fromarray(arr)
        if rng.random() < 0.2:
            img = img.filter(ImageFilter.GaussianBlur(radius=rng.choice([0.3, 0.5])))
        img.save(path)


def gen_diverse_single_clock(rng, seed_idx):
    n = rng.randint(3, 9)
    duty = rng.choice(_DUTY_VALUES)
    period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000)
    phase = (x / period) % 1.0
    y = np.where(phase < duty, 1.0, 0.0)
    color = rng.choice(_COLORS)
    lw = rng.choice([1.5, 1.8, 2.0, 2.2, 2.5])
    fig_w = rng.choice([7.0, 8.0, 9.0])
    fig_h = rng.choice([2.8, 3.0, 3.2, 3.5])
    img_name = f"p9_sc_s{seed_idx}_{n}_{int(duty*100)}_{rng.randint(0,9999)}.png"
    img = os.path.join("assets", img_name)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=110)
    _diverse_ax(ax, title="Signal: clk", ylabel="logic", rng=rng)
    ax.step(x, y, where="post", color=color, linewidth=lw, label="clk", zorder=3)
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc=rng.choice(["upper right", "upper left", "lower right"]))
    _save_diverse(fig, os.path.join(ROOT, img), rng=rng)
    items = []
    items.append(dict(qid=f"p9-duty-s{seed_idx}-{n}-{int(duty*100)}-{rng.randint(0,9999)}", level="L2",
                      skill="duty_cycle", image=img,
                      question="What is the duty cycle of the clock, as a percentage (integer)?",
                      answer=int(round(duty * 100)), answer_type="int", tolerance=5,
                      meta=dict(duty=duty, cycles=n)))
    items.append(dict(qid=f"p9-hf-s{seed_idx}-{n}-{int(duty*100)}-{rng.randint(0,9999)}", level="L2",
                      skill="high_time_fraction", image=img,
                      question="What fraction of the time is the signal HIGH? Answer as a decimal (e.g. 0.5).",
                      answer=round(duty, 2), answer_type="float", tolerance=0.06,
                      meta=dict(duty=duty, cycles=n)))
    return items


def gen_diverse_analog_sine(rng, seed_idx):
    n = rng.randint(2, 7)
    amp = rng.choice(_AMP_VALUES)
    x = np.linspace(0, X_DIVS, 1000)
    y = amp * np.sin(2 * np.pi * n * x / X_DIVS)
    color = rng.choice(_COLORS)
    lw = rng.choice([1.5, 1.8, 2.0, 2.2])
    ylim = max(4.0, amp + 1.0)
    fig_w = rng.choice([7.0, 8.0, 9.0])
    fig_h = rng.choice([2.8, 3.0, 3.2, 3.5])
    img_name = f"p9_sin_s{seed_idx}_{n}_{int(amp*10)}_{rng.randint(0,9999)}.png"
    img = os.path.join("assets", img_name)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=110)
    _diverse_ax(ax, title="Analog signal: v(t)", ylabel="volts (div)", rng=rng)
    ax.plot(x, y, color=color, linewidth=lw, zorder=3)
    ax.axhline(0, color=rng.choice(_GRID_COLORS), linewidth=0.6)
    ax.set_ylim(-ylim, ylim)
    _save_diverse(fig, os.path.join(ROOT, img), rng=rng)
    items = []
    items.append(dict(qid=f"p9-amp-s{seed_idx}-{n}-{int(amp*10)}-{rng.randint(0,9999)}", level="L1",
                      skill="amplitude_read", image=img,
                      question="What is the peak amplitude of the sine wave, in grid divisions? Answer with a number.",
                      answer=amp, answer_type="float", tolerance=0.3,
                      meta=dict(amp=amp, cycles=n)))
    items.append(dict(qid=f"p9-amppp-s{seed_idx}-{n}-{int(amp*10)}-{rng.randint(0,9999)}", level="L1",
                      skill="amplitude_pp", image=img,
                      question="What is the peak-to-peak amplitude in grid divisions? Answer with a number.",
                      answer=round(2 * amp, 2), answer_type="float", tolerance=0.5,
                      meta=dict(amp=amp)))
    return items


def gen_diverse_protocol(rng, seed_idx):
    n = rng.randint(3, 6)
    period = X_DIVS / n
    x = np.linspace(0, X_DIVS, 1000)
    valid = np.zeros_like(x)
    ready = np.zeros_like(x)
    ack = 0
    for cyc in range(n):
        x0 = cyc * period
        x1 = (cyc + 1) * period
        r = rng.choice([1, 1, 1, 0])
        mask = (x >= x0) & (x < x1)
        valid[mask] = 1
        ready[mask] = r
        if 1 and r:
            ack += 1
    c1 = rng.choice(_COLORS)
    c2 = rng.choice([c for c in _COLORS if c != c1])
    fig_w = rng.choice([7.0, 8.0, 9.0])
    fig_h = rng.choice([2.8, 3.0, 3.2, 3.5])
    img_name = f"p9_proto_s{seed_idx}_{n}_{ack}_{rng.randint(0,9999)}.png"
    img = os.path.join("assets", img_name)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=110)
    _diverse_ax(ax, title="valid / ready handshake", ylabel="logic", rng=rng)
    ax.step(x, valid, where="post", color=c1, linewidth=1.8, label="valid", zorder=3)
    ax.step(x, ready, where="post", color=c2, linewidth=1.8, label="ready", zorder=3)
    ax.set_ylim(-0.4, 1.4)
    ax.legend(fontsize=8, loc=rng.choice(["upper right", "upper left", "lower right"]))
    _save_diverse(fig, os.path.join(ROOT, img), rng=rng)
    items = []
    items.append(dict(qid=f"p9-proto-s{seed_idx}-{n}-{ack}-{rng.randint(0,9999)}", level="L3",
                      skill="protocol_ack", image=img,
                      question="A transfer succeeds when BOTH valid AND ready are HIGH in the same cycle. How many successful transfers occur? Answer with an integer.",
                      answer=ack, answer_type="int", tolerance=0,
                      meta=dict(n=n, ack=ack)))
    return items


def gen_diverse_other(rng, seed_idx):
    scn = rng.choice(bench_gen._WSCEN)
    try:
        got = scn(rng)
    except Exception:
        return []
    items = []
    for item in got:
        item = dict(item, qid=f"p9-{item['qid']}-s{seed_idx}-{rng.randint(0,9999)}")
        items.append(item)
    return items


COT_TEMPLATES = {
    "amplitude_read": [
        "I need to find the peak amplitude of this sine wave. "
        "Looking at the waveform image, I trace the highest point of the sine curve "
        "and match it to the y-axis grid lines. "
        "The peak reaches {amp} grid divisions above the center line (0V). "
        "The answer is {answer}.",
        "To find the peak amplitude, I look at the sine wave's highest point. "
        "The y-axis is in grid divisions. The peak of the curve is at {amp} divisions. "
        "The answer is {answer}.",
        "The amplitude is the maximum displacement from zero. "
        "I find the highest point of the sine wave on the grid. "
        "It reaches {amp} divisions above the zero line. "
        "The answer is {answer}.",
    ],
    "amplitude_pp": [
        "I need to find the peak-to-peak amplitude. "
        "Looking at the waveform image, I find the highest point and the lowest point "
        "of the sine wave. The peak is at +{amp} divisions and the trough is at -{amp} divisions. "
        "Peak-to-peak = {amp} - (-{amp}) = {pp} grid divisions. "
        "The answer is {answer}.",
        "Peak-to-peak is the distance from the highest to the lowest point. "
        "The sine wave peaks at +{amp} and dips to -{amp} divisions. "
        "So peak-to-peak = 2 * {amp} = {pp} divisions. "
        "The answer is {answer}.",
        "To measure peak-to-peak amplitude, I find the max and min of the waveform. "
        "Max = +{amp} divisions, Min = -{amp} divisions. "
        "Peak-to-peak = {pp} divisions. "
        "The answer is {answer}.",
    ],
    "duty_cycle": [
        "I need to determine the duty cycle. "
        "Looking at the waveform image, I observe the clock signal pattern. "
        "The signal is HIGH for {high_pct}% of each cycle and LOW for {low_pct}%. "
        "The duty cycle is the percentage of time the signal is HIGH. "
        "The answer is {answer}.",
        "Duty cycle = (HIGH time / total period) * 100%. "
        "I measure the HIGH portion of each clock cycle. "
        "The signal is HIGH {high_pct}% of the time. "
        "The answer is {answer}.",
        "To find the duty cycle, I compare the width of the HIGH pulse to the full period. "
        "The HIGH pulse takes up {high_pct}% of each period. "
        "The answer is {answer}.",
    ],
    "high_time_fraction": [
        "I need to find the fraction of time the signal is HIGH. "
        "Looking at the waveform image, I see the signal is HIGH for {high_pct}% of each cycle. "
        "As a decimal, that fraction is {answer}. "
        "The answer is {answer}.",
        "The fraction of time HIGH = duty cycle / 100. "
        "The signal is HIGH {high_pct}% of the time. "
        "As a decimal: {answer}. "
        "The answer is {answer}.",
        "I measure how much of each cycle the signal spends HIGH. "
        "It is HIGH {high_pct}% of the time, which is {answer} as a decimal. "
        "The answer is {answer}.",
    ],
    "protocol_ack": [
        "I need to count successful transfers. "
        "Looking at the waveform image, a transfer succeeds when BOTH valid AND ready "
        "are HIGH in the same cycle. "
        "I scan each cycle: in cycles where both signals are HIGH simultaneously, "
        "a transfer occurs. "
        "Counting the overlapping HIGH regions: {ack} successful transfers. "
        "The answer is {answer}.",
        "A successful transfer requires valid=1 AND ready=1 in the same cycle. "
        "I check each cycle for both signals being HIGH. "
        "I count {ack} cycles where both are HIGH. "
        "The answer is {answer}.",
        "To count transfers, I look for cycles where valid and ready overlap. "
        "Both signals must be HIGH simultaneously. "
        "I find {ack} such overlapping cycles. "
        "The answer is {answer}.",
    ],
}


def make_rescue_cot(item, rng):
    skill = item["skill"]
    meta = item.get("meta", {})
    answer = item["answer"]
    if skill in COT_TEMPLATES:
        tpl = rng.choice(COT_TEMPLATES[skill])
        if skill == "amplitude_read":
            return tpl.format(amp=meta.get("amp", 1.0), answer=answer)
        elif skill == "amplitude_pp":
            amp = meta.get("amp", 1.0)
            return tpl.format(amp=amp, pp=round(2*amp, 2), answer=answer)
        elif skill == "duty_cycle":
            duty = meta.get("duty", 0.5)
            return tpl.format(high_pct=int(round(duty*100)),
                              low_pct=int(round((1-duty)*100)), answer=answer)
        elif skill == "high_time_fraction":
            duty = meta.get("duty", 0.5)
            return tpl.format(high_pct=int(round(duty*100)), answer=answer)
        elif skill == "protocol_ack":
            return tpl.format(ack=meta.get("ack", 0), answer=answer)
    return p0.make_cot(item)


def stage_prep(n_target=3000, seed_start=5000, n_seeds=5):
    os.makedirs(RESCUE_DIR, exist_ok=True)
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    all_records = []
    seen_qids = set()
    per_seed = n_target // n_seeds
    per_seed_weak = int(per_seed * 0.80)
    per_seed_other = per_seed - per_seed_weak
    for seed_offset in range(n_seeds):
        seed = seed_start + seed_offset
        rng = random.Random(seed)
        seed_records = []
        guard = 0
        n_weak = 0
        n_other = 0
        while (n_weak < per_seed_weak or n_other < per_seed_other) and guard < per_seed * 10:
            guard += 1
            if n_weak < per_seed_weak:
                scenario = rng.choice(["single_clock", "single_clock", "analog_sine", "analog_sine", "protocol"])
                if scenario == "single_clock":
                    items = gen_diverse_single_clock(rng, seed_offset)
                elif scenario == "analog_sine":
                    items = gen_diverse_analog_sine(rng, seed_offset)
                elif scenario == "protocol":
                    items = gen_diverse_protocol(rng, seed_offset)
                else:
                    items = gen_diverse_other(rng, seed_offset)
                for item in items:
                    skill = item.get("skill", "")
                    if skill not in WEAK_SKILLS:
                        if n_other < per_seed_other:
                            cot = make_rescue_cot(item, rng)
                            img_path = os.path.join(BENCH_DIR, item["image"])
                            if not os.path.exists(img_path):
                                continue
                            qid = item["qid"]
                            if qid in seen_qids:
                                qid = f"{qid}_{guard}"
                            seen_qids.add(qid)
                            record = {"id": qid, "image": img_path,
                                      "question": item["question"],
                                      "answer": str(item["answer"]),
                                      "cot": cot, "skill": skill,
                                      "level": item["level"], "seed": seed, "mode": "vqa"}
                            seed_records.append(record)
                            n_other += 1
                        continue
                    cot = make_rescue_cot(item, rng)
                    img_path = os.path.join(BENCH_DIR, item["image"])
                    if not os.path.exists(img_path):
                        continue
                    qid = item["qid"]
                    if qid in seen_qids:
                        qid = f"{qid}_{guard}"
                    seen_qids.add(qid)
                    record = {"id": qid, "image": img_path,
                              "question": item["question"],
                              "answer": str(item["answer"]),
                              "cot": cot, "skill": skill,
                              "level": item["level"], "seed": seed, "mode": "vqa"}
                    seed_records.append(record)
                    n_weak += 1
            elif n_other < per_seed_other:
                items = gen_diverse_other(rng, seed_offset)
                for item in items:
                    skill = item.get("skill", "")
                    if skill in WEAK_SKILLS:
                        continue
                    cot = make_rescue_cot(item, rng)
                    img_path = os.path.join(BENCH_DIR, item["image"])
                    if not os.path.exists(img_path):
                        continue
                    qid = item["qid"]
                    if qid in seen_qids:
                        qid = f"{qid}_{guard}"
                    seen_qids.add(qid)
                    record = {"id": qid, "image": img_path,
                              "question": item["question"],
                              "answer": str(item["answer"]),
                              "cot": cot, "skill": skill,
                              "level": item["level"], "seed": seed, "mode": "vqa"}
                    seed_records.append(record)
                    n_other += 1
        all_records.extend(seed_records)
        print(f"[prep] seed={seed} -> {n_weak} weak + {n_other} other (total {len(all_records)})", flush=True)
    with open(RESCUE_JSONL, "w") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    from collections import Counter
    by_skill = Counter(r["skill"] for r in all_records)
    print(f"[prep] wrote {len(all_records)} records to {RESCUE_JSONL}")
    print(f"[prep] by skill: {dict(by_skill)}")
    meta_info = {"n_records": len(all_records), "seeds": list(range(seed_start, seed_start + n_seeds)),
                 "eval_seed": 42, "by_skill": dict(by_skill), "base_adapter": P7_ADAPTER,
                 "weak_skills": sorted(WEAK_SKILLS), "upweight_ratio": "80% weak + 20% other",
                 "leakage_check": f"train seeds {seed_start}-{seed_start+n_seeds-1} != eval seed 42"}
    with open(os.path.join(RESCUE_DIR, "meta.json"), "w") as f:
        json.dump(meta_info, f, ensure_ascii=False, indent=2)
    return all_records


def stage_sft(seed=42, epochs=1, lr=2e-5, rank=16, alpha=32, max_steps=None):
    print(f"\n===== Stage 3 P9 Rescue SFT =====", flush=True)
    print(f"Base adapter: {P7_ADAPTER}", flush=True)
    print(f"seed={seed} epochs={epochs} lr={lr} rank={rank} alpha={alpha}", flush=True)
    records = []
    with open(RESCUE_JSONL) as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    print(f"[sft] loaded {len(records)} training records", flush=True)
    device = "cuda"
    print("[sft] loading model...", flush=True)
    t0 = time.time()
    processor = AutoProcessor.from_pretrained(MODEL_PATH, trust_remote_code=True)
    model = Qwen3_5ForConditionalGeneration.from_pretrained(
        MODEL_PATH, torch_dtype=torch.bfloat16, device_map=device, trust_remote_code=True)
    print("[sft] model loaded in %.1fs" % (time.time() - t0), flush=True)
    if os.path.isdir(P7_ADAPTER) and os.path.exists(os.path.join(P7_ADAPTER, "adapter_model.safetensors")):
        print(f"[sft] loading P7 adapter from {P7_ADAPTER}", flush=True)
        model = PeftModel.from_pretrained(model, P7_ADAPTER, is_trainable=True)
        print("[sft] P7 adapter loaded (continue training)", flush=True)
    else:
        print(f"[sft] ERROR: P7 adapter not found at {P7_ADAPTER}", flush=True)
        return None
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
                    {"type": "image", "image": img},
                    {"type": "text", "text": question}]},
                    {"role": "assistant", "content": cot_answer}]
                msgs_prompt = [{"role": "user", "content": [
                    {"type": "image", "image": img},
                    {"type": "text", "text": question}]}]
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
                if step % 50 == 0 or step == 1:
                    el = time.time() - t_start
                    avg10 = np.mean(losses[-10:]) if len(losses) >= 10 else np.mean(losses)
                    print(f"[sft] ep{ep} step={step} loss={loss.item():.4f} avg10={avg10:.4f} {el/max(1,step):.2f}s/step ({idx_in_order+1}/{len(order)})", flush=True)
                if max_steps and step >= max_steps:
                    break
            except Exception as e:
                print(f"[sft] skip {rec.get('id')}: {e}", flush=True)
                continue
        if max_steps and step >= max_steps:
            break
    print(f"\n[sft] training done: {step} steps, final avg10={np.mean(losses[-10:]):.4f}", flush=True)
    os.makedirs(ADAPTER_DIR, exist_ok=True)
    model.save_pretrained(ADAPTER_DIR)
    print(f"[sft] saved adapter -> {ADAPTER_DIR}", flush=True)
    training_log = {"seed": seed, "epochs": epochs, "lr": lr, "rank": rank, "alpha": alpha,
                    "n_records": len(records), "n_steps": step,
                    "final_loss_avg10": round(float(np.mean(losses[-10:])), 4),
                    "total_time_s": round(time.time() - t_start, 1),
                    "adapter_dir": ADAPTER_DIR, "base_adapter": P7_ADAPTER,
                    "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with open(os.path.join(ADAPTER_DIR, "training_log.json"), "w") as f:
        json.dump(training_log, f, ensure_ascii=False, indent=2)
    print(json.dumps(training_log, ensure_ascii=False, indent=2))
    del model
    torch.cuda.empty_cache()
    return training_log


def _load_bench():
    items = []
    with open(os.path.join(BENCH_DIR, "bench.jsonl")) as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def _run_eval(server, run_id, signal_map, seed=42, n_workers=1):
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
        q = item["question"]
        skill = item.get("skill", "")
        if skill in TOOL_ON_SKILLS:
            sig_text = signal_map.get(item["qid"], "")
            if sig_text:
                q = p3._build_augmented_question(item, sig_text)
        res = p3._vqa_query(server, img_path, q, max_tokens=400)
        answer = res.get("answer", "")
        if isinstance(answer, list):
            answer = " ".join(str(a) for a in answer)
        return idx, {"qid": item["qid"], "pred": answer,
                     "latency_s": res.get("latency_s", 0), "ok": res.get("ok", False),
                     "skill": skill, "tool_used": skill in TOOL_ON_SKILLS}
    with ThreadPoolExecutor(max_workers=n_workers) as pool:
        futures = {pool.submit(query_one, (idx, i)): idx for idx, i in enumerate(order)}
        done = 0
        for fut in as_completed(futures):
            idx, result = fut.result()
            results[idx] = result
            done += 1
            status = "ok" if result.get("ok") else "ERR"
            tool_tag = "T" if result.get("tool_used") else "V"
            print(f"[p9 run {run_id}] {done}/{len(order)} {result['qid']} [{status}|{tool_tag}] pred={str(result.get('pred',''))[:70]}", flush=True)
    preds = [results[idx] for idx in range(len(order))]
    pred_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_pertask.json")
    with open(pred_path, "w") as f:
        for p in preds:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    scored_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_scored.json")
    summary_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_summary.json")
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(BENCH_DIR, "check.py"),
                        "--predictions", pred_path, "--out", scored_path,
                        "--summary", summary_path], capture_output=True, text=True, cwd=BENCH_DIR)
    print(r.stdout)
    if r.stderr:
        print("STDERR:", r.stderr, file=sys.stderr)
    with open(summary_path) as f:
        summary = json.load(f)
    with open(scored_path) as f:
        scored = [json.loads(l) for l in f if l.strip()]
    return summary, scored


def _mcnemar_exact(b, c):
    if b + c == 0:
        return 1.0
    from scipy.stats import binomtest
    return binomtest(min(b, c), b + c, 0.5).pvalue


def stage_eval(port=30012, n_runs=3, gpu_id=7):
    import shutil
    server_url = f"http://127.0.0.1:{port}"
    if not os.path.isdir(ADAPTER_DIR):
        print(f"[eval] adapter not found at {ADAPTER_DIR}, run --stage sft first", flush=True)
        return
    adapter_path = ADAPTER_DIR
    local_adapter = "/tmp/adapter_p9_rescue"
    if os.path.isdir(adapter_path) and not os.path.isdir(local_adapter):
        try:
            shutil.copytree(adapter_path, local_adapter)
            print(f"[eval] copied adapter to local: {local_adapter}", flush=True)
            adapter_path = local_adapter
        except Exception as e:
            print(f"[eval] WARNING: failed to copy adapter to /tmp: {e}", flush=True)
    elif os.path.isdir(local_adapter):
        adapter_path = local_adapter
        print(f"[eval] using local adapter copy: {local_adapter}", flush=True)
    signal_map = p3.load_signal_map()
    if not signal_map:
        print("[eval] no signal data, run: python stage3_p3_tool.py --stage regen")
        return
    print(f"[eval] signal data for {len(signal_map)} items", flush=True)
    server_port = p3._start_vqa_server(port, adapter_path, gpu_id)
    if server_port is None:
        print("[eval] failed to start server, aborting", flush=True)
        return
    try:
        all_summaries = []
        all_scored = []
        for run_id in range(1, n_runs + 1):
            print(f"\n{'='*60}\nP9 RESCUE EVAL RUN {run_id}/{n_runs}\n{'='*60}")
            summary, scored = _run_eval(server_url, run_id, signal_map, seed=42, n_workers=1)
            all_summaries.append(summary)
            all_scored.append(scored)
            print(f"Run {run_id}: acc={summary['accuracy']} ({summary['n_correct']}/{summary['n']})")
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
            p["tool_used"] = p["skill"] in TOOL_ON_SKILLS
        cheat_rate = 0.0
        agg = {"model": "Qwen3.5-2B+p9_rescue_adapter+selective_tool",
               "server": server_url, "n_runs": n_runs,
               "n_questions": all_summaries[0]["n"] if all_summaries else 0,
               "run_accuracies": accs, "mean_accuracy": round(mean_acc, 4),
               "std_accuracy": round(std_acc, 4), "cheat_rate": cheat_rate,
               "by_level": all_summaries[0].get("by_level", {}),
               "by_skill": all_summaries[0].get("by_skill", {}),
               "adapter_dir": ADAPTER_DIR, "base_adapter": P7_ADAPTER,
               "selective_tool": True, "ts": time.strftime("%Y-%m-%dT%H:%M:%S")}
        with open(SUMMARY_PATH, "w") as f:
            json.dump(agg, f, ensure_ascii=False, indent=2)
        with open(PERTASK_PATH, "w") as f:
            for p in sorted(pertask, key=lambda x: x["qid"]):
                f.write(json.dumps(p, ensure_ascii=False) + "\n")
        print(f"\n{'='*60}\nP9 AGGREGATE ({n_runs} runs)\n{'='*60}")
        print(json.dumps(agg, ensure_ascii=False, indent=2))
        p9_pass = {p["qid"]: p["pass_rate"] for p in pertask}
        if os.path.exists(P7_PERTASK):
            p7_pass = {}
            with open(P7_PERTASK) as f:
                for line in f:
                    line = line.strip()
                    if line:
                        p = json.loads(line)
                        p7_pass[p["qid"]] = p.get("pass_rate", 0)
            b_disc = c_disc = 0
            for qid in p9_pass:
                if p9_pass[qid] > p7_pass.get(qid, 0):
                    b_disc += 1
                elif p9_pass[qid] < p7_pass.get(qid, 0):
                    c_disc += 1
            p_value = _mcnemar_exact(b_disc, c_disc)
            p7_mean = 0
            if os.path.exists(P7_SUMMARY):
                with open(P7_SUMMARY) as f:
                    p7_mean = json.load(f).get("mean_accuracy", 0)
            comp = {"p7_mean": p7_mean, "p9_mean": round(mean_acc, 4),
                    "delta": round(mean_acc - p7_mean, 4),
                    "mcnemar_b": b_disc, "mcnemar_c": c_disc,
                    "mcnemar_p": round(p_value, 6), "significant": p_value < 0.05,
                    "cheat_rate": cheat_rate}
            with open(COMPARISON_VS_P7_PATH, "w") as f:
                json.dump(comp, f, ensure_ascii=False, indent=2)
            print(f"\nCOMPARISON vs P7: {json.dumps(comp, ensure_ascii=False, indent=2)}")
        if os.path.exists(P0_PERTASK):
            p0_pass = {}
            with open(P0_PERTASK) as f:
                for line in f:
                    line = line.strip()
                    if line:
                        p = json.loads(line)
                        p0_pass[p["qid"]] = p.get("pass_rate", 0)
            b_disc = c_disc = 0
            for qid in p9_pass:
                if p9_pass[qid] > p0_pass.get(qid, 0):
                    b_disc += 1
                elif p9_pass[qid] < p0_pass.get(qid, 0):
                    c_disc += 1
            p_value = _mcnemar_exact(b_disc, c_disc)
            p0_mean = 0
            if os.path.exists(P0_SUMMARY):
                with open(P0_SUMMARY) as f:
                    p0_mean = json.load(f).get("mean_accuracy", 0)
            comp0 = {"p0_mean": p0_mean, "p9_mean": round(mean_acc, 4),
                     "delta": round(mean_acc - p0_mean, 4),
                     "mcnemar_b": b_disc, "mcnemar_c": c_disc,
                     "mcnemar_p": round(p_value, 6), "significant": p_value < 0.05,
                     "cheat_rate": cheat_rate}
            with open(COMPARISON_VS_P0_PATH, "w") as f:
                json.dump(comp0, f, ensure_ascii=False, indent=2)
            print(f"\nCOMPARISON vs P0: {json.dumps(comp0, ensure_ascii=False, indent=2)}")
    finally:
        p3._stop_vqa_server(server_port)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["prep", "sft", "eval", "all"])
    ap.add_argument("--n-target", type=int, default=3000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--max-steps", type=int, default=None)
    ap.add_argument("--port", type=int, default=30012)
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--gpu", type=int, default=7)
    args = ap.parse_args()
    if args.stage == "prep":
        stage_prep(n_target=args.n_target)
    elif args.stage == "sft":
        stage_sft(seed=args.seed, epochs=args.epochs, lr=args.lr, rank=args.rank, alpha=args.alpha, max_steps=args.max_steps)
    elif args.stage == "eval":
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)
    elif args.stage == "all":
        stage_prep(n_target=args.n_target)
        stage_sft(seed=args.seed, epochs=args.epochs, lr=args.lr, rank=args.rank, alpha=args.alpha, max_steps=args.max_steps)
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)


if __name__ == "__main__":
    main()
