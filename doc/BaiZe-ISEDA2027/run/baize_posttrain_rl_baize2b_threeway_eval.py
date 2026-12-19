#!/usr/bin/env python3
"""baize_posttrain_rl_baize2b_threeway_eval.py — three-way pre/post RL eval.

Compares BASE (iter_480000) vs SFT-cold-start (final) vs POST-RL (GRPO v2
global_step_200) on the held-out rl_math_code_data.jsonl (50 problems: 30
math + 20 code), scored with the SAME v1 verifiable reward fn used by both the
SFT cold-start eval and GRPO v2. Reports math/code pass rate + McNemar paired
test for base-vs-sft and sft-vs-postrl. Saves rl_baize2b_math_code_200_summary.json.

Isolation note: this data is synthetic (never touches EDA-Eval-PyAether 158).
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

logger = logging.getLogger("baize2b_threeway_eval")

BASE_PATH = "/nas_data/app.e0031982/models/baize2b/hf_iter_480000/"
SFT_PATH = "/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_baize2b_runs/baize2b_sft_coldstart/final/"
POSTRL_PATH = "/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_baize2b_runs/baize2b_grpo_on_sft_v2/global_step_200/"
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


def agg(data, results, label):
    scores = [r["score"] for r in results]
    correct = [s > 0 for s in scores]
    is_math = [d["reward_model"].get("task_type") == "math" for d in data]
    is_code = [d["reward_model"].get("task_type") == "code" for d in data]
    math_s = [scores[i] for i in range(len(data)) if is_math[i]]
    code_s = [scores[i] for i in range(len(data)) if is_code[i]]
    return {
        "label": label,
        "overall_pass_rate": float(np.mean(correct)),
        "math_pass_rate": float(np.mean([s > 0 for s in math_s])) if math_s else None,
        "code_pass_rate": float(np.mean([s > 0 for s in code_s])) if code_s else None,
        "math_mean_score": float(np.mean(math_s)) if math_s else None,
        "code_mean_score": float(np.mean(code_s)) if code_s else None,
        "n_correct": int(sum(correct)),
        "n": len(data),
    }


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S")

    ap = argparse.ArgumentParser()
    ap.add_argument("--base-path", default=BASE_PATH)
    ap.add_argument("--sft-path", default=SFT_PATH)
    ap.add_argument("--postrl-path", default=POSTRL_PATH)
    ap.add_argument("--data", default=DATA)
    ap.add_argument("--reward-fn", default=REWARD_FN)
    ap.add_argument("--device", default="cuda:0")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--max-response-len", type=int, default=512)
    ap.add_argument("--output", default="/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/rl_baize2b_math_code_200_summary.json")
    args = ap.parse_args()

    rmod = load_reward_module(args.reward_fn)
    data = load_data(args.data)
    logger.info("loaded %d problems", len(data))

    logger.info("=== BASE ===")
    t0 = time.time()
    base_results = eval_model(args.base_path, data, rmod, args.device,
                              args.temperature, args.max_response_len)
    base_time = time.time() - t0
    logger.info("base done %.1fs", base_time)

    logger.info("=== SFT ===")
    t0 = time.time()
    sft_results = eval_model(args.sft_path, data, rmod, args.device,
                             args.temperature, args.max_response_len)
    sft_time = time.time() - t0
    logger.info("sft done %.1fs", sft_time)

    logger.info("=== POST-RL (global_step_200) ===")
    t0 = time.time()
    postrl_results = eval_model(args.postrl_path, data, rmod, args.device,
                                args.temperature, args.max_response_len)
    postrl_time = time.time() - t0
    logger.info("postrl done %.1fs", postrl_time)

    base_correct = [r["score"] > 0 for r in base_results]
    sft_correct = [r["score"] > 0 for r in sft_results]
    postrl_correct = [r["score"] > 0 for r in postrl_results]

    mcnemar_base_sft = mcnemar_test(base_correct, sft_correct)
    mcnemar_sft_postrl = mcnemar_test(sft_correct, postrl_correct)

    cheat = rmod.get_cheat_rate_report()

    summary = {
        "experiment": "baize2b_threeway_base_sft_postrl",
        "base_model": args.base_path,
        "sft_model": args.sft_path,
        "postrl_model": args.postrl_path,
        "data": args.data,
        "reward_fn": args.reward_fn,
        "n_problems": len(data),
        "temperature": args.temperature,
        "max_response_len": args.max_response_len,
        "base": agg(data, base_results, "base"),
        "sft": agg(data, sft_results, "sft"),
        "postrl": agg(data, postrl_results, "postrl_grpo_v2_step200"),
        "eval_time_sec": {"base": round(base_time, 1), "sft": round(sft_time, 1), "postrl": round(postrl_time, 1)},
        "mcnemar_base_vs_sft": mcnemar_base_sft,
        "mcnemar_sft_vs_postrl": mcnemar_sft_postrl,
        "cheat_rate_report": cheat,
        "note": "GRPO v2 = 50q (30 math + 20 code) on SFT ckpt, v1 verifier; no sustained gradient (frac_positive_adv ~0). post-RL expected ~SFT.",
    }

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    logger.info("saved %s", args.output)
    logger.info("base %s / sft %s / postrl %s (overall pass rate)",
                summary["base"]["overall_pass_rate"],
                summary["sft"]["overall_pass_rate"],
                summary["postrl"]["overall_pass_rate"])


if __name__ == "__main__":
    main()
