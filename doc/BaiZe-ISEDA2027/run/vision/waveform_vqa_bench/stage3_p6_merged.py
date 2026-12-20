#!/usr/bin/env python3
"""stage3_p6_merged.py -- P6: Merged SFT (visual diversity + tool-augmented training).

PRE-REGISTERED (2026-12-08, before running):
  Hypothesis: P4-aug (diverse rendering, 70%) and P4-selective (tool routing, 69.17%)
  are complementary (Oracle=87.50%). A single model trained on BOTH diverse rendering
  data AND tool-augmented examples for TOOL_ON skills should capture both strengths,
  potentially approaching the Oracle upper bound.

  Approach:
    1. Start from P4-aug adapter (already has diverse rendering visual skills)
    2. Generate tool-augmented training data for TOOL_ON skills (signal data in question)
    3. Also include pure VQA data for TOOL_OFF skills (prevent catastrophic forgetting)
    4. Continue training 1 epoch on merged data
    5. Eval with P4-selective routing (tool for TOOL_ON, pure VQA for TOOL_OFF)

  Arms:
    A = P0 (pure VQA, sft_p0_adapter)           -> 71.94% +/- 11.32% (3run)
    B = P4-aug (diverse rendering)               -> 70.0% +/- 0% (3run)
    C = P4-selective (P0 adapter + tool routing) -> 69.17% +/- 0% (3run)
    D = P6-merged (P4-aug + tool training + selective eval) -> THIS RUN

  Judge: McNemar per-question (run1) p<0.05 AND delta>0 vs P0 => P6 wins.
  cheat_rate=0 by construction (train seeds 2000-2004 != eval seed 42).

Usage:
  PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
  $PY stage3_p6_merged.py --stage prep
  CUDA_VISIBLE_DEVICES=6 $PY stage3_p6_merged.py --stage sft
  $PY stage3_p6_merged.py --stage eval --port 30009 --n-runs 3 --gpu 6
"""
import argparse, json, os, random, sys, time
import numpy as np

# IMPORTANT: import torch/transformers BEFORE gen (which imports matplotlib).
# matplotlib + transformers import order causes segfault on this machine.
import torch
from transformers import AutoProcessor, Qwen3_5ForConditionalGeneration
from peft import LoraConfig, get_peft_model, PeftModel
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
MODEL_PATH = os.environ.get("QWEN35_VQA_MODEL", "/nas_data/app.e0031982/models/Qwen3.5-2B")

MERGED_DIR = os.path.join(ROOT, "p6_merged_train_data")
MERGED_JSONL = os.path.join(MERGED_DIR, "sft_merged.jsonl")
ADAPTER_DIR = os.path.join(ROOT, "sft_p6_merged_adapter")
P4_AUG_ADAPTER = os.path.join(ROOT, "sft_p4_aug_adapter")

SUMMARY_PATH = os.path.join(BENCH_DIR, "p6_merged_3run_summary.json")
PERTASK_PATH = os.path.join(BENCH_DIR, "p6_merged_3run_pertask.json")
COMPARISON_PATH = os.path.join(BENCH_DIR, "p6_vs_p0_comparison.json")
RUN_PREFIX = "p6_merged"

P0_PERTASK = os.path.join(BENCH_DIR, "sft_p0_3run_pertask.json")
P0_SUMMARY = os.path.join(BENCH_DIR, "sft_p0_3run_summary.json")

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

X_DIVS = 10

sys.path.insert(0, ROOT)
import gen as bench_gen
import stage3_p0_sft as p0
import stage3_p3_tool as p3


# ---- Signal data generation from item meta ---- #

def _square_wave(n_cycles, duty=0.5, x_end=X_DIVS, n_pts=1000):
    period = x_end / n_cycles
    x = np.linspace(0, x_end, n_pts)
    phase = (x / period) % 1.0
    y = np.where(phase < duty, 1.0, 0.0)
    return x, y, period

def _digital_transitions(x, y, name="sig"):
    transitions = [(round(x[0], 2), int(y[0]))]
    prev = y[0]
    for i in range(1, len(y)):
        if y[i] != prev:
            transitions.append((round(x[i], 2), int(y[i])))
            prev = y[i]
    lines = [f"  {t:.2f} -> {v}" for t, v in transitions]
    return f"Signal {name} (digital, transitions):\n" + "\n".join(lines)

def gen_signal_for_item(item):
    """Generate signal data text from a gen.py item using its meta fields."""
    skill = item.get("skill", "")
    meta = item.get("meta", {})

    if skill in ("cycle_count", "rise_edge_count", "period_read"):
        n = meta.get("cycles", 5)
        duty = meta.get("duty", 0.5)
        x, y, _ = _square_wave(n, duty)
        return _digital_transitions(x, y, "clk")

    elif skill in ("freq_ratio", "period_compare", "freq_compare"):
        na = meta.get("na", 3)
        nb = meta.get("nb", 6)
        xa, ya, _ = _square_wave(na)
        xb, yb, _ = _square_wave(nb)
        return _digital_transitions(xa, ya, "A") + "\n\n" + _digital_transitions(xb, yb, "B")

    elif skill == "counter_hex":
        bits = meta.get("bits", 3)
        n_cycles = meta.get("n_cycles", 5)
        period = X_DIVS / n_cycles
        clk_x, clk_y, _ = _square_wave(n_cycles)
        parts = [_digital_transitions(clk_x, clk_y, "clk")]
        for b in range(bits):
            bx = np.linspace(0, X_DIVS, 1000)
            by = np.zeros_like(bx)
            for cyc in range(n_cycles + 1):
                val = (cyc % (1 << bits)) >> b & 1
                x0 = cyc * period
                x1 = (cyc + 1) * period
                mask = (bx >= x0) & (bx < x1)
                by[mask] = val
            parts.append(_digital_transitions(bx, by, f"q{b}"))
        return "\n\n".join(parts)

    elif skill == "setup_violation":
        n = meta.get("n_cycles", meta.get("n", 4))
        delay_div = meta.get("delay_div", 0.5)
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
        return _digital_transitions(x, clk, "clk") + "\n\n" + _digital_transitions(x, data, "data")

    elif skill == "glitch_position":
        n = meta.get("n_cycles", meta.get("n", 5))
        glitch_cycle = meta.get("glitch_cycle", 1)
        period = X_DIVS / n
        x = np.linspace(0, X_DIVS, 1000)
        phase = (x / period) % 1.0
        y = np.where(phase < 0.5, 1.0, 0.0)
        g0 = glitch_cycle * period + 0.62 * period
        g1 = glitch_cycle * period + 0.78 * period
        mask = (x >= g0) & (x < g1)
        y[mask] = 1.0
        return _digital_transitions(x, y, "data")

    return None


# ---- Tool-augmented CoT templates ---- #

TOOL_COT_TEMPLATES = {
    "cycle_count": "Looking at the waveform image and the signal data, I can see a clock signal. From the transitions, I count each complete cycle (rising edge to next rising edge). The signal data shows {n} complete cycles. The answer is {answer}.",
    "rise_edge_count": "Using the signal data, I count transitions from 0 to 1 (rising edges). Scanning through the transitions list, I find {n} rising edges. The answer is {answer}.",
    "period_read": "The period is the time for one complete cycle. From the signal data, the signal has {n} complete cycles in 10 divisions. So the period is 10/{n} = {answer} divisions. The answer is {answer}.",
    "freq_ratio": "From the signal data, signal A has {na} complete cycles and signal B has {nb} complete cycles in the same time window. The frequency ratio A:B = {na}:{nb}. The answer is {answer}.",
    "period_compare": "From the signal data, signal A has {na} cycles and signal B has {nb} cycles. Fewer cycles means longer period. Signal A has fewer cycles, so A has the longer period. The answer is {answer}.",
    "freq_compare": "From the signal data, signal A has {na} cycles and signal B has {nb} cycles. More cycles means higher frequency. Signal B has more cycles, so B has the higher frequency. The answer is {answer}.",
    "counter_hex": "From the signal data, this is a {bits}-bit counter clocked by clk. After {n_cycles} clock cycles, the counter value is {n_cycles} mod 2^{bits} = {final}. In hexadecimal: 0x{hex_val}. The answer is 0x{hex_val}.",
    "setup_violation": "From the signal data, the data signal changes {delay} divisions after each clock rising edge. Setup time requires data stable for at least 0.3 divisions. Since {delay} {cmp} 0.3, there is {result} setup-time violation. The answer is {answer}.",
    "glitch_position": "From the signal data, I can see an unexpected transition in the signal that breaks the regular pattern. This glitch occurs in cycle {glitch_cycle}. The answer is {answer}.",
}

def make_tool_cot(item):
    skill = item["skill"]
    meta = item.get("meta", {})
    answer = item["answer"]
    tpl = TOOL_COT_TEMPLATES.get(skill, "The answer is {}.".format(answer))

    if skill == "cycle_count":
        return tpl.format(n=meta.get("cycles", answer), answer=answer)
    elif skill == "rise_edge_count":
        return tpl.format(n=meta.get("cycles", answer), answer=answer)
    elif skill == "period_read":
        return tpl.format(n=meta.get("cycles", 1), answer=answer)
    elif skill in ("freq_ratio", "period_compare", "freq_compare"):
        return tpl.format(na=meta.get("na", 1), nb=meta.get("nb", 1), answer=answer)
    elif skill == "counter_hex":
        final = meta.get("final", 0)
        return tpl.format(bits=meta.get("bits", 3), n_cycles=meta.get("n_cycles", 0),
                          final=final, hex_val="%x" % final, answer=answer)
    elif skill == "setup_violation":
        delay = meta.get("delay_div", 0.5)
        violated = meta.get("violated", False)
        cmp_str = "<" if delay < 0.3 else ">="
        result = "a" if violated else "no"
        return tpl.format(delay=delay, cmp=cmp_str, result=result, answer=answer)
    elif skill == "glitch_position":
        return tpl.format(glitch_cycle=meta.get("glitch_cycle", 1), answer=answer)
    return tpl


def _build_augmented_question(question, signal_text):
    return (f"{question}\n\n"
            f"[Tool: Waveform signal data (from VCD/CSV source)]\n{signal_text}\n[End of signal data]\n"
            f"Use both the waveform image and the signal data above to answer. Show your reasoning briefly, then state your final answer.")


# ---- Data preparation ---- #

def stage_prep(n_target_tool=1500, n_target_vqa=1500, seed_start=2000, n_seeds=5):
    """Generate merged training data: tool-augmented for TOOL_ON + pure VQA for TOOL_OFF."""
    os.makedirs(MERGED_DIR, exist_ok=True)

    tool_records = []
    vqa_records = []
    seen_qids = set()

    per_seed_tool = n_target_tool // n_seeds
    per_seed_vqa = n_target_vqa // n_seeds

    for seed_offset in range(n_seeds):
        seed = seed_start + seed_offset
        rng = random.Random(seed)
        seed_tool = []
        seed_vqa = []
        guard = 0
        while (len(seed_tool) < per_seed_tool or len(seed_vqa) < per_seed_vqa) and guard < (per_seed_tool + per_seed_vqa) * 10:
            guard += 1
            scn = rng.choice(bench_gen._WSCEN)
            try:
                got = scn(rng)
            except Exception as e:
                continue
            for item in got:
                skill = item.get("skill", "")
                qid = item["qid"]
                if qid in seen_qids:
                    qid = "%s_s%d_%d" % (qid, seed, guard)
                    item = dict(item, qid=qid)
                seen_qids.add(qid)

                img_path = os.path.join(BENCH_DIR, item["image"])
                if not os.path.exists(img_path):
                    continue

                if skill in TOOL_ON_SKILLS and len(seed_tool) < per_seed_tool:
                    sig_text = gen_signal_for_item(item)
                    if sig_text is None:
                        continue
                    aug_question = _build_augmented_question(item["question"], sig_text)
                    cot = make_tool_cot(item)
                    record = {
                        "id": qid,
                        "image": img_path,
                        "question": aug_question,
                        "answer": str(item["answer"]),
                        "cot": cot,
                        "skill": skill,
                        "level": item["level"],
                        "seed": seed,
                        "mode": "tool",
                    }
                    seed_tool.append(record)
                    tool_records.append(record)

                elif skill in TOOL_OFF_SKILLS and len(seed_vqa) < per_seed_vqa:
                    cot = p0.make_cot(item)
                    record = {
                        "id": qid,
                        "image": img_path,
                        "question": item["question"],
                        "answer": str(item["answer"]),
                        "cot": cot,
                        "skill": skill,
                        "level": item["level"],
                        "seed": seed,
                        "mode": "vqa",
                    }
                    seed_vqa.append(record)
                    vqa_records.append(record)

        print("[prep] seed=%d -> %d tool + %d vqa (total %d tool + %d vqa)" % (
            seed, len(seed_tool), len(seed_vqa), len(tool_records), len(vqa_records)), flush=True)

    all_records = tool_records + vqa_records
    with open(MERGED_JSONL, "w") as f:
        for rec in all_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    from collections import Counter
    by_skill = Counter(r["skill"] for r in all_records)
    by_mode = Counter(r["mode"] for r in all_records)
    print("[prep] wrote %d records to %s" % (len(all_records), MERGED_JSONL))
    print("[prep] by mode:", dict(by_mode))
    print("[prep] by skill:", dict(by_skill))

    meta_info = {
        "n_records": len(all_records),
        "n_tool": len(tool_records),
        "n_vqa": len(vqa_records),
        "seeds": list(range(seed_start, seed_start + n_seeds)),
        "eval_seed": 42,
        "by_skill": dict(by_skill),
        "by_mode": dict(by_mode),
        "base_adapter": P4_AUG_ADAPTER,
        "leakage_check": "train seeds %d-%d != eval seed 42 -> cheat_rate=0 by construction" % (seed_start, seed_start + n_seeds - 1),
    }
    with open(os.path.join(MERGED_DIR, "meta.json"), "w") as f:
        json.dump(meta_info, f, ensure_ascii=False, indent=2)
    return all_records


# ---- Training (continue from P4-aug adapter) ---- #

def stage_sft(seed=42, epochs=1, lr=5e-5, rank=16, alpha=32, max_steps=None):
    """Continue training from P4-aug adapter with merged data."""
    print(f"\n===== Stage 3 P6 Merged SFT =====", flush=True)
    print(f"Base adapter: {P4_AUG_ADAPTER}", flush=True)
    print(f"seed={seed} epochs={epochs} lr={lr} rank={rank} alpha={alpha}", flush=True)

    records = []
    with open(MERGED_JSONL) as f:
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

    if os.path.isdir(P4_AUG_ADAPTER) and os.path.exists(os.path.join(P4_AUG_ADAPTER, "adapter_model.safetensors")):
        print(f"[sft] loading P4-aug adapter from {P4_AUG_ADAPTER}", flush=True)
        model = PeftModel.from_pretrained(model, P4_AUG_ADAPTER, is_trainable=True)
        print("[sft] P4-aug adapter loaded (continue training)", flush=True)
    else:
        print("[sft] P4-aug adapter not found, training from scratch with new LoRA", flush=True)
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
        "base_adapter": P4_AUG_ADAPTER,
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    with open(os.path.join(ADAPTER_DIR, "training_log.json"), "w") as f:
        json.dump(training_log, f, ensure_ascii=False, indent=2)
    print(json.dumps(training_log, ensure_ascii=False, indent=2))

    del model
    torch.cuda.empty_cache()
    return training_log


# ---- Evaluation (selective routing, same as P4-selective) ---- #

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
    import subprocess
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
            print(f"[p6 run {run_id}] {done}/{len(order)} {result['qid']} [{status}|{tool_tag}] pred={str(result.get('pred',''))[:70]}", flush=True)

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

def stage_eval(port=30009, n_runs=3, gpu_id=6):
    import shutil
    server_url = f"http://127.0.0.1:{port}"

    if not os.path.isdir(ADAPTER_DIR):
        print(f"[eval] adapter not found at {ADAPTER_DIR}, run --stage sft first", flush=True)
        return

    adapter_path = ADAPTER_DIR
    local_adapter = f"/tmp/adapter_p6_merged"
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
    print(f"[eval] TOOL_OFF ({len(TOOL_OFF_SKILLS)}): {sorted(TOOL_OFF_SKILLS)}", flush=True)

    server_port = p3._start_vqa_server(port, adapter_path, gpu_id)
    if server_port is None:
        print("[eval] failed to start server, aborting", flush=True)
        return

    try:
        all_summaries = []
        all_scored = []
        for run_id in range(1, n_runs + 1):
            print(f"\n{'='*60}\nP6 MERGED EVAL RUN {run_id}/{n_runs}\n{'='*60}")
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
        agg = {
            "model": "Qwen3.5-2B+p6_merged_adapter+selective_tool",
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
            "base_adapter": P4_AUG_ADAPTER,
            "selective_tool": True,
            "tool_on_skills": sorted(TOOL_ON_SKILLS),
            "tool_off_skills": sorted(TOOL_OFF_SKILLS),
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        with open(SUMMARY_PATH, "w") as f:
            json.dump(agg, f, ensure_ascii=False, indent=2)
        with open(PERTASK_PATH, "w") as f:
            for p in sorted(pertask, key=lambda x: x["qid"]):
                f.write(json.dumps(p, ensure_ascii=False) + "\n")

        print(f"\n{'='*60}\nP6 AGGREGATE ({n_runs} runs)\n{'='*60}")
        print(json.dumps(agg, ensure_ascii=False, indent=2))

        if os.path.exists(P0_PERTASK):
            p0_pass = {}
            with open(P0_PERTASK) as f:
                for line in f:
                    line = line.strip()
                    if line:
                        p = json.loads(line)
                        p0_pass[p["qid"]] = p.get("pass_rate", 0)
            p6_pass = {p["qid"]: p["pass_rate"] for p in pertask}
            b_disc = c_disc = 0
            for qid in p6_pass:
                if p6_pass[qid] > p0_pass.get(qid, 0):
                    b_disc += 1
                elif p6_pass[qid] < p0_pass.get(qid, 0):
                    c_disc += 1
            p_value = _mcnemar_exact(b_disc, c_disc)
            p0_mean = 0
            if os.path.exists(P0_SUMMARY):
                with open(P0_SUMMARY) as f:
                    p0_mean = json.load(f).get("mean_accuracy", 0)
            comparison = {
                "p0_mean": p0_mean,
                "p6_mean": round(mean_acc, 4),
                "delta": round(mean_acc - p0_mean, 4),
                "mcnemar_b": b_disc,
                "mcnemar_c": c_disc,
                "mcnemar_p": round(p_value, 6),
                "significant": p_value < 0.05,
                "cheat_rate": cheat_rate,
                "base_adapter": P4_AUG_ADAPTER,
            }
            with open(COMPARISON_PATH, "w") as f:
                json.dump(comparison, f, ensure_ascii=False, indent=2)
            print(f"\n{'='*60}\nCOMPARISON vs P0\n{'='*60}")
            print(json.dumps(comparison, ensure_ascii=False, indent=2))
    finally:
        p3._stop_vqa_server(server_port)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["prep", "sft", "eval", "all"])
    ap.add_argument("--n-target-tool", type=int, default=1500)
    ap.add_argument("--n-target-vqa", type=int, default=1500)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--lr", type=float, default=5e-5)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--max-steps", type=int, default=None)
    ap.add_argument("--port", type=int, default=30009)
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--gpu", type=int, default=6)
    args = ap.parse_args()

    if args.stage == "prep":
        stage_prep(n_target_tool=args.n_target_tool, n_target_vqa=args.n_target_vqa)
    elif args.stage == "sft":
        stage_sft(seed=args.seed, epochs=args.epochs, lr=args.lr,
                  rank=args.rank, alpha=args.alpha, max_steps=args.max_steps)
    elif args.stage == "eval":
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)
    elif args.stage == "all":
        stage_prep(n_target_tool=args.n_target_tool, n_target_vqa=args.n_target_vqa)
        stage_sft(seed=args.seed, epochs=args.epochs, lr=args.lr,
                  rank=args.rank, alpha=args.alpha, max_steps=args.max_steps)
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)


if __name__ == "__main__":
    main()
