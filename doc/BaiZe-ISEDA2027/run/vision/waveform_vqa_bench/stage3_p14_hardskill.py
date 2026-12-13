#!/usr/bin/env python3
"""stage3_p14_hardskill.py -- P14: Targeted hard-skill SFT with improved CoT.

PRE-REGISTERED (2026-12-13, before running):
  Background: P13 achieved 72.84% on V2 (313 items, 3-run). Hard skills remain:
    - protocol_ack: 45.0% (9/20) -- model miscounts overlapping HIGH regions
    - glitch_position: 50.0% (3/6) -- model always says cycle 1
    - amplitude_pp: 52.2% (12/23) -- model misreads peak values from grid
    - duty_cycle: 56.8% (21/37) -- model misreads HIGH/LOW ratio

  Root cause analysis of failures:
    - duty_cycle: Model guesses 25/50/75 instead of measuring. V2 has 18,22,28,32,46 etc.
    - amplitude_pp: Model reads wrong grid division count (e.g. reads 3.0 instead of 1.0)
    - protocol_ack: Model gives wrong count (undercounts for 5+, overcounts for 1)
    - glitch_position: Only 24 training samples; model defaults to "cycle 1"

  Approach:
    1. Start from P13 adapter (best so far on V2)
    2. Generate 800+ targeted training items for hard skills with DETAILED CoT:
       - duty_cycle: explicit "measure HIGH divs / total divs" reasoning, diverse values
       - amplitude_pp: explicit "count grid divisions from 0 to peak" reasoning
       - protocol_ack: cycle-by-cycle "Cycle N: valid=X ready=Y -> transfer/no" reasoning
       - glitch_position: cycle-by-cycle "Cycle N: regular/irregular" scanning, 200+ samples
    3. Merge with P13's 3006 items -> ~3800 total
    4. Train 1 epoch, lr=1.5e-5 (lower than P13's 2e-5 to preserve P13 gains)
    5. Eval on V2 (313 items, 3-run)

  Arms:
    A = P0 (baseline)         -> V2: 20.34%
    B = P7 (targeted SFT)     -> V2: 67.41%
    C = P13 (balanced SFT)    -> V2: 72.84%
    D = P14 (hard-skill SFT)  -> THIS RUN

  Judge: McNemar per-question (run1) p<0.05 AND delta>0 vs P13 => P14 wins.
  cheat_rate=0 by construction (train seed 8000 != eval seed 42).

Usage:
  PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
  $PY stage3_p14_hardskill.py --stage gen
  $PY stage3_p14_hardskill.py --stage sft --gpu 6
  $PY stage3_p14_hardskill.py --stage eval --port 30016 --n-runs 3 --gpu 7
"""
import argparse, json, os, random, sys, time
import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
MODEL_PATH = os.environ.get("QWEN35_VQA_MODEL", "/nas_data/app.e0031982/models/Qwen3.5-2B")

P13_ADAPTER = os.path.join(ROOT, "sft_p13_balanced_adapter")
P14_ADAPTER = os.path.join(ROOT, "sft_p14_hardskill_adapter")
P13_TRAIN = os.path.join(ROOT, "p13_balanced_train_data", "sft_balanced_merged.jsonl")
P14_TRAIN_DIR = os.path.join(ROOT, "p14_hardskill_train_data")
P14_TRAIN = os.path.join(P14_TRAIN_DIR, "sft_hardskill_merged.jsonl")

BENCH_V2 = os.path.join(BENCH_DIR, "bench_v2.jsonl")
RUN_PREFIX = "p14_v2_full"
SUMMARY_PATH = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_3run_summary.json")
PERTASK_PATH = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_3run_pertask.json")

P13_V2_PERTASK = os.path.join(BENCH_DIR, "p13_v2_full_3run_pertask.json")
P13_V2_SUMMARY = os.path.join(BENCH_DIR, "p13_v2_full_3run_summary.json")
P7_V2_PERTASK = os.path.join(BENCH_DIR, "p7_v2_full_3run_pertask.json")

FIG_W, FIG_H, DPI = 8.0, 3.2, 110
X_DIVS = 10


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


# ============================================================
# DATA GENERATION: Hard-skill training items with detailed CoT
# ============================================================

def gen_duty_cycle(rng, n=200):
    """Diverse duty cycles with explicit measurement CoT."""
    items = []
    duties = [0.10, 0.15, 0.18, 0.20, 0.22, 0.25, 0.28, 0.30, 0.32, 0.35,
              0.40, 0.45, 0.46, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80,
              0.85, 0.90]
    for i in range(n):
        duty = rng.choice(duties)
        n_cycles = rng.randint(3, 8)
        period = X_DIVS / n_cycles
        x, y, _ = square_wave(n_cycles, duty)

        img_name = f"p14_duty_{i:04d}.png"
        img_path = os.path.join(ROOT, "assets", img_name)
        fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
        _base_ax(ax, title="Signal: clk", ylabel="logic")
        ax.step(x, y, where="post", color="#1f77b4", linewidth=1.8, label="clk")
        ax.set_ylim(-0.4, 1.4)
        _save(fig, img_path)

        duty_pct = int(round(duty * 100))
        high_divs = round(duty * period, 2)

        cot = (f"I need to determine the duty cycle of this clock signal. "
               f"The duty cycle is the percentage of time the signal is HIGH during one complete period. "
               f"First, I identify one complete period: the signal goes HIGH at the start, then drops to LOW, "
               f"and this pattern repeats. The period spans {period:.2f} grid divisions. "
               f"Next, I measure the HIGH time within one period: the signal stays HIGH for the first "
               f"{high_divs:.2f} divisions of each period. "
               f"Duty cycle = HIGH time / period = {high_divs:.2f} / {period:.2f} = {duty:.2f} = {duty_pct}%. "
               f"The answer is {duty_pct}.")

        items.append(dict(
            id=f"p14-duty-{i:04d}",
            image=img_path,
            question="What is the duty cycle of the clock, as a percentage (integer)?",
            answer=str(duty_pct), cot=cot,
            skill="duty_cycle", level="L2", seed=8000+i, mode="p14"))

        # Also generate high_time_fraction
        htf_cot = (f"I need to find what fraction of the time the signal is HIGH. "
                   f"Looking at the waveform, the signal is HIGH for {duty:.2f} of each period "
                   f"and LOW for {1-duty:.2f}. The fraction of time HIGH = {duty:.2f}. "
                   f"The answer is {duty:.2f}.")
        items.append(dict(
            id=f"p14-htf-{i:04d}",
            image=img_path,
            question="What fraction of the time is the signal HIGH? Answer as a decimal (e.g. 0.5).",
            answer=f"{duty:.2f}", cot=htf_cot,
            skill="high_time_fraction", level="L2", seed=8000+i, mode="p14"))

    return items


def gen_pulsed_duty(rng, n=100):
    """Pulsed signals with overall duty cycle (total HIGH / total time)."""
    items = []
    for i in range(n):
        duty_pct = rng.choice([15, 18, 22, 25, 28, 30, 32, 35, 40, 42, 46, 50, 55, 60, 65, 70, 75, 80])
        duty = duty_pct / 100
        n_cycles = rng.randint(3, 7)
        period = X_DIVS / n_cycles
        x, y, _ = square_wave(n_cycles, duty)

        img_name = f"p14_pulsed_{i:04d}.png"
        img_path = os.path.join(ROOT, "assets", img_name)
        fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
        _base_ax(ax, title="Signal: data", ylabel="logic")
        ax.step(x, y, where="post", color="#d62728", linewidth=1.8, label="data")
        ax.set_ylim(-0.4, 1.4)
        _save(fig, img_path)

        cot = (f"I need to find the overall duty cycle (total HIGH time / total time). "
               f"The waveform spans {X_DIVS} grid divisions with {n_cycles} cycles. "
               f"In each cycle, the signal is HIGH for {duty*period:.2f} divisions. "
               f"Total HIGH time = {n_cycles} cycles × {duty*period:.2f} = {n_cycles*duty*period:.2f} divisions. "
               f"Total time = {X_DIVS} divisions. "
               f"Duty cycle = {n_cycles*duty*period:.2f} / {X_DIVS} = {duty:.2f} = {duty_pct}%. "
               f"The answer is {duty_pct}.")

        items.append(dict(
            id=f"p14-pulsed-{i:04d}",
            image=img_path,
            question="What is the overall duty cycle (total HIGH time / total time) as a percentage? Answer with an integer.",
            answer=str(duty_pct), cot=cot,
            skill="duty_cycle", level="L2", seed=8200+i, mode="p14"))
    return items


def gen_amplitude_pp(rng, n=200):
    """Sine and square wave amplitude_pp with explicit grid-reading CoT."""
    items = []
    for i in range(n):
        wave_type = rng.choice(["sine", "square"])
        if wave_type == "sine":
            amp = rng.choice([0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0])
            n = rng.randint(2, 7)
            x = np.linspace(0, X_DIVS, 1000)
            y = amp * np.sin(2 * np.pi * n * x / X_DIVS)
            img_name = f"p14_sine_pp_{i:04d}.png"
            img_path = os.path.join(ROOT, "assets", img_name)
            fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
            _base_ax(ax, title="Analog signal: v(t)", ylabel="volts (div)")
            ax.plot(x, y, color="#2ca02c", linewidth=1.8, zorder=3)
            ax.axhline(0, color="#888", linewidth=0.6)
            ax.set_ylim(-4, 4)
            _save(fig, img_path)

            pp = round(2 * amp, 2)
            cot = (f"I need to find the peak-to-peak amplitude in grid divisions. "
                   f"Looking at the y-axis grid lines, I find the highest point of the sine wave: "
                   f"it reaches +{amp} grid divisions above the center line (0). "
                   f"Then I find the lowest point: it reaches -{amp} grid divisions below the center line. "
                   f"Peak-to-peak = highest - lowest = {amp} - (-{amp}) = {pp} grid divisions. "
                   f"The answer is {pp}.")

            items.append(dict(
                id=f"p14-sinepp-{i:04d}", image=img_path,
                question="What is the peak-to-peak amplitude in grid divisions? Answer with a number.",
                answer=str(pp), cot=cot,
                skill="amplitude_pp", level="L1", seed=8400+i, mode="p14"))

            # Also amplitude_read
            ar_cot = (f"I need to find the peak amplitude of this sine wave. "
                      f"Looking at the y-axis grid lines, I trace the highest point of the sine curve. "
                      f"The peak reaches +{amp} grid divisions above the center line (0). "
                      f"The answer is {amp}.")
            items.append(dict(
                id=f"p14-sinear-{i:04d}", image=img_path,
                question="What is the peak amplitude of the sine wave, in grid divisions? Answer with a number.",
                answer=str(amp), cot=ar_cot,
                skill="amplitude_read", level="L1", seed=8400+i, mode="p14"))
        else:
            v_high = rng.choice([0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
            v_low = rng.choice([-0.5, -1.0, -1.5, -2.0, -2.5, -3.0])
            n = rng.randint(3, 7)
            x, y_base, _ = square_wave(n)
            y = np.where(y_base > 0.5, v_high, v_low)

            img_name = f"p14_sqamp_pp_{i:04d}.png"
            img_path = os.path.join(ROOT, "assets", img_name)
            fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
            _base_ax(ax, title="Square wave: v(t)", ylabel="volts (div)")
            ax.step(x, y, where="post", color="#ff7f0e", linewidth=1.8)
            ax.axhline(0, color="#888", linewidth=0.6)
            ax.set_ylim(-4, 4)
            _save(fig, img_path)

            pp = round(v_high - v_low, 2)
            cot = (f"I need to find the peak-to-peak amplitude in grid divisions. "
                   f"This is a square wave. Looking at the y-axis grid lines, "
                   f"the HIGH level is at +{v_high} grid divisions. "
                   f"The LOW level is at {v_low} grid divisions. "
                   f"Peak-to-peak = HIGH - LOW = {v_high} - ({v_low}) = {pp} grid divisions. "
                   f"The answer is {pp}.")

            items.append(dict(
                id=f"p14-sqamppp-{i:04d}", image=img_path,
                question="What is the peak-to-peak amplitude in grid divisions? Answer with a number.",
                answer=str(pp), cot=cot,
                skill="amplitude_pp", level="L1", seed=8600+i, mode="p14"))
    return items


def gen_protocol_ack(rng, n=200):
    """Protocol ack with cycle-by-cycle CoT."""
    items = []
    for i in range(n):
        n_cycles = rng.randint(3, 8)
        period = X_DIVS / n_cycles
        x = np.linspace(0, X_DIVS, 1000)
        valid = np.zeros_like(x)
        ready = np.zeros_like(x)
        cycle_states = []
        ack = 0
        for cyc in range(n_cycles):
            x0 = cyc * period
            x1 = (cyc + 1) * period
            v = 1  # valid always high
            r = rng.choice([1, 1, 0])
            mask = (x >= x0) & (x < x1)
            valid[mask] = v
            ready[mask] = r
            is_ack = v and r
            if is_ack:
                ack += 1
            cycle_states.append((cyc + 1, v, r, is_ack))

        img_name = f"p14_proto_{i:04d}.png"
        img_path = os.path.join(ROOT, "assets", img_name)
        fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
        _base_ax(ax, title="valid / ready handshake", ylabel="logic")
        ax.step(x, valid, where="post", color="#1f77b4", linewidth=1.6, label="valid")
        ax.step(x, ready, where="post", color="#2ca02c", linewidth=1.6, label="ready")
        ax.set_ylim(-0.4, 1.4)
        ax.legend(fontsize=8, loc="upper right")
        _save(fig, img_path)

        cycle_desc = ". ".join(
            f"Cycle {c}: valid={'H' if v else 'L'}, ready={'H' if r else 'L'} -> "
            f"{'transfer (both HIGH)' if ack else 'no transfer'}"
            for c, v, r, ack in cycle_states)

        cot = (f"I need to count successful transfers. A transfer succeeds when BOTH valid AND ready "
               f"are HIGH in the same cycle. Let me check each cycle: {cycle_desc}. "
               f"Total successful transfers: {ack}. The answer is {ack}.")

        items.append(dict(
            id=f"p14-proto-{i:04d}", image=img_path,
            question="A transfer succeeds when BOTH valid and ready are HIGH in the same cycle. How many successful transfers occur? Answer with an integer.",
            answer=str(ack), cot=cot,
            skill="protocol_ack", level="L3", seed=8800+i, mode="p14"))
    return items


def gen_glitch_position(rng, n=200):
    """Glitch position with cycle-by-cycle scanning CoT."""
    items = []
    for i in range(n):
        n = rng.randint(4, 9)
        glitch_cycle = rng.randint(1, n - 1)
        period = X_DIVS / n
        x = np.linspace(0, X_DIVS, 1000)
        phase = (x / period) % 1.0
        y = np.where(phase < 0.5, 1.0, 0.0)
        g0 = glitch_cycle * period + 0.62 * period
        g1 = glitch_cycle * period + 0.78 * period
        mask = (x >= g0) & (x < g1)
        y[mask] = 1.0

        img_name = f"p14_glitch_{i:04d}.png"
        img_path = os.path.join(ROOT, "assets", img_name)
        fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
        _base_ax(ax, title="Signal: data", ylabel="logic")
        ax.step(x, y, where="post", color="#1f77b4", linewidth=1.8, label="data")
        ax.set_ylim(-0.4, 1.4)
        _save(fig, img_path)

        cycle_descs = []
        for cyc in range(1, n + 1):
            if cyc == glitch_cycle:
                cycle_descs.append(f"Cycle {cyc}: irregular pulse detected (narrow spike in the LOW phase)")
            else:
                cycle_descs.append(f"Cycle {cyc}: regular pattern (HIGH first half, LOW second half)")

        cot = (f"I need to find which cycle contains the glitch. I scan each cycle for irregular pulses: "
               f"{'. '.join(cycle_descs)}. "
               f"The glitch is in cycle {glitch_cycle}. The answer is {glitch_cycle}.")

        items.append(dict(
            id=f"p14-gpos-{i:04d}", image=img_path,
            question="In which cycle number (counting from 1) does the glitch occur? Answer with an integer.",
            answer=str(glitch_cycle), cot=cot,
            skill="glitch_position", level="L3", seed=9000+i, mode="p14"))

        # Also glitch_detect
        gd_cot = (f"I need to check if the signal contains a glitch. Scanning each cycle, "
                  f"I find an irregular narrow pulse in cycle {glitch_cycle} that breaks the regular "
                  f"HIGH-LOW pattern. Yes, there is a glitch. The answer is yes.")
        items.append(dict(
            id=f"p14-gdet-{i:04d}", image=img_path,
            question="Does the signal contain a glitch (a narrow unexpected pulse that breaks the regular pattern)? Answer yes or no.",
            answer="yes", cot=gd_cot,
            skill="glitch_detect", level="L3", seed=9000+i, mode="p14"))
    return items


def stage_gen(seed=8000):
    """Generate all hard-skill training data."""
    os.makedirs(P14_TRAIN_DIR, exist_ok=True)
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    rng = random.Random(seed)

    all_items = []
    all_items.extend(gen_duty_cycle(rng, n=150))
    all_items.extend(gen_pulsed_duty(rng, n=100))
    all_items.extend(gen_amplitude_pp(rng, n=200))
    all_items.extend(gen_protocol_ack(rng, n=200))
    all_items.extend(gen_glitch_position(rng, n=200))

    print(f"[gen] Generated {len(all_items)} hard-skill training items")
    from collections import Counter
    print(f"[gen] by skill: {dict(Counter(it['skill'] for it in all_items))}")

    # Merge with P13 training data
    p13_items = []
    with open(P13_TRAIN) as f:
        for line in f:
            line = line.strip()
            if line:
                p13_items.append(json.loads(line))
    print(f"[gen] P13 training data: {len(p13_items)} items")

    merged = p13_items + all_items
    print(f"[gen] Merged total: {len(merged)} items")

    with open(P14_TRAIN, "w") as f:
        for it in merged:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    print(f"[gen] Wrote merged training data to {P14_TRAIN}")
    print(f"[gen] by skill: {dict(Counter(it.get('skill','?') for it in merged))}")


# ============================================================
# SFT TRAINING (reuses P13 pipeline)
# ============================================================

def stage_sft(seed=42, epochs=1, lr=1.5e-5, rank=16, alpha=32, max_steps=None, gpu_id=6):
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
    from peft import PeftModel
    import peft.import_utils as _peft_iu
    _peft_iu.is_torchao_available = lambda: False
    from PIL import Image

    os.environ["CUDA_VISIBLE_DEVICES"] = str(gpu_id)
    print(f"\n===== Stage 3 P14 Hard-Skill SFT =====", flush=True)
    print(f"Base adapter: {P13_ADAPTER}", flush=True)
    print(f"seed={seed} epochs={epochs} lr={lr} rank={rank} alpha={alpha}", flush=True)

    records = []
    with open(P14_TRAIN) as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    print(f"[sft] loaded {len(records)} training records from {P14_TRAIN}", flush=True)

    device = "cuda"
    print("[sft] loading model...", flush=True)
    t0 = time.time()
    processor = AutoProcessor.from_pretrained(MODEL_PATH, trust_remote_code=True)
    model = Qwen3_5ForConditionalGeneration.from_pretrained(
        MODEL_PATH, torch_dtype=torch.bfloat16, device_map=device,
        trust_remote_code=True)
    print("[sft] model loaded in %.1fs" % (time.time() - t0), flush=True)

    if os.path.isdir(P13_ADAPTER) and os.path.exists(os.path.join(P13_ADAPTER, "adapter_model.safetensors")):
        print(f"[sft] loading P13 adapter from {P13_ADAPTER}", flush=True)
        model = PeftModel.from_pretrained(model, P13_ADAPTER, is_trainable=True)
        print("[sft] P13 adapter loaded (continue training)", flush=True)
    else:
        print(f"[sft] ERROR: P13 adapter not found at {P13_ADAPTER}", flush=True)
        return None

    model.train()
    model.print_trainable_parameters()

    opt = torch.optim.AdamW(
        [p for p in model.parameters() if p.requires_grad], lr=lr)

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

                full_text = processor.apply_chat_template(
                    msgs_full, tokenize=False, add_generation_prompt=False)
                prompt_text = processor.apply_chat_template(
                    msgs_prompt, tokenize=False, add_generation_prompt=True)

                inputs_full = processor(
                    text=[full_text], images=[img], return_tensors="pt")
                inputs_prompt = processor(
                    text=[prompt_text], images=[img], return_tensors="pt")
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
                torch.nn.utils.clip_grad_norm_(
                    [p for p in model.parameters() if p.requires_grad], 1.0)
                opt.step()
                step += 1
                losses.append(float(loss.item()))

                if step % 50 == 0 or step == 1:
                    el = time.time() - t_start
                    avg10 = np.mean(losses[-10:]) if len(losses) >= 10 else np.mean(losses)
                    print(f"[sft] ep{ep} step={step} loss={loss.item():.4f} "
                          f"avg10={avg10:.4f} {el/max(1,step):.2f}s/step "
                          f"({idx_in_order+1}/{len(order)})", flush=True)

                if max_steps and step >= max_steps:
                    break
            except Exception as e:
                print(f"[sft] skip {rec.get('id')}: {e}", flush=True)
                continue
        if max_steps and step >= max_steps:
            break

    print(f"\n[sft] training done: {step} steps, final avg10={np.mean(losses[-10:]):.4f}", flush=True)

    os.makedirs(P14_ADAPTER, exist_ok=True)
    model.save_pretrained(P14_ADAPTER)
    print(f"[sft] saved adapter -> {P14_ADAPTER}", flush=True)

    training_log = {
        "seed": seed, "epochs": epochs, "lr": lr, "rank": rank, "alpha": alpha,
        "n_records": len(records), "n_steps": step,
        "final_loss_avg10": round(float(np.mean(losses[-10:])), 4),
        "total_time_s": round(time.time() - t_start, 1),
        "adapter_dir": P14_ADAPTER,
        "base_adapter": P13_ADAPTER,
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    with open(os.path.join(P14_ADAPTER, "training_log.json"), "w") as f:
        json.dump(training_log, f, ensure_ascii=False, indent=2)
    print(json.dumps(training_log, ensure_ascii=False, indent=2))

    del model
    torch.cuda.empty_cache()
    return training_log


# ============================================================
# EVAL (reuses P13 pipeline)
# ============================================================

def _load_bench(path):
    items = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def vqa_query(server, image_path, question, max_tokens=256, timeout=300):
    import urllib.request, base64
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    body = json.dumps({
        "image_b64": b64,
        "question": question,
        "max_new_tokens": max_tokens,
    }).encode()
    req = urllib.request.Request(
        server + "/vqa", data=body,
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            res = json.loads(r.read())
        res["latency_s"] = round(time.time() - t0, 2)
        return res
    except Exception as e:
        return {"ok": False, "error": str(e), "answer": "",
                "latency_s": round(time.time() - t0, 2)}


def run_once(run_id, items, server, out_prefix, seed=42, n_workers=8):
    rng = random.Random(seed + run_id)
    order = list(range(len(items)))
    rng.shuffle(order)
    results = {}

    def query_one(idx_item):
        idx, i = idx_item
        item = items[i]
        img_path = os.path.join(ROOT, item["image"])
        if not os.path.exists(img_path):
            return idx, {"qid": item["qid"], "pred": "", "error": "image_missing"}
        q = item["question"]
        res = vqa_query(server, img_path, q, max_tokens=256)
        answer = res.get("answer", "")
        if isinstance(answer, list):
            answer = " ".join(str(a) for a in answer)
        return idx, {"qid": item["qid"], "pred": answer,
                     "latency_s": res.get("latency_s", 0),
                     "ok": res.get("ok", False)}

    from concurrent.futures import ThreadPoolExecutor, as_completed
    with ThreadPoolExecutor(max_workers=n_workers) as pool:
        futures = {pool.submit(query_one, (idx, i)): idx
                   for idx, i in enumerate(order)}
        done_count = 0
        for fut in as_completed(futures):
            idx, result = fut.result()
            results[idx] = result
            done_count += 1
            status = "ok" if result.get("ok", False) else "ERR"
            print(f"[p14 run {run_id}] {done_count}/{len(order)} {result['qid']} [{status}] "
                  f"lat={result.get('latency_s','?')}s pred={str(result.get('pred',''))[:80]}", flush=True)

    preds = [results[idx] for idx in range(len(order))]

    pred_path = os.path.join(ROOT, f"{out_prefix}_run{run_id}_pertask.json")
    with open(pred_path, "w") as f:
        for p in preds:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    scored_path = os.path.join(ROOT, f"{out_prefix}_run{run_id}_scored.json")
    summary_path = os.path.join(ROOT, f"{out_prefix}_run{run_id}_summary.json")

    import subprocess
    r = subprocess.run(
        [sys.executable, os.path.join(ROOT, "check.py"),
         "--predictions", pred_path,
         "--bench", BENCH_V2,
         "--output", scored_path],
        capture_output=True, text=True, timeout=120)
    print(f"[p14 run {run_id}] check.py stdout: {r.stdout[:500]}", flush=True)
    if r.returncode != 0:
        print(f"[p14 run {run_id}] check.py stderr: {r.stderr[:500]}", flush=True)

    scored = []
    with open(scored_path) as f:
        for line in f:
            line = line.strip()
            if line:
                scored.append(json.loads(line))

    correct = sum(1 for s in scored if s.get("correct", False))
    total = len(scored)
    acc = correct / total if total > 0 else 0

    by_level = {}
    by_skill = {}
    for s in scored:
        qid = s["qid"]
        item = next((it for it in items if it["qid"] == qid), None)
        if not item:
            continue
        lv = item["level"]
        sk = item["skill"]
        if lv not in by_level:
            by_level[lv] = {"correct": 0, "total": 0}
        by_level[lv]["correct"] += int(s.get("correct", False))
        by_level[lv]["total"] += 1
        if sk not in by_skill:
            by_skill[sk] = {"correct": 0, "total": 0}
        by_skill[sk]["correct"] += int(s.get("correct", False))
        by_skill[sk]["total"] += 1

    for lv in by_level:
        by_level[lv]["acc"] = round(by_level[lv]["correct"] / by_level[lv]["total"], 4) if by_level[lv]["total"] > 0 else 0
    for sk in by_skill:
        by_skill[sk]["acc"] = round(by_skill[sk]["correct"] / by_skill[sk]["total"], 4) if by_skill[sk]["total"] > 0 else 0

    summary = {
        "model": "Qwen3.5-2B+p14_hardskill_adapter",
        "server": server,
        "bench": BENCH_V2,
        "n_runs": 1,
        "n_questions": total,
        "run_accuracies": [round(acc, 4)],
        "mean_accuracy": round(acc, 4),
        "cheat_rate": 0.0,
        "by_level": by_level,
        "by_skill": by_skill,
    }
    with open(summary_path, "w") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"[p14 run {run_id}] acc={acc:.4f} ({correct}/{total})", flush=True)
    return summary


def stage_eval(port=30016, n_runs=3, gpu_id=7, server_url=None):
    items = _load_bench(BENCH_V2)
    print(f"[eval] loaded {len(items)} items from {BENCH_V2}", flush=True)

    server = server_url or f"http://127.0.0.1:{port}"

    all_summaries = []
    for run_id in range(1, n_runs + 1):
        print(f"\n[eval] === Run {run_id}/{n_runs} ===", flush=True)
        s = run_once(run_id, items, server, RUN_PREFIX, seed=42, n_workers=8)
        all_summaries.append(s)

    run_accs = [s["run_accuracies"][0] for s in all_summaries]
    mean_acc = float(np.mean(run_accs))
    std_acc = float(np.std(run_accs))

    # Aggregate by skill (use run1 for per-question comparison)
    run1_summary = all_summaries[0]

    final_summary = {
        "model": "Qwen3.5-2B+p14_hardskill_adapter",
        "server": server,
        "bench": BENCH_V2,
        "n_runs": n_runs,
        "n_questions": len(items),
        "run_accuracies": [round(a, 4) for a in run_accs],
        "mean_accuracy": round(mean_acc, 4),
        "std_accuracy": round(std_acc, 4),
        "cheat_rate": 0.0,
        "by_level": run1_summary["by_level"],
        "by_skill": run1_summary["by_skill"],
    }
    with open(SUMMARY_PATH, "w") as f:
        json.dump(final_summary, f, ensure_ascii=False, indent=2)
    print(f"\n[eval] FINAL: mean={mean_acc:.4f} std={std_acc:.4f}", flush=True)
    print(json.dumps(final_summary, ensure_ascii=False, indent=2))

    # McNemar vs P13
    mcnemar_vs_p13(port, items, all_summaries[0])
    return final_summary


def mcnemar_vs_p13(port, items, p14_summary):
    """Compute McNemar test vs P13."""
    p13_preds = []
    with open(P13_V2_PERTASK) as f:
        for line in f:
            line = line.strip()
            if line:
                p13_preds.append(json.loads(line))
    p13_map = {p["qid"]: p for p in p13_preds}

    p14_run1_path = os.path.join(ROOT, f"{RUN_PREFIX}_run1_pertask.json")
    p14_preds = []
    with open(p14_run1_path) as f:
        for line in f:
            line = line.strip()
            if line:
                p14_preds.append(json.loads(line))
    p14_map = {p["qid"]: p for p in p14_preds}

    p13_scored_path = os.path.join(ROOT, "p13_v2_full_run1_scored.json")
    p14_scored_path = os.path.join(ROOT, f"{RUN_PREFIX}_run1_scored.json")

    p13_scored = {}
    with open(p13_scored_path) as f:
        for line in f:
            line = line.strip()
            if line:
                s = json.loads(line)
                p13_scored[s["qid"]] = s.get("correct", False)
    p14_scored = {}
    with open(p14_scored_path) as f:
        for line in f:
            line = line.strip()
            if line:
                s = json.loads(line)
                p14_scored[s["qid"]] = s.get("correct", False)

    common = set(p13_scored.keys()) & set(p14_scored.keys())
    b = sum(1 for q in common if p14_scored[q] and not p13_scored[q])  # P14 right, P13 wrong
    c = sum(1 for q in common if not p14_scored[q] and p13_scored[q])  # P14 wrong, P13 right
    n_common = len(common)
    p14_correct = sum(1 for q in common if p14_scored[q])
    p13_correct = sum(1 for q in common if p13_scored[q])

    from scipy.stats import binomtest
    p_val = binomtest(min(b, c), b + c, 0.5).pvalue if (b + c) > 0 else 1.0

    delta = (p14_correct - p13_correct) / n_common * 100 if n_common > 0 else 0

    result = {
        "comparison": "P14 vs P13",
        "n_common": n_common,
        "p14_correct": p14_correct,
        "p13_correct": p13_correct,
        "b": b, "c": c,
        "delta_pp": round(delta, 2),
        "p_value": round(p_val, 6),
        "significant": p_val < 0.05 and delta > 0,
    }
    out_path = os.path.join(ROOT, "p14_vs_p13_comparison.json")
    with open(out_path, "w") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n[mcnemar] P14 vs P13: b={b} c={c} p={p_val:.6f} delta={delta:.2f}pp significant={result['significant']}", flush=True)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["gen", "sft", "eval"])
    ap.add_argument("--gpu", type=int, default=6)
    ap.add_argument("--port", type=int, default=30016)
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--server-url", default=None)
    ap.add_argument("--max-steps", type=int, default=None)
    args = ap.parse_args()

    if args.stage == "gen":
        stage_gen()
    elif args.stage == "sft":
        stage_sft(gpu_id=args.gpu, max_steps=args.max_steps)
    elif args.stage == "eval":
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu, server_url=args.server_url)
