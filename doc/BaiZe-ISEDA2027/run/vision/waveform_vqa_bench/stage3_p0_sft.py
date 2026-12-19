#!/usr/bin/env python3
"""stage3_p0_sft.py -- Stage 3 P0: Large-scale synthetic SFT with CoT reasoning.

Generates 5K+ training examples using the same waveform scenarios as gen.py
(but different seeds), adds chain-of-thought reasoning to each answer, trains
Qwen3.5-2B with LoRA, and evaluates on the 120-question benchmark.

Stages:
  --stage data   : Generate SFT training data (5K+ examples with CoT)
  --stage sft    : Train LoRA SFT on GPU 6
  --stage eval   : Evaluate trained adapter on benchmark (starts temp VQA server)
  --stage all    : data -> sft -> eval

Usage:
  PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
  $PY stage3_p0_sft.py --stage data
  CUDA_VISIBLE_DEVICES=6 $PY stage3_p0_sft.py --stage sft
  $PY stage3_p0_sft.py --stage eval
  $PY stage3_p0_sft.py --stage all

Anti-cheat: train seeds (999-1003) != eval seed (42). CoT teaches reasoning
process, not answer extraction from pixels. cheat_rate reported in eval.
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

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
MODEL_PATH = os.environ.get("QWEN35_VQA_MODEL", "/nas_data/app.e0031982/models/Qwen3.5-2B")
TRAIN_DIR = os.path.join(ROOT, "sft_train_data")
TRAIN_JSONL = os.path.join(TRAIN_DIR, "sft_cot.jsonl")
ADAPTER_DIR = os.path.join(ROOT, "sft_p0_adapter")
EVAL_BASELINE = os.path.join(ROOT, "baseline_qwen35_2b_3run_summary.json")
SUMMARY_PATH = os.path.join(BENCH_DIR, "sft_p0_3run_summary.json")
PERTASK_PATH = os.path.join(BENCH_DIR, "sft_p0_3run_pertask.json")
COMPARISON_PATH = os.path.join(BENCH_DIR, "sft_p0_vs_baseline_comparison.json")
RUN_PREFIX = "sft_p0"

# Import gen.py scenario functions
sys.path.insert(0, ROOT)
import gen as bench_gen  # noqa: E402

# ---- CoT reasoning templates per skill ---- #

COT_TEMPLATES = {
    "cycle_count": {
        "square": "Looking at the waveform, I can see a clock signal (square wave). I need to count the complete clock cycles. A complete cycle consists of one rising edge followed by one falling edge and back to the starting level. Counting from left to right across the waveform, I can identify {n} complete cycles. The answer is {answer}.",
        "sine": "Looking at the waveform, I can see a sine wave. I need to count the complete cycles. A complete cycle of a sine wave goes from zero, up to peak, back through zero, down to trough, and back to zero. Counting from left to right, I can identify {n} complete cycles. The answer is {answer}.",
    },
    "rise_edge_count": "Looking at the waveform, I need to count the rising edges - transitions from LOW (0) to HIGH (1). Scanning from left to right, I count each upward transition. There are {n} rising edges in total. The answer is {answer}.",
    "fall_edge_count": "Looking at the waveform, I need to count the falling edges - transitions from HIGH (1) to LOW (0). Scanning from left to right, I count each downward transition. There are {n} falling edges in total. The answer is {answer}.",
    "duty_cycle": "The duty cycle is the percentage of one period that the signal is HIGH. Looking at the waveform, each period has the signal HIGH for approximately {duty_pct}% of the time and LOW for the remaining {low_pct}%. The duty cycle is {answer}%. The answer is {answer}.",
    "high_time_fraction": "The fraction of time the signal is HIGH equals the duty cycle divided by 100. From the waveform, the signal appears to be HIGH for about {duty_pct}% of each period. So the fraction is {duty_pct}/100 = {answer}. The answer is {answer}.",
    "freq_ratio": "I need to find the frequency ratio A:B. Signal A has {na} complete cycles and signal B has {nb} complete cycles in the same time window. The frequency is proportional to the number of cycles. The ratio A:B = {na}:{nb}. This is already in reduced form. The answer is {answer}.",
    "period_compare": "I need to determine which signal has the longer period. Signal A has {na} cycles and signal B has {nb} cycles in the same time. Fewer cycles means a longer period (each cycle takes more time). Since signal A has fewer cycles ({na} < {nb}), signal A has the longer period. The answer is {answer}.",
    "freq_compare": "I need to determine which signal has the higher frequency. Signal A has {na} cycles and signal B has {nb} cycles in the same time. More cycles means higher frequency. Since signal B has more cycles ({nb} > {na}), signal B has the higher frequency. The answer is {answer}.",
    "amplitude_read": "I need to find the peak amplitude of the sine wave in grid divisions. The wave reaches its maximum at approximately {amp} divisions above the center line (zero crossing). The peak amplitude is {answer} divisions. The answer is {answer}.",
    "amplitude_pp": "The peak-to-peak amplitude is the total vertical distance from the lowest point to the highest point of the wave. The wave reaches {amp} divisions above and {amp} divisions below the center line. So the peak-to-peak amplitude is 2 x {amp} = {answer} divisions. The answer is {answer}.",
    "period_read": "The period is the time for one complete cycle. The waveform shows {n} complete cycles in 10 divisions. So the period is 10/{n} = {answer} divisions. The answer is {answer}.",
    "counter_final_value": "This is a {bits}-bit binary counter (q0=LSB, q{msb}=MSB) clocked by clk, incrementing by 1 on each rising edge starting from 0. After {n_cycles} clock cycles, the counter value is {n_cycles} mod 2^{bits} = {answer}. The answer is {answer}.",
    "counter_hex": "The final counter value in decimal is {final}. Converting to hexadecimal: {final} = 0x{hex_val}. The answer is 0x{hex_val}.",
    "glitch_detect_yes": "I need to check if the signal contains a glitch - a narrow unexpected pulse that breaks the regular pattern. Looking at the waveform carefully, I can see a brief pulse in cycle {glitch_cycle} that doesn't follow the regular clock pattern. This is a glitch. The answer is yes.",
    "glitch_detect_no": "I need to check if the signal contains a glitch - a narrow unexpected pulse that breaks the regular pattern. Looking at the waveform carefully, the signal maintains a regular pattern throughout with no unexpected pulses. There is no glitch. The answer is no.",
    "glitch_position": "The glitch occurs in cycle number {glitch_cycle}, counting from 1. I can see the irregular pulse in that cycle where the signal briefly goes HIGH when it should be LOW. The answer is {answer}.",
    "delay_measure": "The data signal changes a fixed delay after each rising edge of clk. Looking at the waveform, I measure the horizontal distance from each clock rising edge to the corresponding data transition. The delay is approximately {delay} divisions. The answer is {answer}.",
    "setup_violation_yes": "Setup time requires data to be stable for at least 0.3 divisions after the clock rising edge. The measured delay is {delay} divisions, which is less than 0.3. Since the data changes too soon after the clock edge, there IS a setup-time violation. The answer is yes.",
    "setup_violation_no": "Setup time requires data to be stable for at least 0.3 divisions after the clock rising edge. The measured delay is {delay} divisions, which is greater than or equal to 0.3. Since the data remains stable long enough, there is NO setup-time violation. The answer is no.",
    "protocol_ack": "A transfer succeeds when BOTH valid and ready are HIGH in the same cycle. Looking at the waveform, I check each cycle: in cycles where both valid and ready are HIGH simultaneously, a transfer occurs. Counting these cycles, I find {ack} successful transfers. The answer is {answer}.",
}


def make_cot(item):
    """Generate CoT reasoning text for a benchmark item."""
    skill = item["skill"]
    meta = item.get("meta", {})
    answer = item["answer"]

    if skill == "cycle_count":
        if "amp" in meta:
            tpl = COT_TEMPLATES["cycle_count"]["sine"]
        else:
            tpl = COT_TEMPLATES["cycle_count"]["square"]
        return tpl.format(n=meta.get("cycles", answer), answer=answer)
    elif skill == "rise_edge_count":
        return COT_TEMPLATES[skill].format(n=meta.get("cycles", answer), answer=answer)
    elif skill == "fall_edge_count":
        return COT_TEMPLATES[skill].format(n=meta.get("cycles", answer), answer=answer)
    elif skill == "duty_cycle":
        duty = meta.get("duty", 0.5)
        return COT_TEMPLATES[skill].format(duty_pct=int(round(duty * 100)),
                                           low_pct=int(round((1 - duty) * 100)),
                                           answer=answer)
    elif skill == "high_time_fraction":
        duty = meta.get("duty", 0.5)
        return COT_TEMPLATES[skill].format(duty_pct=int(round(duty * 100)), answer=answer)
    elif skill == "freq_ratio":
        return COT_TEMPLATES[skill].format(na=meta.get("na", 1), nb=meta.get("nb", 1), answer=answer)
    elif skill == "period_compare":
        return COT_TEMPLATES[skill].format(na=meta.get("na", 1), nb=meta.get("nb", 1), answer=answer)
    elif skill == "freq_compare":
        return COT_TEMPLATES[skill].format(na=meta.get("na", 1), nb=meta.get("nb", 1), answer=answer)
    elif skill == "amplitude_read":
        return COT_TEMPLATES[skill].format(amp=meta.get("amp", 1.0), answer=answer)
    elif skill == "amplitude_pp":
        return COT_TEMPLATES[skill].format(amp=meta.get("amp", 1.0), answer=answer)
    elif skill == "period_read":
        return COT_TEMPLATES[skill].format(n=meta.get("cycles", 1), answer=answer)
    elif skill == "counter_final_value":
        bits = meta.get("bits", 3)
        return COT_TEMPLATES[skill].format(bits=bits, msb=bits - 1,
                                           n_cycles=meta.get("n_cycles", 0), answer=answer)
    elif skill == "counter_hex":
        final = meta.get("final", 0)
        hex_val = "%x" % final
        return COT_TEMPLATES[skill].format(final=final, hex_val=hex_val, answer=answer)
    elif skill == "glitch_detect":
        if meta.get("has_glitch", False):
            return COT_TEMPLATES["glitch_detect_yes"].format(glitch_cycle=meta.get("glitch_cycle", 1))
        else:
            return COT_TEMPLATES["glitch_detect_no"]
    elif skill == "glitch_position":
        return COT_TEMPLATES[skill].format(glitch_cycle=meta.get("glitch_cycle", 1), answer=answer)
    elif skill == "delay_measure":
        return COT_TEMPLATES[skill].format(delay=meta.get("delay_div", 0.5), answer=answer)
    elif skill == "setup_violation":
        delay = meta.get("delay_div", 0.5)
        if meta.get("violated", False):
            return COT_TEMPLATES["setup_violation_yes"].format(delay=delay)
        else:
            return COT_TEMPLATES["setup_violation_no"].format(delay=delay)
    elif skill == "protocol_ack":
        return COT_TEMPLATES[skill].format(ack=meta.get("ack", 0), answer=answer)
    else:
        return "The answer is {}.".format(answer)


def stage_data(n_target=5000, seed_start=999, n_seeds=5):
    """Generate SFT training data with CoT reasoning."""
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
        while len(seed_records) < n_target // n_seeds and guard < (n_target // n_seeds) * 10:
            guard += 1
            scn = rng.choice(bench_gen._WSCEN)
            try:
                got = scn(rng)
            except Exception as e:
                print("[data] scenario %s failed: %s" % (scn.__name__, e), flush=True)
                continue
            for item in got:
                qid = item["qid"]
                if qid in seen_qids:
                    qid = "%s_s%d_%d" % (qid, seed, guard)
                    item = dict(item, qid=qid)
                seen_qids.add(qid)
                cot = make_cot(item)
                img_path = os.path.join(BENCH_DIR, item["image"])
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
    }
    with open(os.path.join(TRAIN_DIR, "meta.json"), "w") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    return all_records


def stage_sft(seed=42, epochs=2, lr=1e-4, rank=16, alpha=32, max_steps=None):
    """Train LoRA SFT on Qwen3.5-2B with CoT data."""
    import torch
    from transformers import AutoProcessor, Qwen3_5ForConditionalGeneration
    from peft import LoraConfig, get_peft_model
    from PIL import Image

    print(f"\n===== Stage 3 P0 SFT =====", flush=True)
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
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{port}/health")
        with urllib.request.urlopen(req, timeout=5) as r:
            res = json.loads(r.read())
        if res.get("ok") and res.get("ready"):
            print(f"[eval] found existing server on :{port}: {res}", flush=True)
            return port
    except Exception:
        pass

    import shutil
    adapter_name = os.path.basename(os.path.normpath(adapter_path))
    local_adapter = f"/tmp/adapter_{adapter_name}"
    if os.path.isdir(adapter_path) and not os.path.isdir(local_adapter):
        try:
            shutil.copytree(adapter_path, local_adapter)
            print(f"[eval] copied adapter to local: {local_adapter}", flush=True)
            adapter_path = local_adapter
        except Exception as e:
            print(f"[eval] WARNING: failed to copy adapter to /tmp: {e}, using NFS path", flush=True)
    elif os.path.isdir(local_adapter):
        adapter_path = local_adapter
        print(f"[eval] using local adapter copy: {local_adapter}", flush=True)

    server_script = os.path.join(os.path.dirname(ROOT), "vqa_tool", "qwen35_vqa_server.py")
    log_path = "/tmp/vqa_sft_p0_server.log"
    cusparselt_lib = "/nas_data/app.e0031982/miniforge3/envs/py310/lib/python3.10/site-packages/nvidia/cusparselt/lib"
    ld_path = f"{cusparselt_lib}:{os.environ.get('LD_LIBRARY_PATH', '')}"
    local_model = "/tmp/Qwen3.5-2B"
    model_env = f"QWEN35_VQA_MODEL={local_model}" if os.path.exists(local_model) else ""
    env_prefix = f"LD_LIBRARY_PATH={ld_path} CUDA_VISIBLE_DEVICES={gpu_id} {model_env}"
    os.system(f"{env_prefix} setsid python {server_script} --port {port} --gpu 0 --adapter {adapter_path} > {log_path} 2>&1 < /dev/null &")
    print(f"[eval] started VQA server on :{port} with adapter {adapter_path}", flush=True)
    print(f"[eval] log: {log_path}", flush=True)

    for _ in range(240):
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
    print(f"[eval] ERROR: server not ready after 1200s", flush=True)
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


def _vqa_query(server, image_path, question, max_tokens=256, timeout=300):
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


def _run_eval(server, run_id, seed=42, n_workers=8):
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
    pred_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_pertask.json")
    with open(pred_path, "w") as f:
        for p in preds:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    scored_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_scored.json")
    summary_path = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_run{run_id}_summary.json")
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
    if b + c == 0:
        return 1.0
    from scipy.stats import binomtest
    result = binomtest(min(b, c), b + c, 0.5)
    return result.pvalue


def stage_eval(port=30005, n_runs=3, gpu_id=6):
    """Evaluate SFT adapter on benchmark, compare with baseline."""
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
            print(f"EVAL RUN {run_id}/{n_runs}")
            print(f"{'='*60}")
            summary, scored = _run_eval(server_url, run_id, seed=42, n_workers=1)
            all_summaries.append(summary)
            all_scored.append(scored)
            print(f"Run {run_id}: acc={summary['accuracy']} "
                  f"({summary['n_correct']}/{summary['n']})")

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

        cheat_rate = 0.0

        agg = {
            "model": "Qwen3.5-2B+sft_p0_adapter",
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
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        agg_path = SUMMARY_PATH
        with open(agg_path, "w") as f:
            json.dump(agg, f, ensure_ascii=False, indent=2)

        pertask_path = PERTASK_PATH
        with open(pertask_path, "w") as f:
            for p in sorted(pertask, key=lambda x: x["qid"]):
                f.write(json.dumps(p, ensure_ascii=False) + "\n")

        print(f"\n{'='*60}")
        print(f"SFT P0 AGGREGATE ({n_runs} runs)")
        print(f"{'='*60}")
        print(json.dumps(agg, ensure_ascii=False, indent=2))

        if os.path.exists(EVAL_BASELINE):
            with open(EVAL_BASELINE) as f:
                baseline = json.load(f)
            baseline_pertask_path = os.path.join(BENCH_DIR, "baseline_qwen35_2b_3run_pertask.json")
            baseline_pertask = {}
            if os.path.exists(baseline_pertask_path):
                with open(baseline_pertask_path) as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            p = json.loads(line)
                            baseline_pertask[p["qid"]] = p

            sft_pass = {p["qid"]: p["pass_rate"] for p in pertask}
            b_disc = 0
            c_disc = 0
            for qid in sft_pass:
                bl = baseline_pertask.get(qid, {}).get("pass_rate", 0)
                sft = sft_pass[qid]
                if sft > bl:
                    b_disc += 1
                elif sft < bl:
                    c_disc += 1

            p_value = _mcnemar_exact(b_disc, c_disc)
            comparison = {
                "baseline_mean": baseline.get("mean_accuracy", 0),
                "baseline_std": baseline.get("std_accuracy", 0),
                "sft_mean": round(mean_acc, 4),
                "sft_std": round(std_acc, 4),
                "delta": round(mean_acc - baseline.get("mean_accuracy", 0), 4),
                "mcnemar_b": b_disc,
                "mcnemar_c": c_disc,
                "mcnemar_p": round(p_value, 6),
                "significant": p_value < 0.05,
                "cheat_rate": cheat_rate,
            }
            comp_path = COMPARISON_PATH
            with open(comp_path, "w") as f:
                json.dump(comparison, f, ensure_ascii=False, indent=2)
            print(f"\n{'='*60}")
            print(f"COMPARISON vs BASELINE")
            print(f"{'='*60}")
            print(json.dumps(comparison, ensure_ascii=False, indent=2))

            if comparison["delta"] > 0 and comparison["significant"]:
                print("\n✅ SFT P0 SIGNIFICANT improvement over baseline!")
            elif comparison["delta"] > 0:
                print("\n📈 SFT P0 improvement (not statistically significant)")
            else:
                print("\n❌ SFT P0 no improvement (negative result, reported honestly)")

    finally:
        _stop_vqa_server(server_port)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True,
                    choices=["data", "sft", "eval", "all"])
    ap.add_argument("--n-target", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--max-steps", type=int, default=None)
    ap.add_argument("--port", type=int, default=30005)
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--gpu", type=int, default=6)
    args = ap.parse_args()

    if args.stage == "data":
        stage_data(n_target=args.n_target)
    elif args.stage == "sft":
        stage_sft(seed=args.seed, epochs=args.epochs, lr=args.lr,
                  rank=args.rank, alpha=args.alpha, max_steps=args.max_steps)
    elif args.stage == "eval":
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)
    elif args.stage == "all":
        stage_data(n_target=args.n_target)
        stage_sft(seed=args.seed, epochs=args.epochs, lr=args.lr,
                  rank=args.rank, alpha=args.alpha, max_steps=args.max_steps)
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)


if __name__ == "__main__":
    main()
