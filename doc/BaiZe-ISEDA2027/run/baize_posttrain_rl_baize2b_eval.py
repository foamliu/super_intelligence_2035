#!/usr/bin/env python3
"""baize_posttrain_rl_baize2b_eval.py — Pre/post RL comparison eval for BaiZe-2B.

Loads pre-RL (original) and post-RL (global_step_200) models,
generates responses for the same 50 math+code problems,
scores with the same verifiable reward functions,
computes McNemar paired test, saves summary JSON.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import logging
import os
import sys
import time
from typing import Any, Dict, List

import numpy as np
import torch

logger = logging.getLogger("baize2b_eval")

PRE_RL_PATH = "/nas_data/app.e0031982/models/baize2b/hf_iter_480000/"
POST_RL_PATH = "/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_baize2b_runs/baize2b_grpo_math_code_v1/global_step_200/"
RL_DATA = "/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_math_code_data.jsonl"
REWARD_FN = "/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/baize_posttrain_rl_math_code_rewards.py"

CHAT_TEMPLATE = (
    "{% for message in messages %}"
    "{% if message['role'] == 'user' %}{{ message['content'] }}\n"
    "{% endif %}"
    "{% if message['role'] == 'assistant' %}{{ message['content'] }}\n"
    "{% endif %}"
    "{% endfor %}"
)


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
            obj = json.loads(line)
            out.append(obj)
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
def eval_model(model_path: str, data: List[Dict[str, Any]],
               reward_fn, device: str, temperature: float,
               max_response_len: int, n_samples: int = 1) -> List[Dict[str, Any]]:
    from transformers import AutoModelForCausalLM, AutoTokenizer

    logger.info("loading model from %s", model_path)
    tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
    tokenizer.chat_template = CHAT_TEMPLATE
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    pad_id = tokenizer.pad_token_id
    eos_list = tokenizer.eos_token_id
    eos_ids = set(eos_list if isinstance(eos_list, list) else [eos_list])

    dtype = torch.bfloat16
    model = AutoModelForCausalLM.from_pretrained(
        model_path, torch_dtype=dtype, attn_implementation="sdpa",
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

        sample_scores = []
        sample_responses = []
        for s in range(n_samples):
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
            sample_scores.append(float(score))
            sample_responses.append(resp_text)

        best_score = max(sample_scores) if n_samples > 1 else sample_scores[0]
        results.append({
            "idx": i,
            "task_type": rm.get("task_type", "math"),
            "scores": sample_scores,
            "best_score": best_score,
            "response": sample_responses[0],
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
    ap.add_argument("--pre-rl-path", default=PRE_RL_PATH)
    ap.add_argument("--post-rl-path", default=POST_RL_PATH)
    ap.add_argument("--rl-data", default=RL_DATA)
    ap.add_argument("--reward-fn", default=REWARD_FN)
    ap.add_argument("--device", default="cuda:0")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--max-response-len", type=int, default=512)
    ap.add_argument("--n-samples", type=int, default=1)
    ap.add_argument("--output", default="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_baize2b_math_code_200_summary.json")
    args = ap.parse_args()

    rmod = load_reward_module(args.reward_fn)
    data = load_data(args.rl_data)
    logger.info("loaded %d problems", len(data))

    n_math = sum(1 for d in data if d["reward_model"].get("task_type") == "math")
    n_code = sum(1 for d in data if d["reward_model"].get("task_type") == "code")
    logger.info("  math=%d code=%d", n_math, n_code)

    logger.info("=== Evaluating PRE-RL model ===")
    t0 = time.time()
    pre_results = eval_model(args.pre_rl_path, data, rmod, args.device,
                             args.temperature, args.max_response_len,
                             args.n_samples)
    pre_time = time.time() - t0
    logger.info("pre-RL eval done in %.1fs", pre_time)

    logger.info("=== Evaluating POST-RL model ===")
    t0 = time.time()
    post_results = eval_model(args.post_rl_path, data, rmod, args.device,
                              args.temperature, args.max_response_len,
                              args.n_samples)
    post_time = time.time() - t0
    logger.info("post-RL eval done in %.1fs", post_time)

    pre_scores = [r["best_score"] for r in pre_results]
    post_scores = [r["best_score"] for r in post_results]
    pre_correct = [s > 0 for s in pre_scores]
    post_correct = [s > 0 for s in post_scores]

    pre_math = [pre_scores[i] for i in range(len(data)) if data[i]["reward_model"].get("task_type") == "math"]
    post_math = [post_scores[i] for i in range(len(data)) if data[i]["reward_model"].get("task_type") == "math"]
    pre_code = [pre_scores[i] for i in range(len(data)) if data[i]["reward_model"].get("task_type") == "code"]
    post_code = [post_scores[i] for i in range(len(data)) if data[i]["reward_model"].get("task_type") == "code"]

    mcnemar = mcnemar_test(pre_correct, post_correct)

    summary = {
        "experiment": "baize2b_grpo_math_code_v1",
        "pre_rl_model": args.pre_rl_path,
        "post_rl_model": args.post_rl_path,
        "n_problems": len(data),
        "n_math": n_math,
        "n_code": n_code,
        "temperature": args.temperature,
        "n_samples": args.n_samples,
        "pre_rl": {
            "overall_pass_rate": float(np.mean(pre_correct)),
            "overall_mean_score": float(np.mean(pre_scores)),
            "math_pass_rate": float(np.mean([s > 0 for s in pre_math])),
            "math_mean_score": float(np.mean(pre_math)),
            "code_pass_rate": float(np.mean([s > 0 for s in pre_code])),
            "code_mean_score": float(np.mean(pre_code)),
            "n_correct": sum(pre_correct),
            "eval_time_sec": round(pre_time, 1),
        },
        "post_rl": {
            "overall_pass_rate": float(np.mean(post_correct)),
            "overall_mean_score": float(np.mean(post_scores)),
            "math_pass_rate": float(np.mean([s > 0 for s in post_math])),
            "math_mean_score": float(np.mean(post_math)),
            "code_pass_rate": float(np.mean([s > 0 for s in post_code])),
            "code_mean_score": float(np.mean(post_code)),
            "n_correct": sum(post_correct),
            "eval_time_sec": round(post_time, 1),
        },
        "delta": {
            "overall_pass_rate": float(np.mean(post_correct) - np.mean(pre_correct)),
            "math_pass_rate": float(np.mean([s > 0 for s in post_math]) - np.mean([s > 0 for s in pre_math])),
            "code_pass_rate": float(np.mean([s > 0 for s in post_code]) - np.mean([s > 0 for s in pre_code])),
        },
        "mcnemar": mcnemar,
        "training": {
            "total_steps": 200,
            "cheat_rate": 0.0,
            "lr": 3e-6,
            "kl_coef": 0.02,
            "clip_ratio": 0.2,
            "group_size": 4,
            "batch_prompts": 2,
            "temperature": 0.7,
            "reward_mean_overall": 0.1294,
            "math_mean_overall": 0.1613,
            "code_mean_overall": 0.0206,
        },
        "per_problem": [
            {
                "idx": i,
                "task_type": data[i]["reward_model"].get("task_type", "math"),
                "pre_score": pre_scores[i],
                "post_score": post_scores[i],
                "pre_correct": pre_correct[i],
                "post_correct": post_correct[i],
                "answer": data[i]["reward_model"].get("answer", ""),
            }
            for i in range(len(data))
        ],
    }

    with open(args.output, "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    logger.info("summary saved -> %s", args.output)

    print("\n" + "=" * 60)
    print("PRE/POST RL COMPARISON SUMMARY")
    print("=" * 60)
    print(f"Problems: {len(data)} (math={n_math}, code={n_code})")
    print(f"Temperature: {args.temperature}, n_samples: {args.n_samples}")
    print()
    print(f"{'Metric':<25} {'Pre-RL':>10} {'Post-RL':>10} {'Delta':>10}")
    print("-" * 55)
    print(f"{'Overall pass rate':<25} {summary['pre_rl']['overall_pass_rate']:>10.4f} {summary['post_rl']['overall_pass_rate']:>10.4f} {summary['delta']['overall_pass_rate']:>+10.4f}")
    print(f"{'Math pass rate':<25} {summary['pre_rl']['math_pass_rate']:>10.4f} {summary['post_rl']['math_pass_rate']:>10.4f} {summary['delta']['math_pass_rate']:>+10.4f}")
    print(f"{'Code pass rate':<25} {summary['pre_rl']['code_pass_rate']:>10.4f} {summary['post_rl']['code_pass_rate']:>10.4f} {summary['delta']['code_pass_rate']:>+10.4f}")
    print()
    print(f"McNemar: b={mcnemar['b']} c={mcnemar['c']} p={mcnemar['p_value']:.4f}")
    if mcnemar["p_value"] < 0.05:
        print("=> SIGNIFICANT (p<0.05)")
    else:
        print("=> NOT significant (p>=0.05)")
    print("=" * 60)


if __name__ == "__main__":
    main()
