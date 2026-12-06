#!/usr/bin/env python3
"""gen_augmented.py -- Rendering-diverse SFT data generator (P4 direction 2).

Reuses gen.py scenario logic but randomizes visual rendering (colors, grid,
figure size, DPI, line width) to produce augmented SFT data that is robust
to rendering style variations. Addresses P0's high variance (±11.32%).

Output: augmented PNGs + SFT JSONL in augmented_sft_data/

Bugfix 2026-12-07: Previously monkey-patched gen globals then called scenario
functions which saved to the ORIGINAL assets/ dir, corrupting eval set images.
Now monkey-patches gen._save to redirect renders to a temp dir, then moves
files to the augmented directory with unique names.
"""
import json, os, random, shutil, sys, tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import gen

COLOR_PALETTES = [
    ("#1f77b4", "#d62728"),
    ("#2ca02c", "#ff7f0e"),
    ("#9467bd", "#8c564b"),
    ("#17becf", "#e377c2"),
    ("#bcbd22", "#393b79"),
    ("#637939", "#8c6d31"),
    ("#843c39", "#7b4173"),
]
GRID_COLORS = ["#cccccc", "#bbbbbb", "#aaaaaa", "#dddddd"]
BG_COLORS = ["white", "#fafafa", "#f5f5f5", "#fffef0"]
FIG_SIZES = [(8.0, 3.2), (7.5, 3.0), (8.5, 3.5), (9.0, 3.0), (7.0, 3.5)]
DPIS = [100, 110, 120, 130]
LINE_WIDTHS = [1.4, 1.6, 1.8, 2.0, 2.2]


def _make_patched_base_ax(grid_color, bg_color):
    def _patched(ax, title=None, ylabel=None):
        ax.set_xlim(0, gen.X_DIVS)
        ax.set_xticks(range(0, gen.X_DIVS + 1))
        ax.set_facecolor(bg_color)
        ax.grid(True, which="major", color=grid_color, linewidth=0.6, zorder=0)
        ax.grid(True, which="minor", color=grid_color, alpha=0.5, linewidth=0.3, zorder=0)
        ax.minorticks_on()
        ax.set_xlabel("time (div)")
        if ylabel:
            ax.set_ylabel(ylabel)
        if title:
            ax.set_title(title, fontsize=10)
        ax.tick_params(labelsize=8)
    return _patched


def _make_patched_step_plot(palette, lw):
    def _patched(ax, x, y, color=None, label=None, lw=None):
        c = color if color else palette[0]
        ax.step(x, y, where="post", color=c, linewidth=lw, label=label, zorder=3)
        if label:
            ax.legend(fontsize=8, loc="upper right")
    return _patched


def generate_augmented_batch(n_items=5003, seed=999, out_dir=None):
    if out_dir is None:
        out_dir = os.path.join(ROOT, "augmented_sft_data")
    assets_dir = os.path.join(out_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    _orig_save = gen._save
    _tmpdir = tempfile.mkdtemp(prefix="gen_aug_")
    _saved_files = []

    def _safe_save(fig, path):
        tmp_path = os.path.join(_tmpdir, os.path.basename(path))
        fig.tight_layout()
        fig.savefig(tmp_path, dpi=gen.DPI)
        plt.close(fig)
        _saved_files.append(tmp_path)

    rng = random.Random(seed)
    all_items = []
    guard = 0
    gen._save = _safe_save
    try:
        while len(all_items) < n_items and guard < n_items * 5:
            guard += 1
            palette = rng.choice(COLOR_PALETTES)
            grid_color = rng.choice(GRID_COLORS)
            bg_color = rng.choice(BG_COLORS)
            fig_size = rng.choice(FIG_SIZES)
            dpi = rng.choice(DPIS)
            lw = rng.choice(LINE_WIDTHS)

            gen.FIG_W, gen.FIG_H = fig_size
            gen.DPI = dpi
            gen._base_ax = _make_patched_base_ax(grid_color, bg_color)
            gen.step_plot = _make_patched_step_plot(palette, lw)

            _saved_files.clear()
            scn = rng.choice(gen._WSCEN)
            try:
                got = scn(rng)
                for it in got:
                    it = dict(it)
                    old_img = it["image"]
                    base = os.path.basename(old_img)
                    new_name = "aug_%06d_%s" % (guard, base)
                    new_img = os.path.join("assets", new_name)
                    dst = os.path.join(out_dir, new_img)
                    src = None
                    for f in _saved_files:
                        if os.path.basename(f) == base:
                            src = f
                            break
                    if src and os.path.exists(src):
                        shutil.copy2(src, dst)
                    else:
                        print("[gen_aug] WARNING: %s not found in temp" % base, flush=True)
                    it["image"] = os.path.join(out_dir, new_img)
                    it["qid"] = "aug_" + it["qid"]
                    it["aug_style"] = {"palette": palette, "grid": grid_color, "bg": bg_color,
                                       "fig": list(fig_size), "dpi": dpi, "lw": lw}
                    all_items.append(it)
                if len(all_items) % 200 < len(got):
                    print("[gen_aug] %d/%d items" % (len(all_items), n_items), flush=True)
            except Exception as e:
                print("[gen_aug] scenario %s failed: %s" % (scn.__name__, e), flush=True)

        all_items = all_items[:n_items]
        out_jsonl = os.path.join(out_dir, "sft_augmented.jsonl")
        with open(out_jsonl, "w") as f:
            for it in all_items:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")
        from collections import Counter
        by_level = Counter(it["level"] for it in all_items)
        by_skill = Counter(it["skill"] for it in all_items)
        print("[gen_aug] wrote %d items to %s" % (len(all_items), out_jsonl))
        print("[gen_aug] by level:", dict(by_level))
        print("[gen_aug] by skill:", dict(by_skill))
        return out_jsonl
    finally:
        gen._save = _orig_save
        shutil.rmtree(_tmpdir, ignore_errors=True)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5003)
    ap.add_argument("--seed", type=int, default=999)
    ap.add_argument("--out-dir", default=None)
    args = ap.parse_args()
    generate_augmented_batch(n_items=args.n, seed=args.seed, out_dir=args.out_dir)
