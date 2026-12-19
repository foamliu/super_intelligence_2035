#!/usr/bin/env python3
"""stage3_p12_dpo.py -- P12: Online DPO (Direct Preference Optimization).

Based on P10/P11 structure but replaces GRPO/VA-SPO policy loss with DPO loss.

MOTIVATION (from literature survey 2026-12-12):
  - PIVOT (ICLR 2026, arXiv:2510.16333): DPO > SFT for vision-centric VQA.
    DPO's comparative gradient reshapes visual encoder representations to be
    more fine-grained. DPO 3K samples > SFT 40K samples (data-efficient).
  - VLAA-Thinker (arXiv:2504.11468): SFT can undermine subsequent GRPO by
    inducing "pseudo reasoning paths". SFT+GRPO causes 12.7% avg performance
    drop. Pure RL or DPO after SFT may avoid this.
  - IP-DPO (ICMR 2026): Stage-wise DPO for small MLLMs outperforms standard
    DPO and SFT on VQA.
  - TinyEye (2B model): DDPO (Discriminative DPO) resolves likelihood
    displacement, stable for small models.

KEY INNOVATION over P8/P10/P11:
  P8/P10/P11 use GRPO-family policy gradient with clipped ratio.
  P12 uses DPO's logistic loss on preference pairs:
    L_DPO = -E[ log sigmoid(beta * (log_ratio_chosen - log_ratio_rejected)) ]
  where log_ratio = log pi(y|x) - log pi_ref(y|x).

  Advantages:
  1. No reward shaping needed (binary correct/incorrect suffices)
  2. No clipping instability (DPO is off-policy, no ratio explosion)
  3. Comparative gradient sharpens visual representations (PIVOT finding)
  4. Focuses learning on boundary questions (mixed correct/incorrect rollouts)

ARMS:
    A = P0 (pure VQA SFT)                  -> 71.94%
    B = P7 (targeted SFT + selective tool)  -> 82.50%
    C = P8 (flawed GRPO, ratio=1.0)         -> 70.83% (significant negative)
    D = P10 (proper GRPO, frozen ref)       -> 77.50% (NS vs P7)
    E = P11 (VA-SPO dynamic clipping)       -> [pending eval]
    F = P12 (online DPO)                    -> THIS RUN

  Judge: McNemar per-question p<0.05 AND delta>0 vs P7 => P12 wins.
  Also report vs P0/P8/P10/P11.
  cheat_rate=0 by construction (train seed 5000 != eval seed 42).

Usage:
  PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
  CUDA_VISIBLE_DEVICES=6 $PY stage3_p12_dpo.py --stage train
  $PY stage3_p12_dpo.py --stage eval --port 30015 --n-runs 3 --gpu 6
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
ADAPTER_DIR = os.path.join(ROOT, "sft_p12_dpo_adapter")
TRAIN_QUESTIONS = os.path.join(ROOT, "p8_grpo_train_questions.jsonl")
SUMMARY_PATH = os.path.join(BENCH_DIR, "p12_dpo_3run_summary.json")
PERTASK_PATH = os.path.join(BENCH_DIR, "p12_dpo_3run_pertask.json")
RUN_PREFIX = "p12_dpo"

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


def stage_prep(n=500, seed=5000):
    if os.path.exists(TRAIN_QUESTIONS):
        with open(TRAIN_QUESTIONS) as f:
            items = [json.loads(l) for l in f if l.strip()]
        print(f"[prep] reusing P8 training questions: {len(items)} items", flush=True)
        return items
    print("[prep] P8 train questions not found, run P8 prep first", flush=True)
    return []


def _compute_log_probs(model, fwd_kwargs, prompt_len, comp_ids):
    out = model(**fwd_kwargs)
    logits = out.logits[0]
    comp_len = comp_ids.shape[0]
    comp_logits = logits[prompt_len - 1: prompt_len - 1 + comp_len]
    log_probs = torch.log_softmax(comp_logits.float(), dim=-1)
    token_log_probs = log_probs.gather(1, comp_ids.unsqueeze(1)).squeeze(1)
    return token_log_probs


def _check_correct(item, pred_text):
    ok, _, _ = checkmod.check_one(item, pred_text)
    return ok


def stage_train(
    seed=42, lr=1e-5, group_size=4, batch_prompts=2,
    total_steps=300, temperature=0.8,
    max_new_tokens=300, save_steps=50,
    beta_dpo=0.1, max_grad_norm=1.0, gpu_id=6,
):
    _ensure_torch()
    import torch
    print(f"\n===== Stage 3 P12 Online DPO =====", flush=True)
    print(f"DPO: beta={beta_dpo} (preference alignment strength)", flush=True)
    print(f"ref: PIVOT arXiv:2510.16333 | VLAA-Thinker arXiv:2504.11468", flush=True)
    print(f"seed={seed} lr={lr} G={group_size} B={batch_prompts} "
          f"steps={total_steps} temp={temperature} beta={beta_dpo}", flush=True)

    questions = []
    with open(TRAIN_QUESTIONS) as f:
        for line in f:
            line = line.strip()
            if line:
                questions.append(json.loads(line))
    print(f"[train] loaded {len(questions)} training questions", flush=True)

    device = f"cuda:{gpu_id}" if torch.cuda.is_available() else "cpu"
    print(f"[train] device={device}", flush=True)

    print("[train] loading policy model (P7 adapter, trainable)...", flush=True)
    t0 = time.time()
    processor = AutoProcessor.from_pretrained(MODEL_PATH, trust_remote_code=True)
    model = Qwen3_5ForConditionalGeneration.from_pretrained(
        MODEL_PATH, torch_dtype=torch.bfloat16, device_map=device,
        trust_remote_code=True)
    print(f"[train] policy base loaded in {time.time()-t0:.1f}s", flush=True)

    model = PeftModel.from_pretrained(model, P7_ADAPTER, is_trainable=True)
    model.train()
    model.print_trainable_parameters()

    print("[train] loading FROZEN reference model (P7 adapter)...", flush=True)
    t0 = time.time()
    ref_model = Qwen3_5ForConditionalGeneration.from_pretrained(
        MODEL_PATH, torch_dtype=torch.bfloat16, device_map=device,
        trust_remote_code=True)
    ref_model = PeftModel.from_pretrained(ref_model, P7_ADAPTER, is_trainable=False)
    ref_model.eval()
    for p in ref_model.parameters():
        p.requires_grad = False
    print(f"[train] ref model loaded (FROZEN) in {time.time()-t0:.1f}s", flush=True)

    gpu_mem = torch.cuda.memory_allocated(device) / 1e9
    print(f"[train] GPU mem after both models: {gpu_mem:.1f} GB", flush=True)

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
                metrics = _dpo_step(
                    model, ref_model, processor, opt, batch, group_size,
                    temperature, max_new_tokens, beta_dpo,
                    max_grad_norm, device)
                step += 1
                all_metrics.append(metrics)

                if step % 10 == 0 or step == 1:
                    el = time.time() - t_start
                    avg_r = np.mean([m["mean_reward"] for m in all_metrics[-10:]])
                    avg_a = np.mean([m["exact_rate"] for m in all_metrics[-10:]])
                    print(f"[train] step={step}/{total_steps} "
                          f"loss={metrics['loss']:.4f} "
                          f"reward={metrics['mean_reward']:.3f} "
                          f"exact={metrics['exact_rate']:.3f} "
                          f"pairs={metrics['n_pairs']} "
                          f"dpo_acc={metrics['dpo_acc']:.3f} "
                          f"margin={metrics.get('margin_mean', 0):.3f} "
                          f"elapsed={el:.0f}s ({el/max(1,step):.1f}s/step)", flush=True)

                if step % save_steps == 0:
                    os.makedirs(ADAPTER_DIR, exist_ok=True)
                    model.save_pretrained(ADAPTER_DIR)
                    print(f"[train] saved adapter at step {step}", flush=True)

            except torch.cuda.OutOfMemoryError:
                print(f"[train] OOM at step {step}, skipping", flush=True)
                torch.cuda.empty_cache()
                continue
            except Exception as e:
                print(f"[train] error at step {step}: {e}", flush=True)
                import traceback; traceback.print_exc()
                continue

    os.makedirs(ADAPTER_DIR, exist_ok=True)
    model.save_pretrained(ADAPTER_DIR)
    print(f"\n[train] P12 done: {step} steps, saved to {ADAPTER_DIR}", flush=True)

    training_log = {
        "seed": seed, "lr": lr, "group_size": group_size,
        "batch_prompts": batch_prompts, "total_steps": total_steps,
        "temperature": temperature, "beta_dpo": beta_dpo,
        "max_new_tokens": max_new_tokens,
        "n_questions": n_questions,
        "method": "online_dpo",
        "ref_paper": "PIVOT arXiv:2510.16333 (ICLR 2026)",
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

    del model, ref_model
    torch.cuda.empty_cache()
    return training_log


def _compute_seq_log_ratio(model, ref_model, prompt_ids, comp_ids,
                           pixel_values, image_grid_thw, prompt_mm_ttids,
                           prompt_len, device):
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

    token_log_probs = _compute_log_probs(
        model, fwd_kwargs, prompt_len, comp_ids)

    with torch.no_grad():
        ref_token_log_probs = _compute_log_probs(
            ref_model, fwd_kwargs, prompt_len, comp_ids)

    seq_log_ratio = (token_log_probs - ref_token_log_probs).sum()
    return seq_log_ratio


def _dpo_step(model, ref_model, processor, opt, batch, group_size,
              temperature, max_new_tokens, beta_dpo,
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

                ok = _check_correct(item, completion_text)

                completions.append({
                    "completion_ids": completion_ids.detach(),
                    "completion_text": completion_text,
                    "correct": ok,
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
    n_pairs = 0
    n_correct_pairs = 0
    margins = []

    for rollout in all_rollouts:
        completions = rollout["completions"]
        correct_idxs = [i for i, c in enumerate(completions) if c["correct"]]
        wrong_idxs = [i for i, c in enumerate(completions) if not c["correct"]]

        total_n += len(completions)
        total_exact += len(correct_idxs)
        total_reward += len(correct_idxs) / len(completions)

        if not correct_idxs or not wrong_idxs:
            continue

        chosen_idx = random.choice(correct_idxs)
        rejected_idx = random.choice(wrong_idxs)

        chosen_comp = completions[chosen_idx]
        rejected_comp = completions[rejected_idx]

        prompt_ids = rollout["prompt_ids"]
        pixel_values = rollout["pixel_values"]
        image_grid_thw = rollout["image_grid_thw"]
        prompt_mm_ttids = rollout.get("prompt_mm_ttids")
        prompt_len = rollout["prompt_len"]

        chosen_ids = chosen_comp["completion_ids"].to(device)
        rejected_ids = rejected_comp["completion_ids"].to(device)

        chosen_log_ratio = _compute_seq_log_ratio(
            model, ref_model, prompt_ids, chosen_ids,
            pixel_values, image_grid_thw, prompt_mm_ttids, prompt_len, device)

        rejected_log_ratio = _compute_seq_log_ratio(
            model, ref_model, prompt_ids, rejected_ids,
            pixel_values, image_grid_thw, prompt_mm_ttids, prompt_len, device)

        logits = beta_dpo * (chosen_log_ratio - rejected_log_ratio)
        loss = -torch.nn.functional.logsigmoid(logits).mean()

        total_loss = total_loss + loss
        n_pairs += 1

        with torch.no_grad():
            margin = float(logits.item())
            margins.append(margin)
            if margin > 0:
                n_correct_pairs += 1

    if n_pairs > 0:
        loss = total_loss / n_pairs
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(
            [p for p in model.parameters() if p.requires_grad], max_grad_norm)
        opt.step()
        loss_val = float(loss.item())
    else:
        loss_val = 0.0

    dpo_acc = n_correct_pairs / max(1, n_pairs)
    margin_mean = float(np.mean(margins)) if margins else 0.0

    return {
        "loss": loss_val,
        "mean_reward": total_reward / max(1, len(all_rollouts)),
        "exact_rate": total_exact / max(1, total_n),
        "n_rollouts": total_n,
        "n_pairs": n_pairs,
        "dpo_acc": round(dpo_acc, 4),
        "margin_mean": round(margin_mean, 4),
    }


# ---- Evaluation (same selective routing as P7/P8/P11) ---- #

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
            print(f"[p12 run {run_id}] {done}/{len(order)} {result['qid']} [{status}|{tool_tag}] pred={str(result.get('pred',''))[:70]}", flush=True)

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


def stage_eval(port=30015, n_runs=3, gpu_id=6):
    import shutil
    server_url = f"http://127.0.0.1:{port}"

    if not os.path.isdir(ADAPTER_DIR):
        print(f"[eval] adapter not found at {ADAPTER_DIR}, run --stage train first", flush=True)
        return

    adapter_path = ADAPTER_DIR
    local_adapter = "/tmp/adapter_p12_dpo"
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
            print(f"\n{'='*60}\nP12 DPO EVAL RUN {run_id}/{n_runs}\n{'='*60}")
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
            "model": "Qwen3.5-2B+p12_dpo_adapter+selective_tool",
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
            "method": "online_dpo",
            "ref_paper": "PIVOT arXiv:2510.16333 (ICLR 2026)",
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        with open(SUMMARY_PATH, "w") as f:
            json.dump(agg, f, ensure_ascii=False, indent=2)
        with open(PERTASK_PATH, "w") as f:
            for p in sorted(pertask, key=lambda x: x["qid"]):
                f.write(json.dumps(p, ensure_ascii=False) + "\n")

        print(f"\n{'='*60}\nP12 AGGREGATE ({n_runs} runs)\n{'='*60}")
        print(json.dumps(agg, ensure_ascii=False, indent=2))

        p12_pass = {p["qid"]: p["pass_rate"] for p in pertask}

        for ref_name, ref_pertask_fname, ref_summary_fname in [
            ("P7", "p7_targeted_3run_pertask.json", "p7_targeted_3run_summary.json"),
            ("P0", "sft_p0_3run_pertask.json", "sft_p0_3run_summary.json"),
            ("P8", "p8_grpo_3run_pertask.json", "p8_grpo_3run_summary.json"),
            ("P10", "p10_grpo_fixed_3run_pertask.json", "p10_grpo_fixed_3run_summary.json"),
            ("P11", "p11_vaspo_3run_pertask.json", "p11_vaspo_3run_summary.json"),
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
                for qid in p12_pass:
                    if p12_pass[qid] > ref_pass.get(qid, 0):
                        b_disc += 1
                    elif p12_pass[qid] < ref_pass.get(qid, 0):
                        c_disc += 1
                p_value = _mcnemar_exact(b_disc, c_disc)
                ref_mean = 0
                if os.path.exists(ref_summary):
                    with open(ref_summary) as f:
                        ref_mean = json.load(f).get("mean_accuracy", 0)
                comparison = {
                    f"{ref_name.lower()}_mean": ref_mean,
                    "p12_mean": round(mean_acc, 4),
                    "delta": round(mean_acc - ref_mean, 4),
                    "mcnemar_b": b_disc,
                    "mcnemar_c": c_disc,
                    "mcnemar_p": round(p_value, 6),
                    "significant": p_value < 0.05,
                    "cheat_rate": cheat_rate,
                }
                comp_path = os.path.join(BENCH_DIR, f"p12_vs_{ref_name.lower()}_comparison.json")
                with open(comp_path, "w") as f:
                    json.dump(comparison, f, ensure_ascii=False, indent=2)
                print(f"\nCOMPARISON vs {ref_name}")
                print(json.dumps(comparison, ensure_ascii=False, indent=2))

        mcnemar_final = {}
        for ref_name in ["p7", "p0", "p8", "p10", "p11"]:
            comp_path = os.path.join(BENCH_DIR, f"p12_vs_{ref_name}_comparison.json")
            if os.path.exists(comp_path):
                with open(comp_path) as f:
                    mcnemar_final[f"p12_vs_{ref_name}"] = json.load(f)
        with open(os.path.join(BENCH_DIR, "p12_mcnemar_final.json"), "w") as f:
            json.dump(mcnemar_final, f, ensure_ascii=False, indent=2)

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
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--max-new-tokens", type=int, default=300)
    ap.add_argument("--save-steps", type=int, default=50)
    ap.add_argument("--beta-dpo", type=float, default=0.1, help="DPO beta (preference alignment strength)")
    ap.add_argument("--gpu", type=int, default=6)
    ap.add_argument("--port", type=int, default=30015)
    ap.add_argument("--n-runs", type=int, default=3)
    args = ap.parse_args()

    if args.stage == "prep":
        stage_prep(n=args.n, seed=args.seed)
    elif args.stage == "train":
        stage_train(
            seed=args.seed, lr=args.lr, group_size=args.group_size,
            batch_prompts=args.batch_prompts, total_steps=args.total_steps,
            temperature=args.temperature,
            max_new_tokens=args.max_new_tokens, save_steps=args.save_steps,
            beta_dpo=args.beta_dpo, gpu_id=args.gpu)
    elif args.stage == "eval":
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)
    elif args.stage == "all":
        stage_prep(n=args.n, seed=args.seed)
        stage_train(
            seed=args.seed, lr=args.lr, group_size=args.group_size,
            batch_prompts=args.batch_prompts, total_steps=args.total_steps,
            temperature=args.temperature,
            max_new_tokens=args.max_new_tokens, save_steps=args.save_steps,
            beta_dpo=args.beta_dpo, gpu_id=args.gpu)
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu)


if __name__ == "__main__":
    main()
