#!/usr/bin/env python3
"""stage3_p1_mixed_rft2.py -- Stage 3 P1: Enhanced SFT with rendering
diversification + skill-targeted augmentation + RFT2.

Since real WaveView waveform images are not on disk, P1 adapts the plan:
  1. Rendering diversification: vary colors, line widths, grid styles, DPI.
  2. Skill-targeted augmentation: extra samples for weak P0 skills.
  3. RFT2: rejection sampling FT on P1-SFT model.

Stages:
  --stage data    : Generate enhanced SFT training data (6K+ diversified)
  --stage sft     : Train LoRA SFT (rank=32, 3 epochs, GPU 6)
  --stage rft2    : Rejection sampling + retrain on filtered correct samples
  --stage eval    : Evaluate on 120-question benchmark (3 runs)
  --stage all     : data -> sft -> rft2 -> eval
"""
import argparse, json, math, os, random, sys, time, base64
import urllib.request, subprocess, re
from collections import Counter
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
MODEL_PATH = os.environ.get("QWEN35_VQA_MODEL", "/nas_data/app.e0031982/models/Qwen3.5-2B")
TRAIN_DIR = os.path.join(ROOT, "sft_p1_train_data")
TRAIN_JSONL = os.path.join(TRAIN_DIR, "sft_p1_cot.jsonl")
ADAPTER_DIR = os.path.join(ROOT, "sft_p1_adapter")
RFT2_ADAPTER_DIR = os.path.join(ROOT, "sft_p1_rft2_adapter")
EVAL_BASELINE = os.path.join(ROOT, "baseline_qwen35_2b_3run_summary.json")
P0_SUMMARY = os.path.join(ROOT, "sft_p0_3run_summary.json")
P0_PERTASK = os.path.join(ROOT, "sft_p0_3run_pertask.json")

sys.path.insert(0, ROOT)
import gen as bench_gen

# ---- Rendering diversification ---- #
COLOR_PALETTES = [
    {"primary": "#1f77b4", "secondary": "#d62728", "accent": "#2ca02c", "extra": "#9467bd"},
    {"primary": "#0d6efd", "secondary": "#dc3545", "accent": "#198754", "extra": "#6610f2"},
    {"primary": "#2563eb", "secondary": "#ea580c", "accent": "#16a34a", "extra": "#7c3aed"},
    {"primary": "#0891b2", "secondary": "#c2410c", "accent": "#15803d", "extra": "#9333ea"},
    {"primary": "#1e40af", "secondary": "#b91c1c", "accent": "#166534", "extra": "#6b21a8"},
    {"primary": "#0e7490", "secondary": "#9a3412", "accent": "#15803d", "extra": "#581c87"},
]
GRID_STYLES = [
    {"major": "#cccccc", "minor": "#eeeeee", "lw_major": 0.6, "lw_minor": 0.3},
    {"major": "#d0d0d0", "minor": "#f0f0f0", "lw_major": 0.5, "lw_minor": 0.25},
    {"major": "#b8b8b8", "minor": "#e0e0e0", "lw_major": 0.7, "lw_minor": 0.35},
    {"major": "#cccccc", "minor": "none", "lw_major": 0.6, "lw_minor": 0.0},
]
LINE_WIDTHS = [1.2, 1.5, 1.8, 2.0, 2.2, 2.5]
DPIS = [100, 105, 110, 115, 120]
FIG_WS = [7.6, 7.8, 8.0, 8.2, 8.4]
FIG_HS = [3.0, 3.1, 3.2, 3.3, 3.4]

WEAK_SKILLS = {
    "protocol_ack": 3.0, "amplitude_read": 2.5, "rise_edge_count": 2.0,
    "duty_cycle": 2.0, "high_time_fraction": 2.0, "amplitude_pp": 2.0,
    "period_read": 2.0, "glitch_position": 2.0,
}

# ---- Enhanced CoT templates ---- #
COT_ENH = {
    "cycle_count": {
        "square": "I see a square wave. A complete cycle = rising edge + HIGH + falling edge + LOW. Counting left to right: {n} cycles. The answer is {answer}.",
        "sine": "I see a sine wave. A complete cycle: zero -> peak -> zero -> trough -> zero. Counting: {n} cycles. The answer is {answer}.",
    },
    "rise_edge_count": "Rising edges = transitions from LOW(0) to HIGH(1). I scan left to right, counting each upward jump. I do NOT count downward transitions. Total: {n} rising edges. The answer is {answer}.",
    "fall_edge_count": "Falling edges = transitions from HIGH(1) to LOW(0). Scanning left to right, each downward drop is one. Total: {n} falling edges. The answer is {answer}.",
    "duty_cycle": "Duty cycle = percentage of one period where signal is HIGH. Looking at one cycle, the HIGH portion takes about {duty_pct}% of the period. Duty cycle = {answer}%. The answer is {answer}.",
    "high_time_fraction": "Fraction HIGH = duty_cycle/100. The signal is HIGH about {duty_pct}% of each period. So {duty_pct}/100 = {answer}. The answer is {answer}.",
    "freq_ratio": "Signal A has {na} cycles, signal B has {nb} cycles in the same time. Frequency proportional to cycles. A:B = {na}:{nb}. The answer is {answer}.",
    "period_compare": "Fewer cycles = longer period. A has {na} cycles, B has {nb}. A has fewer, so A has longer period. The answer is {answer}.",
    "freq_compare": "More cycles = higher frequency. A has {na} cycles, B has {nb}. B has more cycles, so B has higher frequency. The answer is {answer}.",
    "amplitude_read": "Peak amplitude = max height above center line. The wave reaches about {amp} divisions above zero. Amplitude = {answer} divisions. The answer is {answer}.",
    "amplitude_pp": "Peak-to-peak = highest minus lowest. Wave reaches {amp} div above and {amp} div below center. P-P = 2x{amp} = {answer} divisions. The answer is {answer}.",
    "period_read": "Period = time for one cycle. 10 divisions with {n} cycles. Period = 10/{n} = {answer} divisions. The answer is {answer}.",
    "counter_final_value": "{bits}-bit counter, incrementing by 1 per clk rising edge from 0. After {n_cycles} cycles: value = {n_cycles} mod 2^{bits} = {answer}. The answer is {answer}.",
    "counter_hex": "Final value = {final}. In hex: {final} = 0x{hex_val}. The answer is 0x{hex_val}.",
    "glitch_detect_yes": "A glitch is a narrow unexpected pulse. I see a brief spike in cycle {glitch_cycle} where signal goes HIGH when it should be LOW. This is a glitch. The answer is yes.",
    "glitch_detect_no": "Checking for glitch (narrow unexpected pulse). The signal maintains regular pattern, no spikes. No glitch. The answer is no.",
    "glitch_position": "The glitch is the irregular spike. It occurs in cycle {glitch_cycle} (counting from 1). The answer is {answer}.",
    "delay_measure": "Data changes a fixed delay after clk rising edge. Measuring horizontal distance: delay = {delay} divisions. The answer is {answer}.",
    "setup_violation_yes": "Setup time needs data stable >= 0.3 div after clk edge. Delay = {delay} < 0.3. Data changes too soon = VIOLATION. The answer is yes.",
    "setup_violation_no": "Setup time needs data stable >= 0.3 div. Delay = {delay} >= 0.3. Data stable long enough = NO violation. The answer is no.",
    "protocol_ack": "Transfer succeeds when BOTH valid AND ready are HIGH in the SAME cycle. I check each cycle: valid=1 AND ready=1 = one transfer. Counting: {ack} cycles have both HIGH. {ack} transfers. The answer is {answer}.",
}


def make_cot(item):
    skill = item["skill"]
    meta = item.get("meta", {})
    answer = item["answer"]
    if skill == "cycle_count":
        tpl = COT_ENH["cycle_count"]["sine"] if "amp" in meta else COT_ENH["cycle_count"]["square"]
        return tpl.format(n=meta.get("cycles", answer), answer=answer)
    elif skill in ("rise_edge_count", "fall_edge_count"):
        return COT_ENH[skill].format(n=meta.get("cycles", answer), answer=answer)
    elif skill in ("duty_cycle", "high_time_fraction"):
        duty = meta.get("duty", 0.5)
        return COT_ENH[skill].format(duty_pct=int(round(duty * 100)), answer=answer)
    elif skill in ("freq_ratio", "period_compare", "freq_compare"):
        return COT_ENH[skill].format(na=meta.get("na", 1), nb=meta.get("nb", 1), answer=answer)
    elif skill in ("amplitude_read", "amplitude_pp"):
        return COT_ENH[skill].format(amp=meta.get("amp", 1.0), answer=answer)
    elif skill == "period_read":
        return COT_ENH[skill].format(n=meta.get("cycles", 1), answer=answer)
    elif skill == "counter_final_value":
        bits = meta.get("bits", 3)
        return COT_ENH[skill].format(bits=bits, n_cycles=meta.get("n_cycles", 0), answer=answer)
    elif skill == "counter_hex":
        final = meta.get("final", 0)
        return COT_ENH[skill].format(final=final, hex_val="%x" % final)
    elif skill == "glitch_detect":
        if meta.get("has_glitch"):
            return COT_ENH["glitch_detect_yes"].format(glitch_cycle=meta.get("glitch_cycle", 1))
        return COT_ENH["glitch_detect_no"]
    elif skill == "glitch_position":
        return COT_ENH[skill].format(glitch_cycle=meta.get("glitch_cycle", 1), answer=answer)
    elif skill == "delay_measure":
        return COT_ENH[skill].format(delay=meta.get("delay_div", 0.5), answer=answer)
    elif skill == "setup_violation":
        d = meta.get("delay_div", 0.5)
        return COT_ENH["setup_violation_yes" if meta.get("violated") else "setup_violation_no"].format(delay=d)
    elif skill == "protocol_ack":
        return COT_ENH[skill].format(ack=meta.get("ack", 0), answer=answer)
    return "The answer is {}.".format(answer)


class DiversifiedRenderer:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self._orig = {}

    def __enter__(self):
        self._orig = {
            "FIG_W": bench_gen.FIG_W, "FIG_H": bench_gen.FIG_H, "DPI": bench_gen.DPI,
            "_base_ax": bench_gen._base_ax, "step_plot": bench_gen.step_plot,
        }
        pal = self.rng.choice(COLOR_PALETTES)
        gs = self.rng.choice(GRID_STYLES)
        bench_gen.FIG_W = self.rng.choice(FIG_WS)
        bench_gen.FIG_H = self.rng.choice(FIG_HS)
        bench_gen.DPI = self.rng.choice(DPIS)
        lw_def = self.rng.choice(LINE_WIDTHS)
        self.pal = pal

        def _base_ax_div(ax, title=None, ylabel=None):
            ax.set_xlim(0, bench_gen.X_DIVS)
            ax.set_xticks(range(0, bench_gen.X_DIVS + 1))
            ax.grid(True, which="major", color=gs["major"], linewidth=gs["lw_major"], zorder=0)
            if gs["minor"] != "none":
                ax.grid(True, which="minor", color=gs["minor"], linewidth=gs["lw_minor"], zorder=0)
                ax.minorticks_on()
            ax.set_xlabel("time (div)")
            if ylabel: ax.set_ylabel(ylabel)
            if title: ax.set_title(title, fontsize=10)
            ax.tick_params(labelsize=8)

        def _step_plot_div(ax, x, y, color=None, label=None, lw=None):
            c = color if color else pal["primary"]
            l = lw if lw else lw_def
            ax.step(x, y, where="post", color=c, linewidth=l, label=label, zorder=3)
            if label: ax.legend(fontsize=8, loc="upper right")

        bench_gen._base_ax = _base_ax_div
        bench_gen.step_plot = _step_plot_div
        return self

    def __exit__(self, *args):
        bench_gen.FIG_W = self._orig["FIG_W"]
        bench_gen.FIG_H = self._orig["FIG_H"]
        bench_gen.DPI = self._orig["DPI"]
        bench_gen._base_ax = self._orig["_base_ax"]
        bench_gen.step_plot = self._orig["step_plot"]
