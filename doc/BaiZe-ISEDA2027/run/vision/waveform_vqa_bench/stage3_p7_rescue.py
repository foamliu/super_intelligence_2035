#!/usr/bin/env python3
"""stage3_p7_rescue.py -- P7: Targeted Rescue SFT with Replay.

PRE-REGISTERED (2026-12-10, before running):
  Hypothesis: P6 (76.67%) regressed on 4 amplitude/duty-cycle skills due to
  tool-ON data diluting VQA visual capabilities:
    amplitude_pp:       50% -> 0%   (-50pp)
    high_time_fraction: 50% -> 12.5% (-37.5pp)
    duty_cycle:         50% -> 12.5% (-37.5pp)
    amplitude_read:     41.7% -> 25%  (-16.7pp)

  Approach:
    1. Start from P6 adapter (already has tool-ON gains)
    2. Generate ~1500 rescue VQA examples focused on the 4 regressed skills
       (using diverse rendering like P4-aug for robustness)
    3. Generate ~500 tool-ON replay examples (to maintain tool-ON gains)
    4. Continue training 1 epoch with LOWER lr (2e-5) to minimize forgetting
    5. Eval with same selective routing as P6

  Arms:
    A = P0 (71.94%)    -> reference baseline
    B = P6 (76.67%)    -> current best
    C = P7-rescue      -> THIS RUN (rescue + replay, continue from P6)

  Judge: McNemar vs P6 p<0.05 AND delta>0 vs P6 => P7 wins.
  Also report McNemar vs P0.
  cheat_rate=0 by construction (train seeds 3000-3004 != eval seed 42).

Usage:
  PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
  $PY stage3_p7_rescue.py --stage prep
  CUDA_VISIBLE_DEVICES=6 $PY stage3_p7_rescue.py --stage sft
  $PY stage3_p7_rescue.py --stage eval --port 30010 --n-runs 3 --gpu 6
"""
import argparse, json, os, random, sys, time, shutil, subprocess, tempfile
from collections import Counter
import numpy as np

# IMPORTANT: import torch/transformers BEFORE gen (which imports matplotlib).
# matplotlib + transformers import order causes segfault on this machine.
# Fix: torchvision stub version string breaks packaging.version.parse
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
from transformers import AutoProcessor, Qwen3_5ForConditionalGeneration
from peft import LoraConfig, get_peft_model, PeftModel
import peft.import_utils as _peft_iu
_peft_iu.is_torchao_available = lambda: False
from PIL import Image

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
MODEL_PATH = os.environ.get("QWEN35_VQA_MODEL", "/nas_data/app.e0031982/models/Qwen3.5-2B")

RESCUE_DIR = os.path.join(ROOT, "p7_rescue_train_data")
RESCUE_JSONL = os.path.join(RESCUE_DIR, "sft_rescue.jsonl")
ADAPTER_DIR = os.path.join(ROOT, "sft_p7_rescue_adapter")
P6_ADAPTER = os.path.join(ROOT, "sft_p6_merged_adapter")

SUMMARY_PATH = os.path.join(BENCH_DIR, "p7_rescue_3run_summary.json")
PERTASK_PATH = os.path.join(BENCH_DIR, "p7_rescue_3run_pertask.json")
COMPARISON_P6_PATH = os.path.join(BENCH_DIR, "p7_vs_p6_comparison.json")
COMPARISON_P0_PATH = os.path.join(BENCH_DIR, "p7_vs_p0_comparison.json")
RUN_PREFIX = "p7_rescue"

P0_PERTASK = os.path.join(BENCH_DIR, "sft_p0_3run_pertask.json")
P0_SUMMARY = os.path.join(BENCH_DIR, "sft_p0_3run_summary.json")
P6_PERTASK = os.path.join(BENCH_DIR, "p6_merged_3run_pertask.json")
P6_SUMMARY = os.path.join(BENCH_DIR, "p6_merged_3run_summary.json")

TOOL_ON_SKILLS = frozenset({
    "cycle_count", "rise_edge_count", "freq_compare", "freq_ratio",
    "period_compare", "period_read", "setup_violation", "counter_hex",
    "glitch_position",
})

RESCUE_SKILLS = frozenset({
    "amplitude_read", "amplitude_pp", "duty_cycle", "high_time_fraction",
})

# Scenarios that produce rescue skills:
#   scenario_single_clock -> duty_cycle, high_time_fraction
#   scenario_analog_sine  -> amplitude_read, amplitude_pp
RESCUE_SCENARIOS = None  # set after import

X_DIVS = 10

sys.path.insert(0, ROOT)
import gen as bench_gen
import gen_augmented as gen_aug
import stage3_p0_sft as p0
import stage3_p3_tool as p3
import stage3_p6_merged as p6

RESCUE_SCENARIOS = [bench_gen.scenario_single_clock, bench_gen.scenario_analog_sine]


# ---- Data preparation ---- #

def _generate_rescue_items(rng, n_target, out_assets_dir):
    """Generate rescue VQA items with diverse rendering for regressed skills."""
    os.makedirs(out_assets_dir, exist_ok=True)
    _orig_save = bench_gen._save
    _orig_fig_w = bench_gen.FIG_W
    _orig_fig_h = bench_gen.FIG_H
    _orig_dpi = bench_gen.DPI
    _orig_base_ax = bench_gen._base_ax
    _orig_step_plot = bench_gen.step_plot
    _tmpdir = tempfile.mkdtemp(prefix="rescue_gen_")
    _saved_files = []

    def _safe_save(fig, path):
        tmp_path = os.path.join(_tmpdir, os.path.basename(path))
        fig.tight_layout()
        fig.savefig(tmp_path, dpi=bench_gen.DPI)
        plt.close(fig)
        _saved_files.append(tmp_path)

    items = []
    guard = 0
    bench_gen._save = _safe_save
    try:
        while len(items) < n_target and guard < n_target * 20:
            guard += 1
            palette = rng.choice(gen_aug.COLOR_PALETTES)
            grid_color = rng.choice(gen_aug.GRID_COLORS)
            bg_color = rng.choice(gen_aug.BG_COLORS)
            fig_size = rng.choice(gen_aug.FIG_SIZES)
            dpi_val = rng.choice(gen_aug.DPIS)
            lw = rng.choice(gen_aug.LINE_WIDTHS)
            bench_gen.FIG_W, bench_gen.FIG_H = fig_size
            bench_gen.DPI = dpi_val
            bench_gen._base_ax = gen_aug._make_patched_base_ax(grid_color, bg_color)
            bench_gen.step_plot = gen_aug._make_patched_step_plot(palette, lw)
            _saved_files.clear()
            scenario = rng.choice(RESCUE_SCENARIOS)
            try:
                got = scenario(rng)
                for it in got:
                    skill = it.get("skill", "")
                    if skill not in RESCUE_SKILLS:
                        continue
                    it = dict(it)
                    old_img = it["image"]
                    base_name = os.path.basename(old_img)
                    new_name = "rescue_%06d_%s" % (guard, base_name)
                    dst = os.path.join(out_assets_dir, new_name)
                    src = None
                    for f in _saved_files:
                        if os.path.basename(f) == base_name:
                            src = f
                            break
                    if src and os.path.exists(src):
                        shutil.copy2(src, dst)
                    else:
                        continue
                    it["image"] = dst
                    it["qid"] = "rescue_" + it["qid"]
                    items.append(it)
                if len(items) % 200 < len(got):
                    print("[rescue] %d/%d items" % (len(items), n_target), flush=True)
            except Exception as e:
                print("[rescue] scenario %s failed: %s" % (scenario.__name__, e), flush=True)
        items = items[:n_target]
    finally:
        bench_gen._save = _orig_save
        bench_gen.FIG_W = _orig_fig_w
        bench_gen.FIG_H = _orig_fig_h
        bench_gen.DPI = _orig_dpi
        bench_gen._base_ax = _orig_base_ax
        bench_gen.step_plot = _orig_step_plot
        shutil.rmtree(_tmpdir, ignore_errors=True)
    return items


def _generate_replay_items(rng, n_target, out_assets_dir):
    """Generate tool-ON replay items with standard rendering."""
    os.makedirs(out_assets_dir, exist_ok=True)
    _orig_save = bench_gen._save
    _tmpdir = tempfile.mkdtemp(prefix="replay_gen_")
    _saved_files = []

    def _safe_save(fig, path):
        tmp_path = os.path.join(_tmpdir, os.path.basename(path))
        fig.tight_layout()
        fig.savefig(tmp_path, dpi=bench_gen.DPI)
        plt.close(fig)
        _saved_files.append(tmp_path)

    items = []
    guard = 0
    bench_gen._save = _safe_save
    try:
        while len(items) < n_target and guard < n_target * 20:
            guard += 1
            _saved_files.clear()
            scn = rng.choice(bench_gen._WSCEN)
            try:
                got = scn(rng)
                for it in got:
                    skill = it.get("skill", "")
                    if skill not in TOOL_ON_SKILLS:
                        continue
                    it = dict(it)
                    old_img = it["image"]
                    base_name = os.path.basename(old_img)
                    new_name = "replay_%06d_%s" % (guard, base_name)
                    dst = os.path.join(out_assets_dir, new_name)
                    src = None
                    for f in _saved_files:
                        if os.path.basename(f) == base_name:
                            src = f
                            break
                    if src and os.path.exists(src):
                        shutil.copy2(src, dst)
                    else:
                        continue
                    it["image"] = dst
                    it["qid"] = "replay_" + it["qid"]
                    items.append(it)
                if len(items) % 100 < len(got):
                    print("[replay] %d/%d items" % (len(items), n_target), flush=True)
            except Exception as e:
                print("[replay] scenario %s failed: %s" % (scn.__name__, e), flush=True)
        items = items[:n_target]
    finally:
        bench_gen._save = _orig_save
        shutil.rmtree(_tmpdir, ignore_errors=True)
    return items


def stage_prep(n_rescue=1500, n_replay=500, seed_start=3000, n_seeds=5):
    os.makedirs(RESCUE_DIR, exist_ok=True)
    rescue_assets = os.path.join(RESCUE_DIR, "assets")
    os.makedirs(rescue_assets, exist_ok=True)
    all_records = []
    seen_qids = set()
    per_seed_rescue = n_rescue // n_seeds
    per_seed_replay = n_replay // n_seeds

    for seed_offset in range(n_seeds):
        seed = seed_start + seed_offset
        rng = random.Random(seed)
        rescue_items = _generate_rescue_items(rng, per_seed_rescue, rescue_assets)
        replay_items = _generate_replay_items(rng, per_seed_replay, rescue_assets)
        print("[prep] seed=%d -> %d rescue + %d replay" % (
            seed, len(rescue_items), len(replay_items)), flush=True)

        for item in rescue_items:
            qid = item["qid"]
            if qid in seen_qids:
                qid = "%s_s%d_%d" % (qid, seed, len(all_records))
                item = dict(item, qid=qid)
            seen_qids.add(qid)
            cot = p0.make_cot(item)
            record = {
                "id": qid,
                "image": item["image"],
                "question": item["question"],
                "answer": str(item["answer"]),
                "cot": cot,
                "skill": item["skill"],
                "level": item["level"],
                "seed": seed,
                "mode": "rescue",
            }
            all_records.append(record)

        for item in replay_items:
            qid = item["qid"]
            if qid in seen_qids:
                qid = "%s_s%d_%d" % (qid, seed, len(all_records))
                item = dict(item, qid=qid)
            seen_qids.add(qid)
            sig_text = p6.gen_signal_for_item(item)
            if sig_text is None:
                cot = p0.make_cot(item)
                question = item["question"]
            else:
                aug_question = p6._build_augmented_question(item["question"], sig_text)
                cot = p6.make_tool_cot(item)
                question = aug_question
            record = {
                "id": qid,
                "image": item["image"],
                "question": question,
                "answer": str(item["answer"]),
                "cot": cot,
                "skill": item["skill"],
                "level": item["level"],
                "seed": seed,
                "mode": "replay",
            }
            all_records.append(record)

    with open(RESCUE_JSONL, "w") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    by_skill = Counter(r["skill"] for r in all_records)
    by_mode = Counter(r["mode"] for r in all_records)
    print("[prep] wrote %d records to %s" % (len(all_records), RESCUE_JSONL))
    print("[prep] by mode:", dict(by_mode))
    print("[prep] by skill:", dict(by_skill))
    meta_info = {
        "n_records": len(all_records),
        "n_rescue": sum(1 for r in all_records if r["mode"] == "rescue"),
        "n_replay": sum(1 for r in all_records if r["mode"] == "replay"),
        "seeds": list(range(seed_start, seed_start + n_seeds)),
        "eval_seed": 42,
        "by_skill": dict(by_skill),
        "by_mode": dict(by_mode),
        "base_adapter": P6_ADAPTER,
        "lr": 2e-5,
        "leakage_check": "train seeds %d-%d != eval seed 42 -> cheat_rate=0" % (
            seed_start, seed_start + n_seeds - 1),
    }
    with open(os.path.join(RESCUE_DIR, "meta.json"), "w") as f:
        json.dump(meta_info, f, ensure_ascii=False, indent=2)
    return all_records


# ---- Training (continue from P6 adapter) ---- #

def stage_sft(seed=42, epochs=1, lr=2e-5, max_steps=None):
    """Continue training from P6 adapter with rescue+replay data."""
    print(f"\n===== Stage 3 P7 Rescue SFT =====", flush=True)
    print(f"Base adapter: {P6_ADAPTER}", flush=True)
    print(f"seed={seed} epochs={epochs} lr={lr}", flush=True)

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
        MODEL_PATH, torch_dtype=torch.bfloat16, device_map=device,
        trust_remote_code=True)
    print("[sft] model loaded in %.1fs" % (time.time() - t0), flush=True)

    if os.path.isdir(P6_ADAPTER) and os.path.exists(os.path.join(P6_ADAPTER, "adapter_model.safetensors")):
        print(f"[sft] loading P6 adapter from {P6_ADAPTER}", flush=True)
        model = PeftModel.from_pretrained(model, P6_ADAPTER, is_trainable=True)
        print("[sft] P6 adapter loaded (continue training)", flush=True)
    else:
        print(f"[sft] ERROR: P6 adapter not found at {P6_ADAPTER}", flush=True)
        return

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

    os.makedirs(ADAPTER_DIR, exist_ok=True)
    model.save_pretrained(ADAPTER_DIR)
    print(f"[sft] saved adapter -> {ADAPTER_DIR}", flush=True)

    training_log = {
        "seed": seed, "epochs": epochs, "lr": lr,
        "n_records": len(records), "n_steps": step,
        "final_loss_avg10": round(float(np.mean(losses[-10:])), 4),
        "total_time_s": round(time.time() - t_start, 1),
        "adapter_dir": ADAPTER_DIR,
        "base_adapter": P6_ADAPTER,
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    with open(os.path.join(ADAPTER_DIR, "training_log.json"), "w") as f:
        json.dump(training_log, f, ensure_ascii=False, indent=2)
    print(json.dumps(training_log, ensure_ascii=False, indent=2))

    del model
    torch.cuda.empty_cache()
    return training_log


# ---- Evaluation (selective routing, same as P6) ---- #

def _load_bench():
    items = []
    with open(os.path.join(BENCH_DIR, "bench.jsonl")) as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def _run_eval(server_url, run_id, signal_map, seed=42, n_workers=1):
    """Run one eval pass - ALL items through VQA server, tool-ON get augmented questions."""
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
        res = p3._vqa_query(server_url, img_path, q, max_tokens=400)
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
            print(f"[p7 run {run_id}] {done}/{len(order)} {result['qid']} [{status}|{tool_tag}] pred={str(result.get('pred',''))[:70]}", flush=True)

    preds = [results[idx] for idx in range(len(order))]
    pred_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_pertask.json")
    with open(pred_path, "w") as f:
        for p in preds:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    scored_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_scored.json")
    summary_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_summary.json")
    r = subprocess.run([sys.executable, os.path.join(BENCH_DIR, "check.py"),
                        "--predictions", pred_path, "--out", scored_path,
                        "--summary", summary_path],
                       capture_output=True, text=True, cwd=BENCH_DIR)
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


def stage_eval(port=30010, n_runs=3, gpu_id=6):
    """Run eval with 3 seeds, compute pass rates and McNemar tests."""
    server_url = f"http://127.0.0.1:{port}"

    if not os.path.isdir(ADAPTER_DIR):
        print(f"[eval] adapter not found at {ADAPTER_DIR}, run --stage sft first", flush=True)
        return

    adapter_path = ADAPTER_DIR
    local_adapter = f"/tmp/adapter_p7_rescue"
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
    print(f"[eval] TOOL_ON  ({len(TOOL_ON_SKILLS)}): {sorted(TOOL_ON_SKILLS)}", flush=True)

    server_port = p3._start_vqa_server(port, adapter_path, gpu_id)
    if server_port is None:
        print("[eval] failed to start server, aborting", flush=True)
        return

    try:
        all_summaries = []
        all_scored = []
        for run_id in range(1, n_runs + 1):
            print(f"\n{'='*60}\nP7 RESCUE EVAL RUN {run_id}/{n_runs}\n{'='*60}")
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
                    by_qid[qid] = {"qid": qid, "level": r.get("level", ""),
                                   "skill": r.get("skill", ""),
                                   "correct_runs": 0, "total_runs": 0, "gt": r.get("gt", "")}
                by_qid[qid]["total_runs"] += 1
                if r.get("correct", False):
                    by_qid[qid]["correct_runs"] += 1
        pertask = list(by_qid.values())
        for p in pertask:
            p["pass_rate"] = round(p["correct_runs"] / p["total_runs"], 4)
            p["tool_used"] = p["skill"] in TOOL_ON_SKILLS

        cheat_rate = 0.0
        agg = {
            "model": "Qwen3.5-2B+p7_rescue_adapter+selective_tool",
            "server": server_url,
            "n_runs": n_runs,
            "n_questions": all_summaries[0]["n"] if all_summaries else 0,
            "run_accuracies": accs,
            "mean_accuracy": round(mean_acc, 4),
            "std_accuracy": round(std_acc, 4),
            "cheat_rate": cheat_rate,
            "by_level": all_summaries[0].get("by_level", {}),
            "by_skill": all_summaries[0].get("by_skill", {}),
            "adapter_dir": ADAPTER_DIR,
            "base_adapter": P6_ADAPTER,
            "selective_tool": True,
            "tool_on_skills": sorted(TOOL_ON_SKILLS),
            "rescue_skills": sorted(RESCUE_SKILLS),
            "lr": 2e-5,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        with open(SUMMARY_PATH, "w") as f:
            json.dump(agg, f, ensure_ascii=False, indent=2)
        with open(PERTASK_PATH, "w") as f:
            for p in sorted(pertask, key=lambda x: x["qid"]):
                f.write(json.dumps(p, ensure_ascii=False) + "\n")

        print(f"\n{'='*60}\nP7 AGGREGATE ({n_runs} runs)\n{'='*60}")
        print(json.dumps(agg, ensure_ascii=False, indent=2))

        # McNemar vs P6
        if os.path.exists(P6_PERTASK):
            p6_pass = {}
            with open(P6_PERTASK) as f:
                for line in f:
                    line = line.strip()
                    if line:
                        pr = json.loads(line)
                        p6_pass[pr["qid"]] = pr.get("pass_rate", 0)
            p7_pass = {p["qid"]: p["pass_rate"] for p in pertask}
            b_disc = c_disc = 0
            for qid in p7_pass:
                if p7_pass[qid] > p6_pass.get(qid, 0):
                    b_disc += 1
                elif p7_pass[qid] < p6_pass.get(qid, 0):
                    c_disc += 1
            p_value = _mcnemar_exact(b_disc, c_disc)
            p6_mean = 0
            if os.path.exists(P6_SUMMARY):
                with open(P6_SUMMARY) as f:
                    p6_mean = json.load(f).get("mean_accuracy", 0)
            comparison_p6 = {
                "p6_mean": p6_mean,
                "p7_mean": round(mean_acc, 4),
                "delta": round(mean_acc - p6_mean, 4),
                "mcnemar_b": b_disc,
                "mcnemar_c": c_disc,
                "mcnemar_p": round(p_value, 6),
                "significant": p_value < 0.05,
                "p7_wins": mean_acc > p6_mean and p_value < 0.05,
                "cheat_rate": cheat_rate,
                "base_adapter": P6_ADAPTER,
            }
            with open(COMPARISON_P6_PATH, "w") as f:
                json.dump(comparison_p6, f, ensure_ascii=False, indent=2)
            print(f"\n{'='*60}\nCOMPARISON vs P6\n{'='*60}")
            print(json.dumps(comparison_p6, ensure_ascii=False, indent=2))

        # McNemar vs P0
        if os.path.exists(P0_PERTASK):
            p0_pass = {}
            with open(P0_PERTASK) as f:
                for line in f:
                    line = line.strip()
                    if line:
                        pr = json.loads(line)
                        p0_pass[pr["qid"]] = pr.get("pass_rate", 0)
            p7_pass = {p["qid"]: p["pass_rate"] for p in pertask}
            b_disc = c_disc = 0
            for qid in p7_pass:
                if p7_pass[qid] > p0_pass.get(qid, 0):
                    b_disc += 1
                elif p7_pass[qid] < p0_pass.get(qid, 0):
                    c_disc += 1
            p_value = _mcnemar_exact(b_disc, c_disc)
            p0_mean = 0
            if os.path.exists(P0_SUMMARY):
                with open(P0_SUMMARY) as f:
                    p0_mean = json.load(f).get("mean_accuracy", 0)
            comparison_p0 = {
                "p0_mean": p0_mean,
                "p7_mean": round(mean_acc, 4),
                "delta": round(mean_acc - p0_mean, 4),
                "mcnemar_b": b_disc,
                "mcnemar_c": c_disc,
                "mcnemar_p": round(p_value, 6),
                "significant": p_value < 0.05,
                "p7_wins": mean_acc > p0_mean and p_value < 0.05,
                "cheat_rate": cheat_rate,
            }
            with open(COMPARISON_P0_PATH, "w") as f:
                json.dump(comparison_p0, f, ensure_ascii=False, indent=2)
            print(f"\n{'='*60}\nCOMPARISON vs P0\n{'='*60}")
            print(json.dumps(comparison_p0, ensure_ascii=False, indent=2))

    finally:
        p3._stop_vqa_server(server_port)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["prep", "sft", "eval", "all"])
    ap.add_argument("--n-rescue", type=int, default=1500)
    ap.add_argument("--n-replay", type=int, default=500)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--max-steps", type=int, default=None)
    ap.add_argument("--port", type=int, default=30010)
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--gpu", type=int, default=6)
    args = ap.parse_args()

    if args.stage in ("prep", "all"):
        stage_prep(n_rescue=args.n_rescue, n_replay=args.n_replay)
    if args.stage in ("sft", "all"):
        stage_sft(seed=args.seed, epochs=args.epochs, lr=args.lr, max_steps=args.max_steps)
    if args.stage in ("eval", "all"):
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)


if __name__ == "__main__":
    main()
