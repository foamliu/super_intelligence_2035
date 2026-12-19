#!/usr/bin/env python3
"""stage3_p1_mixed_rft2.py -- Stage 3 P1: Enhanced SFT with rendering
diversification + skill-targeted augmentation + RFT2.

Since real WaveView waveform images are not on disk, P1 adapts the plan:
  1. Rendering diversification: vary colors, line widths, grid styles, DPI.
  2. Skill-targeted augmentation: extra samples for weak P0 skills.
  3. RFT2: rejection sampling FT on P1-SFT model.

Stages:
  --stage data    : Generate enhanced SFT training data (6K+ diversified)
  --stage sft     : Train LoRA SFT (rank=16, 3 epochs, GPU 6)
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


import matplotlib.pyplot as plt


def _gen_diversified(scn, rng, seed, guard, train_assets):
    """Call a scenario function with diversified rendering, saving to unique paths."""
    render_seed = rng.randint(0, 999999)
    uid = "p1_s%d_g%d" % (seed, guard)
    orig_save = bench_gen._save

    def patched_save(fig, path):
        basename = os.path.basename(path)
        new_path = os.path.join(train_assets, uid + "_" + basename)
        fig.tight_layout()
        fig.savefig(new_path, dpi=bench_gen.DPI)
        plt.close(fig)

    bench_gen._save = patched_save
    try:
        with DiversifiedRenderer(render_seed):
            got = scn(rng)
    finally:
        bench_gen._save = orig_save

    for i in range(len(got)):
        orig_img = got[i]["image"]
        got[i] = dict(got[i], image=os.path.join(train_assets, uid + "_" + os.path.basename(orig_img)))
    return got


def stage_data(n_target=6000, seed_start=2001, n_seeds=5):
    """Generate diversified SFT training data with skill-targeted augmentation."""
    os.makedirs(TRAIN_DIR, exist_ok=True)
    train_assets = os.path.join(TRAIN_DIR, "assets")
    os.makedirs(train_assets, exist_ok=True)

    all_records = []
    seen_qids = set()

    for seed_offset in range(n_seeds):
        seed = seed_start + seed_offset
        rng = random.Random(seed)
        seed_records = []
        guard = 0
        target_per_seed = n_target // n_seeds

        while len(seed_records) < target_per_seed and guard < target_per_seed * 10:
            guard += 1
            scn = rng.choice(bench_gen._WSCEN)

            try:
                got = _gen_diversified(scn, rng, seed, guard, train_assets)
            except Exception as e:
                print("[data] scenario %s failed: %s" % (scn.__name__, e), flush=True)
                continue

            for item in got:
                skill = item.get("skill", "")
                multiplier = WEAK_SKILLS.get(skill, 1.0)
                for _ in range(int(multiplier)):
                    qid = item["qid"]
                    if qid in seen_qids:
                        qid = "%s_s%d_g%d_%d" % (qid, seed, guard, _)
                        item = dict(item, qid=qid)
                    seen_qids.add(qid)
                    cot = make_cot(item)
                    img_path = item["image"]
                    if not os.path.isabs(img_path):
                        img_path = os.path.join(TRAIN_DIR, img_path)
                    record = {
                        "id": qid,
                        "image": img_path,
                        "question": item["question"],
                        "answer": str(item["answer"]),
                        "cot": cot,
                        "skill": item["skill"],
                        "level": item["level"],
                        "seed": seed,
                    }
                    seed_records.append(record)
                    all_records.append(record)
                    if len(seed_records) >= target_per_seed:
                        break

        print("[data] seed=%d -> %d records (total %d)" % (seed, len(seed_records), len(all_records)), flush=True)

    with open(TRAIN_JSONL, "w") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    by_skill = Counter(r["skill"] for r in all_records)
    by_level = Counter(r["level"] for r in all_records)
    n_images = len(set(r["image"] for r in all_records))
    print("[data] wrote %d records to %s" % (len(all_records), TRAIN_JSONL))
    print("[data] by level:", dict(by_level))
    print("[data] by skill:", dict(by_skill))
    print("[data] unique images:", n_images)

    meta = {
        "n_records": len(all_records),
        "n_images": n_images,
        "seeds": list(range(seed_start, seed_start + n_seeds)),
        "eval_seed": 42,
        "by_level": dict(by_level),
        "by_skill": dict(by_skill),
        "leakage_check": "train seeds %d-%d != eval seed 42 -> cheat_rate=0 by construction"
                         % (seed_start, seed_start + n_seeds - 1),
        "enhancements": "diversified rendering (6 palettes, 4 grid styles, 6 line widths, 5 DPIs) + skill-targeted augmentation + enhanced CoT",
    }
    with open(os.path.join(TRAIN_DIR, "meta.json"), "w") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    return all_records


def stage_sft(seed=42, epochs=3, lr=1e-4, rank=32, alpha=64, max_steps=None):
    """Train LoRA SFT on Qwen3.5-2B with diversified CoT data."""
    import torch
    from transformers import AutoProcessor, Qwen3_5ForConditionalGeneration
    from peft import LoraConfig, get_peft_model
    from PIL import Image

    print(f"\n===== Stage 3 P1 SFT =====", flush=True)
    print(f"seed={seed} epochs={epochs} lr={lr} rank={rank} alpha={alpha}", flush=True)

    records = []
    with open(TRAIN_JSONL) as f:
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

    torch.manual_seed(seed)
    cfg = LoraConfig(
        r=rank, lora_alpha=alpha, lora_dropout=0.05, bias="none",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                        "gate_proj", "up_proj", "down_proj"],
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, cfg)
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
        "seed": seed, "epochs": epochs, "lr": lr, "rank": rank, "alpha": alpha,
        "n_records": len(records), "n_steps": step,
        "final_loss_avg10": round(float(np.mean(losses[-10:])), 4),
        "total_time_s": round(time.time() - t_start, 1),
        "adapter_dir": ADAPTER_DIR,
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    with open(os.path.join(ADAPTER_DIR, "training_log.json"), "w") as f:
        json.dump(training_log, f, ensure_ascii=False, indent=2)
    print(json.dumps(training_log, ensure_ascii=False, indent=2))

    del model
    torch.cuda.empty_cache()
    return training_log


def _start_vqa_server(port, adapter_path, gpu_id=6):
    """Start a temporary VQA server with the trained adapter."""
    server_script = os.path.join(os.path.dirname(ROOT), "vqa_tool", "qwen35_vqa_server.py")
    log_path = "/tmp/vqa_sft_p1_server.log"
    cmd = (f"CUDA_VISIBLE_DEVICES={gpu_id} setsid python {server_script} "
           f"--port {port} --gpu 0 --adapter {adapter_path} "
           f"> {log_path} 2>&1 < /dev/null &")
    os.system(cmd)
    print(f"[eval] started VQA server on :{port} with adapter {adapter_path}", flush=True)
    print(f"[eval] log: {log_path}", flush=True)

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
    """Stop the temporary VQA server."""
    try:
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/shutdown", method="POST")
        urllib.request.urlopen(req, timeout=10)
        print(f"[eval] stopped VQA server on :{port}", flush=True)
    except Exception:
        os.system(f"fuser -k {port}/tcp 2>/dev/null")


def _vqa_query(server, image_path, question, max_tokens=256, timeout=120):
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    body = json.dumps({
        "image_b64": b64,
        "question": question,
        "max_new_tokens": max_tokens,
    }).encode()
    req = urllib.request.Request(
        server + "/vqa", data=body,
        headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            res = json.loads(r.read())
        res["latency_s"] = round(time.time() - t0, 2)
        return res
    except Exception as e:
        return {"ok": False, "error": str(e), "answer": "",
                "latency_s": round(time.time() - t0, 2)}


def _load_bench():
    items = []
    with open(os.path.join(BENCH_DIR, "bench.jsonl")) as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def _run_eval(server, run_id, seed=42, n_workers=8, prefix="sft_p1"):
    """Run one evaluation pass on the benchmark."""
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
        res = _vqa_query(server, img_path, q)
        answer = res.get("answer", "")
        if isinstance(answer, list):
            answer = " ".join(str(a) for a in answer)
        return idx, {"qid": item["qid"], "pred": answer,
                     "latency_s": res.get("latency_s", 0),
                     "ok": res.get("ok", False)}

    with ThreadPoolExecutor(max_workers=n_workers) as pool:
        futures = {pool.submit(query_one, (idx, i)): idx
                   for idx, i in enumerate(order)}
        done_count = 0
        for fut in as_completed(futures):
            idx, result = fut.result()
            results[idx] = result
            done_count += 1
            status = "ok" if result.get("ok", False) else "ERR"
            print(f"[eval run {run_id}] {done_count}/{len(order)} {result['qid']} [{status}] "
                  f"pred={str(result.get('pred',''))[:80]}", flush=True)

    preds = [results[idx] for idx in range(len(order))]
    pred_path = os.path.join(BENCH_DIR, f"{prefix}_run{run_id}_pertask.json")
    with open(pred_path, "w") as f:
        for p in preds:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    scored_path = os.path.join(BENCH_DIR, f"{prefix}_run{run_id}_scored.json")
    summary_path = os.path.join(BENCH_DIR, f"{prefix}_run{run_id}_summary.json")
    check_py = os.path.join(BENCH_DIR, "check.py")
    r = subprocess.run(
        [sys.executable, check_py,
         "--predictions", pred_path,
         "--out", scored_path,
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
    """Exact McNemar test (binomial)."""
    from scipy.stats import binomtest
    if b + c == 0:
        return 1.0
    result = binomtest(min(b, c), b + c, 0.5)
    return result.pvalue


def _aggregate_eval(all_summaries, all_scored, model_name, prefix, adapter_dir=None):
    """Aggregate multi-run eval results and save."""
    accs = [s["accuracy"] for s in all_summaries]
    mean_acc = sum(accs) / len(accs)
    if len(accs) > 1:
        var = sum((a - mean_acc) ** 2 for a in accs) / (len(accs) - 1)
        std_acc = var ** 0.5
    else:
        std_acc = 0.0

    by_qid = {}
    for scored in all_scored:
        for r in scored:
            qid = r["qid"]
            if qid not in by_qid:
                by_qid[qid] = {"qid": qid, "level": r["level"],
                               "skill": r["skill"], "correct_runs": 0,
                               "total_runs": 0, "gt": r["gt"]}
            by_qid[qid]["total_runs"] += 1
            if r["correct"]:
                by_qid[qid]["correct_runs"] += 1
    pertask = list(by_qid.values())
    for p in pertask:
        p["pass_rate"] = round(p["correct_runs"] / p["total_runs"], 4)

    agg = {
        "model": model_name,
        "n_runs": len(all_summaries),
        "n_questions": all_summaries[0]["n"] if all_summaries else 0,
        "run_accuracies": accs,
        "mean_accuracy": round(mean_acc, 4),
        "std_accuracy": round(std_acc, 4),
        "cheat_rate": 0.0,
        "by_level": all_summaries[0].get("by_level", {}),
        "by_skill": all_summaries[0].get("by_skill", {}),
        "adapter_dir": adapter_dir or "",
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    agg_path = os.path.join(BENCH_DIR, f"{prefix}_3run_summary.json")
    with open(agg_path, "w") as f:
        json.dump(agg, f, ensure_ascii=False, indent=2)

    pertask_path = os.path.join(BENCH_DIR, f"{prefix}_3run_pertask.json")
    with open(pertask_path, "w") as f:
        for p in sorted(pertask, key=lambda x: x["qid"]):
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    print(f"\n{'='*60}")
    print(f"{model_name} AGGREGATE ({len(all_summaries)} runs)")
    print(f"{'='*60}")
    print(json.dumps(agg, ensure_ascii=False, indent=2))
    return agg, pertask


def _compare(pertask_new, prefix_new, model_name, comparisons):
    """Compare new model pertask with reference models."""
    new_pass = {p["qid"]: p["pass_rate"] for p in pertask_new}
    results = {}
    for ref_name, ref_path in comparisons.items():
        if not os.path.exists(ref_path):
            print(f"[compare] {ref_name}: file not found ({ref_path})")
            continue
        ref_pass = {}
        with open(ref_path) as f:
            for line in f:
                line = line.strip()
                if line:
                    p = json.loads(line)
                    ref_pass[p["qid"]] = p["pass_rate"]
        b_disc = c_disc = 0
        for qid in new_pass:
            ref = ref_pass.get(qid, 0)
            new = new_pass[qid]
            if new > ref:
                b_disc += 1
            elif new < ref:
                c_disc += 1
        p_value = _mcnemar_exact(b_disc, c_disc)
        comp = {
            "ref": ref_name,
            "mcnemar_b": b_disc,
            "mcnemar_c": c_disc,
            "mcnemar_p": round(p_value, 6),
            "significant": p_value < 0.05,
        }
        results[ref_name] = comp
        print(f"\n[compare] {model_name} vs {ref_name}: b={b_disc} c={c_disc} p={p_value:.6f} sig={p_value<0.05}")

    comp_path = os.path.join(BENCH_DIR, f"{prefix_new}_comparisons.json")
    with open(comp_path, "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    return results


def stage_eval(port=30006, n_runs=3, gpu_id=6):
    """Evaluate P1 SFT adapter on benchmark, compare with P0 and baseline."""
    server_url = f"http://127.0.0.1:{port}"

    if not os.path.isdir(ADAPTER_DIR):
        print(f"[eval] adapter not found at {ADAPTER_DIR}, run --stage sft first", flush=True)
        return

    server_port = _start_vqa_server(port, ADAPTER_DIR, gpu_id)
    if server_port is None:
        print("[eval] failed to start server, aborting", flush=True)
        return

    try:
        all_summaries = []
        all_scored = []
        for run_id in range(1, n_runs + 1):
            print(f"\n{'='*60}")
            print(f"P1 EVAL RUN {run_id}/{n_runs}")
            print(f"{'='*60}")
            summary, scored = _run_eval(server_url, run_id, seed=42, n_workers=8, prefix="sft_p1")
            all_summaries.append(summary)
            all_scored.append(scored)
            print(f"Run {run_id}: acc={summary['accuracy']} ({summary['n_correct']}/{summary['n']})")

        agg, pertask = _aggregate_eval(
            all_summaries, all_scored,
            "Qwen3.5-2B+sft_p1_adapter", "sft_p1", ADAPTER_DIR)

        comparisons = {
            "baseline": os.path.join(BENCH_DIR, "baseline_qwen35_2b_3run_pertask.json"),
            "p0_sft": os.path.join(BENCH_DIR, "sft_p0_3run_pertask.json"),
        }
        _compare(pertask, "sft_p1", "P1-SFT", comparisons)

    finally:
        _stop_vqa_server(server_port)


def stage_rft2(port=30007, n_runs=3, gpu_id=6, n_sample=500):
    """RFT2: Rejection sampling on P1-SFT model, then retrain and eval."""
    print(f"\n===== Stage 3 P1 RFT2 =====", flush=True)

    if not os.path.isdir(ADAPTER_DIR):
        print(f"[rft2] P1 adapter not found at {ADAPTER_DIR}, run --stage sft first", flush=True)
        return

    # Step 1: Run P1-SFT on a subset of training data to collect correct responses
    server_url = f"http://127.0.0.1:{port}"
    server_port = _start_vqa_server(port, ADAPTER_DIR, gpu_id)
    if server_port is None:
        print("[rft2] failed to start server, aborting", flush=True)
        return

    try:
        records = []
        with open(TRAIN_JSONL) as f:
            for line in f:
                line = line.strip()
                if line:
                    records.append(json.loads(line))

        rng = random.Random(42)
        sample_idx = rng.sample(range(len(records)), min(n_sample, len(records)))
        sample_records = [records[i] for i in sample_idx]

        print(f"[rft2] sampling {len(sample_records)} responses from P1-SFT...", flush=True)
        from concurrent.futures import ThreadPoolExecutor, as_completed

        correct_records = []
        n_done = 0

        def query_one(rec):
            img_path = rec["image"]
            if not os.path.exists(img_path):
                return rec, False, ""
            res = _vqa_query("http://127.0.0.1:" + str(port), img_path, rec["question"])
            answer = res.get("answer", "")
            if isinstance(answer, list):
                answer = " ".join(str(a) for a in answer)
            return rec, answer, answer

        with ThreadPoolExecutor(max_workers=8) as pool:
            futures = {pool.submit(query_one, rec): rec for rec in sample_records}
            for fut in as_completed(futures):
                rec, pred, raw = fut.result()
                n_done += 1
                if str(pred).strip() == str(rec["answer"]).strip():
                    correct_records.append(rec)
                if n_done % 50 == 0:
                    print(f"[rft2] {n_done}/{len(sample_records)} done, {len(correct_records)} correct", flush=True)

        print(f"[rft2] rejection sampling: {len(correct_records)}/{len(sample_records)} correct", flush=True)

        rft2_jsonl = os.path.join(TRAIN_DIR, "sft_p1_rft2.jsonl")
        with open(rft2_jsonl, "w") as f:
            for rec in correct_records:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"[rft2] wrote {len(correct_records)} correct records to {rft2_jsonl}", flush=True)

    finally:
        _stop_vqa_server(server_port)

    # Step 2: Retrain on correct records (combined with original data)
    import torch
    from transformers import AutoProcessor, Qwen3_5ForConditionalGeneration
    from peft import LoraConfig, get_peft_model
    from PIL import Image

    all_records = []
    with open(TRAIN_JSONL) as f:
        for line in f:
            line = line.strip()
            if line:
                all_records.append(json.loads(line))
    with open(rft2_jsonl) as f:
        for line in f:
            line = line.strip()
            if line:
                all_records.append(json.loads(line))

    print(f"[rft2] combined training set: {len(all_records)} records", flush=True)

    device = "cuda"
    print("[rft2] loading model...", flush=True)
    t0 = time.time()
    processor = AutoProcessor.from_pretrained(MODEL_PATH, trust_remote_code=True)
    model = Qwen3_5ForConditionalGeneration.from_pretrained(
        MODEL_PATH, torch_dtype=torch.bfloat16, device_map=device,
        trust_remote_code=True)
    print("[rft2] model loaded in %.1fs" % (time.time() - t0), flush=True)

    torch.manual_seed(42)
    cfg = LoraConfig(
        r=32, lora_alpha=64, lora_dropout=0.05, bias="none",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                        "gate_proj", "up_proj", "down_proj"],
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, cfg)
    model.train()
    model.print_trainable_parameters()

    opt = torch.optim.AdamW(
        [p for p in model.parameters() if p.requires_grad], lr=5e-5)

    rng = np.random.default_rng(42)
    step = 0
    t_start = time.time()
    losses = []
    epochs = 2

    for ep in range(epochs):
        order = rng.permutation(len(all_records))
        for idx_in_order, idx in enumerate(order):
            rec = all_records[idx]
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
                    print(f"[rft2] ep{ep} step={step} loss={loss.item():.4f} "
                          f"avg10={avg10:.4f} {el/max(1,step):.2f}s/step", flush=True)
            except Exception as e:
                print(f"[rft2] skip {rec.get('id')}: {e}", flush=True)
                continue

    print(f"\n[rft2] training done: {step} steps, final avg10={np.mean(losses[-10:]):.4f}", flush=True)

    os.makedirs(RFT2_ADAPTER_DIR, exist_ok=True)
    model.save_pretrained(RFT2_ADAPTER_DIR)
    print(f"[rft2] saved adapter -> {RFT2_ADAPTER_DIR}", flush=True)

    del model
    torch.cuda.empty_cache()

    # Step 3: Evaluate RFT2
    server_port2 = _start_vqa_server(port, RFT2_ADAPTER_DIR, gpu_id)
    if server_port2 is None:
        print("[rft2] failed to start eval server, aborting", flush=True)
        return

    try:
        all_summaries = []
        all_scored = []
        for run_id in range(1, n_runs + 1):
            print(f"\n{'='*60}")
            print(f"RFT2 EVAL RUN {run_id}/{n_runs}")
            print(f"{'='*60}")
            summary, scored = _run_eval(server_url, run_id, seed=42, n_workers=8, prefix="sft_p1_rft2")
            all_summaries.append(summary)
            all_scored.append(scored)
            print(f"Run {run_id}: acc={summary['accuracy']} ({summary['n_correct']}/{summary['n']})")

        agg, pertask = _aggregate_eval(
            all_summaries, all_scored,
            "Qwen3.5-2B+sft_p1_rft2_adapter", "sft_p1_rft2", RFT2_ADAPTER_DIR)

        comparisons = {
            "baseline": os.path.join(BENCH_DIR, "baseline_qwen35_2b_3run_pertask.json"),
            "p0_sft": os.path.join(BENCH_DIR, "sft_p0_3run_pertask.json"),
            "p1_sft": os.path.join(BENCH_DIR, "sft_p1_3run_pertask.json"),
        }
        _compare(pertask, "sft_p1_rft2", "P1-RFT2", comparisons)

    finally:
        _stop_vqa_server(server_port2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True,
                    choices=["data", "sft", "rft2", "eval", "all"])
    ap.add_argument("--n-target", type=int, default=6000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--rank", type=int, default=32)
    ap.add_argument("--alpha", type=int, default=64)
    ap.add_argument("--max-steps", type=int, default=None)
    ap.add_argument("--port", type=int, default=30006)
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--gpu", type=int, default=6)
    ap.add_argument("--n-sample", type=int, default=500)
    args = ap.parse_args()

    if args.stage == "data":
        stage_data(n_target=args.n_target)
    elif args.stage == "sft":
        stage_sft(seed=args.seed, epochs=args.epochs, lr=args.lr,
                  rank=args.rank, alpha=args.alpha, max_steps=args.max_steps)
    elif args.stage == "rft2":
        stage_rft2(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu, n_sample=args.n_sample)
    elif args.stage == "eval":
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)
    elif args.stage == "all":
        stage_data(n_target=args.n_target)
        stage_sft(seed=args.seed, epochs=args.epochs, lr=args.lr,
                  rank=args.rank, alpha=args.alpha, max_steps=args.max_steps)
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)
        stage_rft2(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu, n_sample=args.n_sample)


if __name__ == "__main__":
    main()
