#!/usr/bin/env python3
"""baize_posttrain_sft_coldstart_eval.py — SFT cold-start pre/post eval for BaiZe-2B.

Compares BASE (iter_480000) vs SFT-cold-start (final) on the held-out
rl_math_code_data.jsonl (50 problems: 30 math + 20 code), scored with the
same verifiable reward function. Uses the tokenizer's native chat template
(DeepSeek-V4.1-Flash, same as SFT training). Reports math/code pass rate +
McNemar paired test. Saves rl_baize2b_sft_coldstart_summary.json.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import logging
import time
from typing import Any, Dict, List

import numpy as np
import torch

logger = logging.getLogger("baize2b_sft_eval")

BASE_PATH = "/nas_data/app.e0031982/models/baize2b/hf_iter_480000/"
SFT_PATH = "/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_baize2b_runs/baize2b_sft_coldstart/final/"
DATA = "/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_math_code_data.jsonl"
REWARD_FN = "/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_posttrain_rl_math_code_rewards.py"


def load_reward_module(path: str):
    spec = importlib.util.spec_from_file_location("baize_reward_mc", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_data(path: str) -> List[Dict[str, Any]]:
    out = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            out.append(json.loads(line))
    return out


def mcnemar_test(pre_correct: List[bool], post_correct: List[bool]) -> Dict[str, Any]:
    n = len(pre_correct)
    b = sum(1 for i in range(n) if not pre_correct[i] and post_correct[i])
    c = sum(1 for i in range(n) if pre_correct[i] and not post_correct[i])
    from scipy.stats import binomtest
    if b + c == 0:
        return {"b": b, "c": c, "p_value": 1.0, "n": n}
    p = binomtest(min(b, c), b + c, 0.5).pvalue
    return {"b": b, "c": c, "p_value": float(p), "n": n}


@torch.no_grad()
def eval_model(model_path: str, data: List[Dict[str, Any]], reward_fn, device: str,
               temperature: float, max_response_len: int) -> List[Dict[str, Any]]:
    from transformers import AutoModelForCausalLM, AutoTokenizer

    logger.info("loading model from %s", model_path)
    tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    pad_id = tokenizer.pad_token_id
    eos_list = tokenizer.eos_token_id
    eos_ids = set(eos_list if isinstance(eos_list, list) else [eos_list])
    logger.info("chat_template: %s", "present" if tokenizer.chat_template else "NONE")

    model = AutoModelForCausalLM.from_pretrained(
        model_path, torch_dtype=torch.bfloat16, attn_implementation="sdpa",
        trust_remote_code=True).to(device)
    model.eval()
    logger.info("model loaded: params=%.1fB", sum(p.numel() for p in model.parameters()) / 1e9)

    results = []
    for i, item in enumerate(data):
        prompt = item["prompt"]
        rm = item.get("reward_model", {})
        text = tokenizer.apply_chat_template(
            prompt, tokenize=False, add_generation_prompt=True)
        ids = tokenizer.encode(text, add_special_tokens=True)
        if len(ids) > 512:
            ids = ids[-512:]
        input_ids = torch.tensor([ids], dtype=torch.long).to(device)
        attn = torch.ones_like(input_ids)

        out = model.generate(
            input_ids=input_ids, attention_mask=attn,
            max_new_tokens=max_response_len,
            do_sample=(temperature > 0), temperature=max(temperature, 0.01),
            top_p=0.95, pad_token_id=pad_id,
            eos_token_id=list(eos_ids) if eos_ids else None)
        resp_ids = out[0, input_ids.shape[1]:].tolist()
        stop = len(resp_ids)
        for k, tk in enumerate(resp_ids):
            if tk == pad_id or tk in eos_ids:
                stop = k
                break
        resp_text = tokenizer.decode(resp_ids[:stop], skip_special_tokens=True)
        score = reward_fn.compute_score(
            "math_code", resp_text, rm.get("answer", ""), rm,
            arm="math_code", step=0)
        results.append({
            "idx": i,
            "task_type": rm.get("task_type", "math"),
            "score": float(score),
            "response": resp_text,
            "answer": rm.get("answer", ""),
        })
        if (i + 1) % 10 == 0:
            logger.info("  evaluated %d/%d", i + 1, len(data))

    del model
    torch.cuda.empty_cache()
    return results


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S")

    ap = argparse.ArgumentParser()
    ap.add_argument("--base-path", default=BASE_PATH)
    ap.add_argument("--sft-path", default=SFT_PATH)
    ap.add_argument("--data", default=DATA)
    ap.add_argument("--reward-fn", default=REWARD_FN)
    ap.add_argument("--device", default="cuda:0")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--max-response-len", type=int, default=512)
    ap.add_argument("--output", default="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_baize2b_sft_coldstart_summary.json")
    args = ap.parse_args()

    rmod = load_reward_module(args.reward_fn)
    data = load_data(args.data)
    logger.info("loaded %d problems", len(data))
    n_math = sum(1 for d in data if d["reward_model"].get("task_type") == "math")
    n_code = sum(1 for d in data if d["reward_model"].get("task_type") == "code")
    logger.info("  math=%d code=%d", n_math, n_code)

    logger.info("=== Evaluating BASE model (pre-SFT) ===")
    t0 = time.time()
    base_results = eval_model(args.base_path, data, rmod, args.device,
                              args.temperature, args.max_response_len)
    base_time = time.time() - t0
    logger.info("base eval done in %.1fs", base_time)

    logger.info("=== Evaluating SFT cold-start model (post-SFT) ===")
    t0 = time.time()
    sft_results = eval_model(args.sft_path, data, rmod, args.device,
                             args.temperature, args.max_response_len)
    sft_time = time.time() - t0
    logger.info("sft eval done in %.1fs", sft_time)

    base_scores = [r["score"] for r in base_results]
    sft_scores = [r["score"] for r in sft_results]
    base_correct = [s > 0 for s in base_scores]
    sft_correct = [s > 0 for s in sft_scores]

    def subset(cond):
        return [base_scores[i] for i in range(len(data)) if cond(i)], \
               [sft_scores[i] for i in range(len(data)) if cond(i)]

    def is_math(i):
        return data[i]["reward_model"].get("task_type") == "math"

    def is_code(i):
        return data[i]["reward_model"].get("task_type") == "code"

    base_math, sft_math = subset(is_math)
    base_code, sft_code = subset(is_code)

    mcnemar = mcnemar_test(base_correct, sft_correct)

    cheat = rmod.get_cheat_rate_report()

    summary = {
        "experiment": "baize2b_sft_coldstart",
        "base_model": args.base_path,
        "sft_model": args.sft_path,
        "data": args.data,
        "n_problems": len(data),
        "n_math": n_math,
        "n_code": n_code,
        "temperature": args.temperature,
        "max_response_len": args.max_response_len,
        "sft_training": {
            "epochs": 1,
            "batch_size": 2,
            "grad_accum": 1,
            "lr": 2e-5,
            "n_examples": 1000,
            "data": "sft_coldstart_data.jsonl (500 math + 500 code, synthetic)",
            "final_loss": 6.25e-5,
        },
        "base": {
            "overall_pass_rate": float(np.mean(base_correct)),
            "math_pass_rate": float(np.mean([s > 0 for s in base_math])),
            "code_pass_rate": float(np.mean([s > 0 for s in base_code])),
            "math_mean_score": float(np.mean(base_math)),
            "code_mean_score": float(np.mean(base_code)),
            "n_correct": sum(base_correct),
            "eval_time_sec": round(base_time, 1),
        },
        "sft": {
            "overall_pass_rate": float(np.mean(sft_correct)),
            "math_pass_rate": float(np.mean([s > 0 for s in sft_math])),
            "code_pass_rate": float(np.mean([s > 0 for s in sft_code])),
            "math_mean_score": float(np.mean(sft_math)),
            "code_mean_score": float(np.mean(sft_code)),
            "n_correct": sum(sft_correct),
            "eval_time_sec": round(sft_time, 1),
        },
        "delta": {
            "overall_pass_rate": float(np.mean(sft_correct) - np.mean(base_correct)),
            "math_pass_rate": float(np.mean([s > 0 for s in sft_math]) - np.mean([s > 0 for s in base_math])),
            "code_pass_rate": float(np.mean([s > 0 for s in sft_code]) - np.mean([s > 0 for s in base_code])),
        },
        "mcnemar": mcnemar,
        "cheat_rate": cheat,
        "per_problem": [
            {
                "idx": i,
                "task_type": data[i]["reward_model"].get("task_type", "math"),
                "base_score": base_scores[i],
                "sft_score": sft_scores[i],
                "base_correct": base_correct[i],
                "sft_correct": sft_correct[i],
                "answer": data[i]["reward_model"].get("answer", ""),
            }
            for i in range(len(data))
        ],
    }

    with open(args.output, "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    logger.info("summary saved -> %s", args.output)

    print("\n" + "=" * 60)
    print("SFT COLD-START PRE/POST COMPARISON SUMMARY")
    print("=" * 60)
    print(f"Problems: {len(data)} (math={n_math}, code={n_code})")
    print(f"Temperature: {args.temperature}")
    print()
    print(f"{'Metric':<25} {'Base':>10} {'SFT':>10} {'Delta':>10}")
    print("-" * 55)
    print(f"{'Overall pass rate':<25} {summary['base']['overall_pass_rate']:>10.4f} {summary['sft']['overall_pass_rate']:>10.4f} {summary['delta']['overall_pass_rate']:>+10.4f}")
    print(f"{'Math pass rate':<25} {summary['base']['math_pass_rate']:>10.4f} {summary['sft']['math_pass_rate']:>10.4f} {summary['delta']['math_pass_rate']:>+10.4f}")
    print(f"{'Code pass rate':<25} {summary['base']['code_pass_rate']:>10.4f} {summary['sft']['code_pass_rate']:>10.4f} {summary['delta']['code_pass_rate']:>+10.4f}")
    print(f"{'Cheat rate':<25} {'':>10} {summary['cheat_rate']['cheat_rate']:>10.4f}")
    print()
    print(f"McNemar: b={mcnemar['b']} c={mcnemar['c']} p={mcnemar['p_value']:.4f}")
    if mcnemar["p_value"] < 0.05:
        print("=> SIGNIFICANT (p<0.05)")
    else:
        print("=> NOT significant (p>=0.05)")
    print("=" * 60)


if __name__ == "__main__":
    main()
