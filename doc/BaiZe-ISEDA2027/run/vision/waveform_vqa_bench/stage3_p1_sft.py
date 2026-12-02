#!/usr/bin/env python3
"""stage3_p1_sft.py -- Stage 3 P1: Mixed diverse SFT with upweighted weak skills.

Improvements over P0:
  1. Upweighted weak skills (freq_compare, protocol_ack, duty_cycle,
     high_time_fraction, amplitude_read, period_read)
  2. Rendering diversity (varied colors, line widths, grid styles, DPI,
     axis ranges, subtle noise) to improve generalization
  3. Larger dataset (8K+ examples)
  4. Improved CoT templates for protocol_ack (step-by-step cycle analysis)
  5. More freq_compare variations (different ratios, reversed A/B positions)

Stages:
  --stage data   : Generate SFT training data (8K+ examples with CoT)
  --stage sft    : Train LoRA SFT on GPU 6
  --stage eval   : Evaluate trained adapter on benchmark (starts temp VQA server)
  --stage all    : data -> sft -> eval

Usage:
  PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
  $PY stage3_p1_sft.py --stage data
  CUDA_VISIBLE_DEVICES=6 $PY stage3_p1_sft.py --stage sft
  $PY stage3_p1_sft.py --stage eval
  $PY stage3_p1_sft.py --stage all

Anti-cheat: train seeds (2000-2004) != eval seed (42). cheat_rate reported.
"""
import argparse
import json
import math
import os
import random
import sys
import time
import base64
import urllib.request
import subprocess
from collections import Counter

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
MODEL_PATH = os.environ.get("QWEN35_VQA_MODEL", "/nas_data/app.e0031982/models/Qwen3.5-2B")
TRAIN_DIR = os.path.join(ROOT, "sft_p1_train_data")
TRAIN_JSONL = os.path.join(TRAIN_DIR, "sft_cot_p1.jsonl")
ADAPTER_DIR = os.path.join(ROOT, "sft_p1_adapter")
P0_SUMMARY = os.path.join(ROOT, "sft_p0_3run_summary.json")
BASELINE_SUMMARY = os.path.join(ROOT, "baseline_qwen35_2b_3run_summary.json")

X_DIVS = 10

COLOR_PAIRS = [
    ("#1f77b4", "#d62728"),
    ("#2ca02c", "#ff7f0e"),
    ("#9467bd", "#8c564b"),
    ("#17becf", "#e377c2"),
    ("#bcbd22", "#7f7f7f"),
]
LINE_WIDTHS = [1.4, 1.6, 1.8, 2.0]
DPIS = [100, 110, 120]
FIG_WIDTHS = [7.5, 8.0, 8.5]
FIG_HEIGHTS = [3.0, 3.2, 3.5]
GRID_STYLES = ["#cccccc", "#bbbbbb", "#dddddd"]
NOISE_LEVELS = [0.0, 0.0, 0.0, 0.01, 0.02]


def _pick_style(rng):
    return {
        "colors": rng.choice(COLOR_PAIRS),
        "lw": rng.choice(LINE_WIDTHS),
        "dpi": rng.choice(DPIS),
        "fig_w": rng.choice(FIG_WIDTHS),
        "fig_h": rng.choice(FIG_HEIGHTS),
        "grid": rng.choice(GRID_STYLES),
        "noise": rng.choice(NOISE_LEVELS),
    }


def _base_ax(ax, style, title=None, ylabel=None):
    ax.set_xlim(0, X_DIVS)
    ax.set_xticks(range(0, X_DIVS + 1))
    ax.grid(True, which="major", color=style["grid"], linewidth=0.6, zorder=0)
    ax.grid(True, which="minor", color="#eeeeee", linewidth=0.3, zorder=0)
    ax.minorticks_on()
    ax.set_xlabel("time (div)")
    if ylabel:
        ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title, fontsize=10)
    ax.tick_params(labelsize=8)


def _save(fig, path, style):
    fig.tight_layout()
    fig.savefig(path, dpi=style["dpi"])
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


def _add_noise(y, noise_level, rng):
    if noise_level <= 0:
        return y
    return y + rng.normal(0, noise_level, len(y))
