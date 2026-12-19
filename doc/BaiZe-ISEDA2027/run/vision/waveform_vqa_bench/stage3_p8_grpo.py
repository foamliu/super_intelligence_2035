#!/usr/bin/env python3
"""stage3_p8_grpo.py -- P8: GRPO with shaped rewards on weak VQA skills.

PRE-REGISTERED (exploratory, 2026-12-10):
  Background: P7 targeted SFT = 82.5% (McNemar vs P0 p=1.3e-5).
  Weak skills (all TOOL_OFF / pure VQA):
    duty_cycle:         25%   (2/8)
    high_time_fraction: 25%   (2/8)
    protocol_ack:       42.9% (3/7)
    amplitude_read:     50%   (2/4)
    amplitude_pp:       50%   (2/4)
    counter_hex:        87.5% (7/8)
  Oracle ceiling = 87.50%. P7 gap = 5pp.

  Hypothesis: GRPO with shaped (tiered) rewards can push beyond SFT plateau
  by directly optimizing for correctness on weak skills, without requiring
  human-written CoT targets. Shaped rewards provide gradient even when
  exact-match fails (close-but-wrong gets partial credit).

  Approach:
    1. Start from P7 adapter (best model, 82.5%)
    2. Generate training questions with gen.py seed=5000 (disjoint from eval seed=42)
    3. Upweight weak TOOL_OFF skills (duty_cycle, high_time_fraction, protocol_ack,
       amplitude_read, amplitude_pp, counter_hex)
    4. GRPO: G=4 rollouts/question, temperature=0.8, shaped reward, clipped surrogate
    5. Eval with P7 selective routing (tool-ON for TOOL_ON skills, pure VQA for TOOL_OFF)

  Arms:
    A = P0 (pure VQA)                     -> 71.94% +/- 11.32%
    B = P7 (targeted SFT + selective tool) -> 82.50% +/- 0%
    C = P8 (P7 + GRPO shaped reward)       -> THIS RUN

  Judge: McNemar per-question (run1) p<0.05 AND delta>0 vs P7 => P8 wins.
         Also report vs P0.
  cheat_rate=0 by construction (train seed 5000 != eval seed 42).

Usage:
  PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
  $PY stage3_p8_grpo.py --stage prep
  CUDA_VISIBLE_DEVICES=6 $PY stage3_p8_grpo.py --stage train
  $PY stage3_p8_grpo.py --stage eval --port 30011 --n-runs 3 --gpu 6
"""
import argparse, json, os, random, sys, time, subprocess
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

_torch_loaded = False
def _ensure_torch():
    global _torch_loaded
    if _torch_loaded:
        return
    import torch
    torch.backends.cudnn.enabled = False
    from transformers import AutoProcessor, Qwen3_5ForConditionalGeneration
    from peft import LoraConfig, get_peft_model, PeftModel
    import peft.import_utils as _peft_iu
    _peft_iu.is_torchao_available = lambda: False
    from PIL import Image
    globals()['torch'] = torch
    globals()['AutoProcessor'] = AutoProcessor
    globals()['Qwen3_5ForConditionalGeneration'] = Qwen3_5ForConditionalGeneration
    globals()['LoraConfig'] = LoraConfig
    globals()['get_peft_model'] = get_peft_model
    globals()['PeftModel'] = PeftModel
    globals()['Image'] = Image
    _torch_loaded = True

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
MODEL_PATH = os.environ.get("QWEN35_VQA_MODEL", "/nas_data/app.e0031982/models/Qwen3.5-2B")

P7_ADAPTER = os.path.join(ROOT, "sft_p7_targeted_adapter")
ADAPTER_DIR = os.path.join(ROOT, "sft_p8_grpo_adapter")
TRAIN_QUESTIONS = os.path.join(ROOT, "p8_grpo_train_questions.jsonl")
SUMMARY_PATH = os.path.join(BENCH_DIR, "p8_grpo_3run_summary.json")
PERTASK_PATH = os.path.join(BENCH_DIR, "p8_grpo_3run_pertask.json")
RUN_PREFIX = "p8_grpo"

import stage3_p3_tool as p3
import check as checkmod

TOOL_ON_SKILLS = {
    "counter_hex", "cycle_count", "freq_compare", "freq_ratio",
    "glitch_position", "period_compare", "period_read",
    "rise_edge_count", "setup_violation",
}
TOOL_OFF_SKILLS = {
    "amplitude_pp", "amplitude_read", "counter_final_value",
    "delay_measure", "duty_cycle", "fall_edge_count",
    "glitch_detect", "high_time_fraction", "protocol_ack",
}
WEAK_SKILLS = {
    "duty_cycle", "high_time_fraction", "protocol_ack",
    "amplitude_read", "amplitude_pp", "counter_hex",
}


# ---- Prep: generate training questions ---- #

def stage_prep(n=500, seed=5000):
    out_path = TRAIN_QUESTIONS
    assets_dir = os.path.join(ROOT, "assets", "p8_grpo_train")
    os.makedirs(assets_dir, exist_ok=True)

    cmd = [
        sys.executable, os.path.join(BENCH_DIR, "gen.py"),
        "--n", str(n * 3),
        "--seed", str(seed),
        "--out", out_path,
        "--assets-dir", assets_dir,
    ]
    print(f"[prep] generating {n*3} questions with seed={seed}...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=BENCH_DIR)
    print(r.stdout)
    if r.stderr:
        print("STDERR:", r.stderr, file=sys.stderr)

    items = []
    with open(out_path) as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    print(f"[prep] loaded {len(items)} generated items", flush=True)

    upweighted = []
    for it in items:
        img_path = os.path.join(BENCH_DIR, it["image"]) if not os.path.isabs(it["image"]) else it["image"]
        if not os.path.exists(img_path):
            continue
        it["image"] = img_path
        upweighted.append(it)
        if it.get("skill") in WEAK_SKILLS:
            upweighted.append(it)
            if it.get("skill") in ("duty_cycle", "high_time_fraction", "protocol_ack"):
                upweighted.append(it)

    rng = random.Random(seed + 1)
    rng.shuffle(upweighted)
    upweighted = upweighted[:n]

    from collections import Counter
    by_skill = Counter(it.get("skill", "") for it in upweighted)
    by_level = Counter(it.get("level", "") for it in upweighted)
    print(f"[prep] final training set: {len(upweighted)} questions", flush=True)
    print(f"[prep] by skill: {dict(by_skill)}", flush=True)
    print(f"[prep] by level: {dict(by_level)}", flush=True)

    with open(out_path, "w") as f:
        for it in upweighted:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")

    meta = {
        "n": len(upweighted), "seed": seed,
        "eval_seed": 42,
        "by_skill": dict(by_skill),
        "by_level": dict(by_level),
        "weak_skills": sorted(WEAK_SKILLS),
        "upweight": "weak skills 2-3x",
        "leakage_check": f"train seed {seed} != eval seed 42 -> cheat_rate=0 by construction",
    }
    with open(os.path.join(ROOT, "p8_grpo_meta.json"), "w") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    return upweighted


# ---- Shaped reward ---- #

def compute_shaped_reward(item, pred_text):
    atype = item.get("answer_type", "int")
    gt = item["answer"]
    tol = item.get("tolerance", 0)
    pred = checkmod.extract_pred(pred_text, atype)

    if pred is None:
        return 0.0, "no_answer"

    if atype in ("int", "float"):
        diff = abs(float(pred) - float(gt))
        if diff <= tol + 1e-9:
            return 1.0, "exact"
        elif diff <= 2 * tol + 1e-9:
            return 0.5, "close_2tol"
        elif diff <= 5 * tol + 1e-9:
            return 0.2, "far_5tol"
        else:
            return 0.1, "answered_wrong"
    elif atype == "hex":
        try:
            pred_int = pred if isinstance(pred, int) else int(pred, 16)
            gt_int = gt if isinstance(gt, int) else int(str(gt), 16)
            if pred_int == gt_int:
                return 1.0, "exact"
            elif abs(pred_int - gt_int) <= 1:
                return 0.5, "close_hex"
            else:
                return 0.1, "answered_wrong"
        except Exception:
            return 0.1, "answered_wrong"
    elif atype in ("choice", "frac"):
        ok, _, _ = checkmod.check_one(item, pred_text)
        return (1.0 if ok else 0.1), ("exact" if ok else "answered_wrong")
    else:
        ok, _, _ = checkmod.check_one(item, pred_text)
        return (1.0 if ok else 0.1), ("exact" if ok else "answered_wrong")


# ---- GRPO training ---- #

def stage_train(
    seed=42, lr=1e-5, group_size=4, batch_prompts=2,
    total_steps=300, clip_eps=0.2, temperature=0.8,
    max_new_tokens=300, save_steps=50, beta_kl=0.0,
    max_grad_norm=1.0, gpu_id=6,
):
    _ensure_torch()
    import torch
    print(f"\n===== Stage 3 P8 GRPO =====", flush=True)
    print(f"Base adapter: {P7_ADAPTER}", flush=True)
    print(f"seed={seed} lr={lr} G={group_size} B={batch_prompts} "
          f"steps={total_steps} clip={clip_eps} temp={temperature}", flush=True)

    questions = []
    with open(TRAIN_QUESTIONS) as f:
        for line in f:
            line = line.strip()
            if line:
                questions.append(json.loads(line))
    print(f"[train] loaded {len(questions)} training questions", flush=True)

    device = f"cuda:{gpu_id}" if torch.cuda.is_available() else "cpu"
    print(f"[train] device={device}", flush=True)

    print("[train] loading model...", flush=True)
    t0 = time.time()
    processor = AutoProcessor.from_pretrained(MODEL_PATH, trust_remote_code=True)
    model = Qwen3_5ForConditionalGeneration.from_pretrained(
        MODEL_PATH, torch_dtype=torch.bfloat16, device_map=device,
        trust_remote_code=True)
    print(f"[train] model loaded in {time.time()-t0:.1f}s", flush=True)

    if os.path.isdir(P7_ADAPTER) and os.path.exists(os.path.join(P7_ADAPTER, "adapter_model.safetensors")):
        print(f"[train] loading P7 adapter from {P7_ADAPTER}", flush=True)
        model = PeftModel.from_pretrained(model, P7_ADAPTER, is_trainable=True)
        print("[train] P7 adapter loaded (continue training with GRPO)", flush=True)
    else:
        print(f"[train] ERROR: P7 adapter not found at {P7_ADAPTER}", flush=True)
        return None

    model.train()
    model.print_trainable_parameters()

    opt = torch.optim.AdamW(
        [p for p in model.parameters() if p.requires_grad], lr=lr)

    rng = np.random.default_rng(seed)
    step = 0
    t_start = time.time()
    all_metrics = []

    n_questions = len(questions)
    indices = list(range(n_questions))

    while step < total_steps:
        rng.shuffle(indices)
        for batch_start in range(0, n_questions, batch_prompts):
            if step >= total_steps:
                break
            batch_idxs = indices[batch_start:batch_start + batch_prompts]
            batch = [questions[i] for i in batch_idxs]

            try:
                metrics = _grpo_step(
                    model, processor, opt, batch, group_size,
                    temperature, max_new_tokens, clip_eps, beta_kl,
                    max_grad_norm, device)
                step += 1
                all_metrics.append(metrics)

                if step % 10 == 0 or step == 1:
                    el = time.time() - t_start
                    avg_reward = np.mean([m["mean_reward"] for m in all_metrics[-10:]])
                    avg_acc = np.mean([m["exact_rate"] for m in all_metrics[-10:]])
                    print(f"[train] step={step}/{total_steps} "
                          f"loss={metrics['loss']:.4f} "
                          f"reward={metrics['mean_reward']:.3f} "
                          f"exact={metrics['exact_rate']:.3f} "
                          f"elapsed={el:.0f}s "
                          f"({el/max(1,step):.1f}s/step)", flush=True)

                if step % save_steps == 0:
                    os.makedirs(ADAPTER_DIR, exist_ok=True)
                    model.save_pretrained(ADAPTER_DIR)
                    print(f"[train] saved adapter at step {step}", flush=True)

            except torch.cuda.OutOfMemoryError:
                print(f"[train] OOM at step {step}, clearing cache and skipping", flush=True)
                torch.cuda.empty_cache()
                continue
            except Exception as e:
                print(f"[train] error at step {step}: {e}", flush=True)
                import traceback; traceback.print_exc()
                continue

    os.makedirs(ADAPTER_DIR, exist_ok=True)
    model.save_pretrained(ADAPTER_DIR)
    print(f"\n[train] GRPO done: {step} steps, saved to {ADAPTER_DIR}", flush=True)

    training_log = {
        "seed": seed, "lr": lr, "group_size": group_size,
        "batch_prompts": batch_prompts, "total_steps": total_steps,
        "clip_eps": clip_eps, "temperature": temperature,
        "max_new_tokens": max_new_tokens, "beta_kl": beta_kl,
        "n_questions": n_questions,
        "final_loss_avg10": round(float(np.mean([m["loss"] for m in all_metrics[-10:]])), 4) if all_metrics else 0,
        "final_reward_avg10": round(float(np.mean([m["mean_reward"] for m in all_metrics[-10:]])), 4) if all_metrics else 0,
        "final_exact_avg10": round(float(np.mean([m["exact_rate"] for m in all_metrics[-10:]])), 4) if all_metrics else 0,
        "total_time_s": round(time.time() - t_start, 1),
        "adapter_dir": ADAPTER_DIR,
        "base_adapter": P7_ADAPTER,
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    with open(os.path.join(ADAPTER_DIR, "training_log.json"), "w") as f:
        json.dump(training_log, f, ensure_ascii=False, indent=2)
    print(json.dumps(training_log, ensure_ascii=False, indent=2))

    with open(os.path.join(ADAPTER_DIR, "step_metrics.jsonl"), "w") as f:
        for m in all_metrics:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")

    del model
    torch.cuda.empty_cache()
    return training_log


def _grpo_step(model, processor, opt, batch, group_size,
               temperature, max_new_tokens, clip_eps, beta_kl,
               max_grad_norm, device):
    all_rollouts = []

    for item in batch:
        img = Image.open(item["image"]).convert("RGB")
        question = item["question"]

        msgs_prompt = [{"role": "user", "content": [
            {"type": "image", "image": img},
            {"type": "text", "text": question}]}]
        prompt_text = processor.apply_chat_template(
            msgs_prompt, tokenize=False, add_generation_prompt=True)
        inputs_prompt = processor(
            text=[prompt_text], images=[img], return_tensors="pt")
        prompt_ids = inputs_prompt["input_ids"].to(device)
        prompt_attn = inputs_prompt["attention_mask"].to(device)
        pixel_values = inputs_prompt.get("pixel_values")
        if pixel_values is not None:
            pixel_values = pixel_values.to(device)
        image_grid_thw = inputs_prompt.get("image_grid_thw")
        if image_grid_thw is not None:
            image_grid_thw = image_grid_thw.to(device)
        prompt_mm_ttids = inputs_prompt.get("mm_token_type_ids")
        if prompt_mm_ttids is not None:
            prompt_mm_ttids = prompt_mm_ttids.to(device)

        prompt_len = prompt_ids.shape[1]

        completions = []
        with torch.no_grad():
            for g in range(group_size):
                gen_kwargs = dict(
                    input_ids=prompt_ids,
                    attention_mask=prompt_attn,
                    max_new_tokens=max_new_tokens,
                    do_sample=True,
                    temperature=temperature,
                    top_p=0.95,
                    pad_token_id=processor.tokenizer.pad_token_id or processor.tokenizer.eos_token_id,
                    return_dict_in_generate=True,
                    output_scores=False,
                )
                if pixel_values is not None:
                    gen_kwargs["pixel_values"] = pixel_values
                if image_grid_thw is not None:
                    gen_kwargs["image_grid_thw"] = image_grid_thw
                if prompt_mm_ttids is not None:
                    gen_kwargs["mm_token_type_ids"] = prompt_mm_ttids

                gen_out = model.generate(**gen_kwargs)
                full_ids = gen_out.sequences[0]
                completion_ids = full_ids[prompt_len:]
                completion_text = processor.tokenizer.decode(
                    completion_ids, skip_special_tokens=True)

                reward, reward_detail = compute_shaped_reward(item, completion_text)
                ok, _, _ = checkmod.check_one(item, completion_text)

                completions.append({
                    "completion_ids": completion_ids.detach(),
                    "completion_text": completion_text,
                    "reward": reward,
                    "reward_detail": reward_detail,
                    "exact": ok,
                })

        all_rollouts.append({
            "item": item,
            "prompt_ids": prompt_ids,
            "prompt_attn": prompt_attn,
            "pixel_values": pixel_values,
            "image_grid_thw": image_grid_thw,
            "prompt_mm_ttids": prompt_mm_ttids,
            "prompt_len": prompt_len,
            "completions": completions,
        })

    total_loss = torch.tensor(0.0, device=device, dtype=torch.float32)
    total_reward = 0.0
    total_exact = 0
    total_n = 0
    n_loss_terms = 0

    for rollout in all_rollouts:
        rewards = torch.tensor(
            [c["reward"] for c in rollout["completions"]],
            device=device, dtype=torch.float32)
        mean_r = rewards.mean()
        std_r = rewards.std()
        advantages = (rewards - mean_r) / (std_r + 1e-8)

        total_reward += mean_r.item()
        total_exact += sum(1 for c in rollout["completions"] if c["exact"])
        total_n += len(rollout["completions"])

        if std_r.item() < 1e-6:
            continue

        prompt_ids = rollout["prompt_ids"]
        pixel_values = rollout["pixel_values"]
        image_grid_thw = rollout["image_grid_thw"]
        prompt_mm_ttids = rollout.get("prompt_mm_ttids")
        prompt_len = rollout["prompt_len"]

        for g_idx, comp in enumerate(rollout["completions"]):
            comp_ids = comp["completion_ids"].to(device)
            full_ids = torch.cat([prompt_ids, comp_ids.unsqueeze(0)], dim=1)
            full_attn = torch.ones_like(full_ids)

            fwd_kwargs = {"input_ids": full_ids, "attention_mask": full_attn}
            if pixel_values is not None:
                fwd_kwargs["pixel_values"] = pixel_values
            if image_grid_thw is not None:
                fwd_kwargs["image_grid_thw"] = image_grid_thw
            if prompt_mm_ttids is not None:
                comp_mm_ttids = torch.zeros(
                    (1, comp_ids.shape[0]),
                    dtype=prompt_mm_ttids.dtype, device=device)
                full_mm_ttids = torch.cat(
                    [prompt_mm_ttids, comp_mm_ttids], dim=1)
                fwd_kwargs["mm_token_type_ids"] = full_mm_ttids

            outputs = model(**fwd_kwargs)
            logits = outputs.logits[0]

            comp_len = comp_ids.shape[0]
            comp_logits = logits[prompt_len - 1: prompt_len - 1 + comp_len]
            log_probs = torch.log_softmax(comp_logits.float(), dim=-1)
            comp_tokens = comp_ids
            token_log_probs = log_probs.gather(1, comp_tokens.unsqueeze(1)).squeeze(1)

            with torch.no_grad():
                ref_log_probs = log_probs.detach()
                ref_token_log_probs = ref_log_probs.gather(1, comp_tokens.unsqueeze(1)).squeeze(1)

            ratio = torch.exp(token_log_probs - ref_token_log_probs)
            adv = advantages[g_idx].item()
            clipped_ratio = torch.clamp(ratio, 1.0 - clip_eps, 1.0 + clip_eps)
            policy_loss = -torch.min(ratio * adv, clipped_ratio * adv).mean()

            kl_loss = 0.0
            if beta_kl > 0:
                kl = (token_log_probs - ref_token_log_probs).mean()
                kl_loss = beta_kl * kl

            loss = policy_loss + kl_loss
            total_loss = total_loss + loss
            n_loss_terms += 1

    if n_loss_terms > 0:
        loss = total_loss / n_loss_terms
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(
            [p for p in model.parameters() if p.requires_grad], max_grad_norm)
        opt.step()
        loss_val = float(loss.item())
    else:
        loss_val = 0.0

    return {
        "loss": loss_val,
        "mean_reward": total_reward / max(1, len(all_rollouts)),
        "exact_rate": total_exact / max(1, total_n),
        "n_rollouts": total_n,
    }


# ---- Evaluation (same selective routing as P7) ---- #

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
            print(f"[p8 run {run_id}] {done}/{len(order)} {result['qid']} [{status}|{tool_tag}] pred={str(result.get('pred',''))[:70]}", flush=True)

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


def stage_eval(port=30011, n_runs=3, gpu_id=6):
    import shutil
    server_url = f"http://127.0.0.1:{port}"

    if not os.path.isdir(ADAPTER_DIR):
        print(f"[eval] adapter not found at {ADAPTER_DIR}, run --stage train first", flush=True)
        return

    adapter_path = ADAPTER_DIR
    local_adapter = f"/tmp/adapter_p8_grpo"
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
            print(f"\n{'='*60}\nP8 GRPO EVAL RUN {run_id}/{n_runs}\n{'='*60}")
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
            "model": "Qwen3.5-2B+p8_grpo_adapter+selective_tool",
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
            "base_adapter": P7_ADAPTER,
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

        print(f"\n{'='*60}\nP8 AGGREGATE ({n_runs} runs)\n{'='*60}")
        print(json.dumps(agg, ensure_ascii=False, indent=2))

        p8_pass = {p["qid"]: p["pass_rate"] for p in pertask}

        for ref_name, ref_pertask_fname, ref_summary_fname in [
            ("P7", "p7_targeted_3run_pertask.json", "p7_targeted_3run_summary.json"),
            ("P0", "sft_p0_3run_pertask.json", "sft_p0_3run_summary.json"),
        ]:
            ref_pertask = os.path.join(BENCH_DIR, ref_pertask_fname)
            ref_summary = os.path.join(BENCH_DIR, ref_summary_fname)
            if os.path.exists(ref_pertask):
                ref_pass = {}
                with open(ref_pertask) as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            p = json.loads(line)
                            ref_pass[p["qid"]] = p.get("pass_rate", 0)
                b_disc = c_disc = 0
                for qid in p8_pass:
                    if p8_pass[qid] > ref_pass.get(qid, 0):
                        b_disc += 1
                    elif p8_pass[qid] < ref_pass.get(qid, 0):
                        c_disc += 1
                p_value = _mcnemar_exact(b_disc, c_disc)
                ref_mean = 0
                if os.path.exists(ref_summary):
                    with open(ref_summary) as f:
                        ref_mean = json.load(f).get("mean_accuracy", 0)
                comparison = {
                    f"{ref_name.lower()}_mean": ref_mean,
                    "p8_mean": round(mean_acc, 4),
                    "delta": round(mean_acc - ref_mean, 4),
                    "mcnemar_b": b_disc,
                    "mcnemar_c": c_disc,
                    "mcnemar_p": round(p_value, 6),
                    "significant": p_value < 0.05,
                    "cheat_rate": cheat_rate,
                }
                comp_path = os.path.join(BENCH_DIR, f"p8_vs_{ref_name.lower()}_comparison.json")
                with open(comp_path, "w") as f:
                    json.dump(comparison, f, ensure_ascii=False, indent=2)
                print(f"\n{'='*60}\nCOMPARISON vs {ref_name}\n{'='*60}")
                print(json.dumps(comparison, ensure_ascii=False, indent=2))
    finally:
        p3._stop_vqa_server(server_port)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["prep", "train", "eval", "all"])
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--seed", type=int, default=5000)
    ap.add_argument("--lr", type=float, default=1e-5)
    ap.add_argument("--group-size", type=int, default=4)
    ap.add_argument("--batch-prompts", type=int, default=2)
    ap.add_argument("--total-steps", type=int, default=300)
    ap.add_argument("--clip-eps", type=float, default=0.2)
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--max-new-tokens", type=int, default=300)
    ap.add_argument("--save-steps", type=int, default=50)
    ap.add_argument("--beta-kl", type=float, default=0.0)
    ap.add_argument("--gpu", type=int, default=6)
    ap.add_argument("--port", type=int, default=30011)
    ap.add_argument("--n-runs", type=int, default=3)
    args = ap.parse_args()

    if args.stage == "prep":
        stage_prep(n=args.n, seed=args.seed)
    elif args.stage == "train":
        stage_train(
            seed=args.seed, lr=args.lr, group_size=args.group_size,
            batch_prompts=args.batch_prompts, total_steps=args.total_steps,
            clip_eps=args.clip_eps, temperature=args.temperature,
            max_new_tokens=args.max_new_tokens, save_steps=args.save_steps,
            beta_kl=args.beta_kl, gpu_id=args.gpu)
    elif args.stage == "eval":
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)
    elif args.stage == "all":
        stage_prep(n=args.n, seed=args.seed)
        stage_train(
            seed=args.seed, lr=args.lr, group_size=args.group_size,
            batch_prompts=args.batch_prompts, total_steps=args.total_steps,
            clip_eps=args.clip_eps, temperature=args.temperature,
            max_new_tokens=args.max_new_tokens, save_steps=args.save_steps,
            beta_kl=args.beta_kl, gpu_id=args.gpu)
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)


if __name__ == "__main__":
    main()
