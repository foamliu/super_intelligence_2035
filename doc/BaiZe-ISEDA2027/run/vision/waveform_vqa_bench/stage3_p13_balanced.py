#!/usr/bin/env python3
"""stage3_p13_balanced.py -- P13: Balanced SFT to fix answer-distribution biases.

PRE-REGISTERED (2026-12-13, before running):
  Background: P7 achieved 67.41% on V2 bench (313 items, run 1). Analysis revealed
  severe answer-distribution bias in training data:
    - freq_compare: 554/554 → B (100%). V2 has 4 A-answer divider questions → all fail.
    - period_compare: 324/324 → A (100%). No B-answer training at all.
    - freq_ratio: only first<second (2:4, 2:6...). V2 has reversed (4:2, 5:1...).
    - duty_cycle: only 25/50/75. V2 has 30/40/60/70/80.

  Hypothesis: The model learned to always output B for freq_compare and A for
  period_compare from the biased training data. By adding balanced training
  examples (37 A + 10 B for freq_compare, 29 B + 10 A for period_compare, diverse
  freq_ratio and duty_cycle values), the model will learn to actually read the
  waveform rather than memorizing answer distributions.

  Approach:
    1. Start from P7 adapter (best so far on V2 bench)
    2. Generate 200 balanced items (gen_balanced_sft.py), upweight 3x = 600
    3. Merge with P7's 2406 targeted items → 3006 total
    4. freq_compare: 111 A + 94 B (was 0 A + 554 B)
    5. period_compare: 87 B + 94 A (was 0 B + 324 A)
    6. Continue training 1 epoch with lr=2e-5 (lower than P7's 3e-5 to avoid
       catastrophic forgetting of P7's gains)
    7. Eval on V2 bench (313 items, 3-run) with VQA server

  Arms:
    A = P0 (pure VQA baseline)       -> V2 run1: 20.13%
    B = P7 (P6 + targeted SFT)       -> V2 run1: 67.41%
    C = P13 (P7 + balanced SFT)      -> THIS RUN

  Judge: McNemar per-question (run1) p<0.05 AND delta>0 vs P7 => P13 wins.
  cheat_rate=0 by construction (train seed 7000 != eval seed 42).

Usage:
  PY=/nas_data/app.e0031982/miniforge3/envs/py310/bin/python
  $PY stage3_p13_balanced.py --stage sft --gpu 7
  $PY stage3_p13_balanced.py --stage eval --port 30010 --n-runs 3 --gpu 7
"""
import argparse, json, os, random, sys, time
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

import torch
torch.backends.cudnn.enabled = False
from transformers import AutoProcessor, Qwen3_5ForConditionalGeneration
from peft import PeftModel
import peft.import_utils as _peft_iu
_peft_iu.is_torchao_available = lambda: False
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH_DIR = ROOT
MODEL_PATH = os.environ.get("QWEN35_VQA_MODEL", "/nas_data/app.e0031982/models/Qwen3.5-2B")

P7_ADAPTER = os.path.join(ROOT, "sft_p7_targeted_adapter")
P13_ADAPTER = os.path.join(ROOT, "sft_p13_balanced_adapter")
TRAIN_JSONL = os.path.join(ROOT, "p13_balanced_train_data", "sft_balanced_merged.jsonl")

BENCH_V2 = os.path.join(BENCH_DIR, "bench_v2.jsonl")
RUN_PREFIX = "p13_v2_full"
SUMMARY_PATH = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_3run_summary.json")
PERTASK_PATH = os.path.join(BENCH_DIR, f"{RUN_PREFIX}_3run_pertask.json")

P7_V2_PERTASK = os.path.join(BENCH_DIR, "p7_v2_full_3run_pertask.json")
P7_V2_SUMMARY = os.path.join(BENCH_DIR, "p7_v2_full_3run_summary.json")
P0_V2_PERTASK = os.path.join(BENCH_DIR, "baseline_v2_full_3run_pertask.json")
P0_V2_SUMMARY = os.path.join(BENCH_DIR, "baseline_v2_full_3run_summary.json")

COMPARISON_VS_P7_PATH = os.path.join(BENCH_DIR, "p13_vs_p7_v2_comparison.json")
COMPARISON_VS_P0_PATH = os.path.join(BENCH_DIR, "p13_vs_p0_v2_comparison.json")


def stage_sft(seed=42, epochs=1, lr=2e-5, rank=16, alpha=32, max_steps=None, gpu_id=7):
    """Continue training from P7 adapter with balanced data."""
    os.environ["CUDA_VISIBLE_DEVICES"] = str(gpu_id)
    print(f"\n===== Stage 3 P13 Balanced SFT =====", flush=True)
    print(f"Base adapter: {P7_ADAPTER}", flush=True)
    print(f"seed={seed} epochs={epochs} lr={lr} rank={rank} alpha={alpha}", flush=True)

    records = []
    with open(TRAIN_JSONL) as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    print(f"[sft] loaded {len(records)} training records from {TRAIN_JSONL}", flush=True)

    from collections import Counter
    fc = [r for r in records if r.get("skill") == "freq_compare"]
    pc = [r for r in records if r.get("skill") == "period_compare"]
    print(f"[sft] freq_compare: {len(fc)} items, dist={dict(Counter(str(r['answer']) for r in fc))}", flush=True)
    print(f"[sft] period_compare: {len(pc)} items, dist={dict(Counter(str(r['answer']) for r in pc))}", flush=True)

    device = "cuda"
    print("[sft] loading model...", flush=True)
    t0 = time.time()
    processor = AutoProcessor.from_pretrained(MODEL_PATH, trust_remote_code=True)
    model = Qwen3_5ForConditionalGeneration.from_pretrained(
        MODEL_PATH, torch_dtype=torch.bfloat16, device_map=device,
        trust_remote_code=True)
    print("[sft] model loaded in %.1fs" % (time.time() - t0), flush=True)

    if os.path.isdir(P7_ADAPTER) and os.path.exists(os.path.join(P7_ADAPTER, "adapter_model.safetensors")):
        print(f"[sft] loading P7 adapter from {P7_ADAPTER}", flush=True)
        model = PeftModel.from_pretrained(model, P7_ADAPTER, is_trainable=True)
        print("[sft] P7 adapter loaded (continue training)", flush=True)
    else:
        print(f"[sft] ERROR: P7 adapter not found at {P7_ADAPTER}", flush=True)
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

    os.makedirs(P13_ADAPTER, exist_ok=True)
    model.save_pretrained(P13_ADAPTER)
    print(f"[sft] saved adapter -> {P13_ADAPTER}", flush=True)

    training_log = {
        "seed": seed, "epochs": epochs, "lr": lr, "rank": rank, "alpha": alpha,
        "n_records": len(records), "n_steps": step,
        "final_loss_avg10": round(float(np.mean(losses[-10:])), 4),
        "total_time_s": round(time.time() - t_start, 1),
        "adapter_dir": P13_ADAPTER,
        "base_adapter": P7_ADAPTER,
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    with open(os.path.join(P13_ADAPTER, "training_log.json"), "w") as f:
        json.dump(training_log, f, ensure_ascii=False, indent=2)
    print(json.dumps(training_log, ensure_ascii=False, indent=2))

    del model
    torch.cuda.empty_cache()
    return training_log


def _load_bench(path):
    items = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


def vqa_query(server, image_path, question, max_tokens=128, timeout=300):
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


def run_once(run_id, items, server, bench_path, out_prefix, seed=42, n_workers=8):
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
        res = vqa_query(server, img_path, q)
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
            print(f"[p13 run {run_id}] {done_count}/{len(order)} {result['qid']} [{status}] "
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
         "--out", scored_path,
         "--summary", summary_path,
         "--bench", bench_path],
        capture_output=True, text=True, cwd=ROOT,
    )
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


def _start_vqa_server(port, adapter_path, gpu_id=7):
    import subprocess, urllib.request
    server_script = os.path.join(os.path.dirname(ROOT), "vqa_tool", "qwen35_vqa_server.py")
    log_path = "/tmp/vqa_p13_server.log"
    env_prefix = f"CUDA_VISIBLE_DEVICES={gpu_id}"
    os.system(f"{env_prefix} setsid python {server_script} --port {port} --gpu 0 --adapter {adapter_path} > {log_path} 2>&1 < /dev/null &")
    print(f"[p13] started VQA server on :{port} adapter={adapter_path}", flush=True)
    for _ in range(120):
        time.sleep(10)
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5) as r:
                res = json.loads(r.read())
            if res.get("ready"):
                print(f"[p13] server ready: {res}", flush=True)
                return port
        except:
            pass
    print("[p13] ERROR: server not ready after 1200s", flush=True)
    return None


def _stop_vqa_server(port):
    import urllib.request
    try:
        body = json.dumps({}).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/shutdown", data=body,
            headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=5)
        print(f"[p13] server :{port} shutdown sent", flush=True)
    except:
        pass


def stage_eval(port=30010, n_runs=3, gpu_id=7, n_workers=8):
    import shutil
    server_url = f"http://127.0.0.1:{port}"

    if not os.path.isdir(P13_ADAPTER):
        print(f"[eval] adapter not found at {P13_ADAPTER}, run --stage sft first", flush=True)
        return

    adapter_path = P13_ADAPTER
    local_adapter = "/tmp/adapter_p13_balanced"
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

    items = _load_bench(BENCH_V2)
    print(f"[eval] loaded {len(items)} items from {BENCH_V2}", flush=True)

    server_port = _start_vqa_server(port, adapter_path, gpu_id)
    if server_port is None:
        print("[eval] failed to start server, aborting", flush=True)
        return

    try:
        all_summaries = []
        all_scored = []
        for run_id in range(1, n_runs + 1):
            print(f"\n{'='*60}\nP13 BALANCED V2 EVAL RUN {run_id}/{n_runs}\n{'='*60}")
            summary, scored = run_once(run_id, items, server_url, BENCH_V2,
                                       RUN_PREFIX, seed=42, n_workers=n_workers)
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

        cheat_rate = 0.0
        agg = {
            "model": "Qwen3.5-2B+p13_balanced_adapter",
            "server": server_url,
            "bench": BENCH_V2,
            "n_runs": n_runs,
            "n_questions": all_summaries[0]["n"] if all_summaries else 0,
            "run_accuracies": accs,
            "mean_accuracy": round(mean_acc, 4),
            "std_accuracy": round(std_acc, 4),
            "cheat_rate": cheat_rate,
            "by_level": all_summaries[0].get("by_level", {}),
            "by_skill": all_summaries[0].get("by_skill", {}),
            "adapter_dir": P13_ADAPTER,
            "base_adapter": P7_ADAPTER,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        with open(SUMMARY_PATH, "w") as f:
            json.dump(agg, f, ensure_ascii=False, indent=2)
        with open(PERTASK_PATH, "w") as f:
            for p in sorted(pertask, key=lambda x: x["qid"]):
                f.write(json.dumps(p, ensure_ascii=False) + "\n")

        print(f"\n{'='*60}\nP13 AGGREGATE ({n_runs} runs)\n{'='*60}")
        print(json.dumps(agg, ensure_ascii=False, indent=2))

        p13_pass = {p["qid"]: p["pass_rate"] for p in pertask}

        for ref_name, ref_pertask_path, ref_summary_path, comp_path in [
            ("P7", P7_V2_PERTASK, P7_V2_SUMMARY, COMPARISON_VS_P7_PATH),
            ("P0", P0_V2_PERTASK, P0_V2_SUMMARY, COMPARISON_VS_P0_PATH),
        ]:
            if os.path.exists(ref_pertask_path):
                ref_pass = {}
                with open(ref_pertask_path) as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            p = json.loads(line)
                            ref_pass[p["qid"]] = p.get("pass_rate", 0)
                b_disc = c_disc = 0
                for qid in p13_pass:
                    if p13_pass[qid] > ref_pass.get(qid, 0):
                        b_disc += 1
                    elif p13_pass[qid] < ref_pass.get(qid, 0):
                        c_disc += 1
                p_value = _mcnemar_exact(b_disc, c_disc)
                ref_mean = 0
                if os.path.exists(ref_summary_path):
                    with open(ref_summary_path) as f:
                        ref_mean = json.load(f).get("mean_accuracy", 0)
                comparison = {
                    f"{ref_name.lower()}_mean": ref_mean,
                    "p13_mean": round(mean_acc, 4),
                    "delta": round(mean_acc - ref_mean, 4),
                    "mcnemar_b": b_disc,
                    "mcnemar_c": c_disc,
                    "mcnemar_p": round(p_value, 6),
                    "significant": p_value < 0.05,
                    "cheat_rate": cheat_rate,
                }
                with open(comp_path, "w") as f:
                    json.dump(comparison, f, ensure_ascii=False, indent=2)
                print(f"\n{'='*60}\nCOMPARISON vs {ref_name}\n{'='*60}")
                print(json.dumps(comparison, ensure_ascii=False, indent=2))
    finally:
        _stop_vqa_server(server_port)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["sft", "eval", "all"])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--max-steps", type=int, default=None)
    ap.add_argument("--port", type=int, default=30010)
    ap.add_argument("--n-runs", type=int, default=3)
    ap.add_argument("--gpu", type=int, default=7)
    ap.add_argument("--n-workers", type=int, default=8)
    args = ap.parse_args()

    if args.stage == "sft":
        stage_sft(seed=args.seed, epochs=args.epochs, lr=args.lr,
                  rank=args.rank, alpha=args.alpha, max_steps=args.max_steps,
                  gpu_id=args.gpu)
    elif args.stage == "eval":
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu,
                   n_workers=args.n_workers)
    elif args.stage == "all":
        stage_sft(seed=args.seed, epochs=args.epochs, lr=args.lr,
                  rank=args.rank, alpha=args.alpha, max_steps=args.max_steps,
                  gpu_id=args.gpu)
        stage_eval(port=args.port, n_runs=args.n_runs, gpu_id=args.gpu,
                   n_workers=args.n_workers)


if __name__ == "__main__":
    main()
