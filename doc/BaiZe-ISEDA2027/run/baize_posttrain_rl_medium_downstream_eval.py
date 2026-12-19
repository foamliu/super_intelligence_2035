#!/usr/bin/env python3
"""baize_posttrain_rl_medium_downstream_eval.py — downstream eval of medium arms.

Held-out medium-difficulty math (new seed 20261216, 200 problems, disjoint from
the 3000 used for training) + the 20 shared code tasks. Greedy decode (temp=0),
reward v2 verifier (same as training). Reports math/code/overall pass rate +
McNemar paired test across the given checkpoints.

Usage:
  python baize_posttrain_rl_medium_downstream_eval.py \
      --model "sft:rl_baize2b_runs/baize2b_sft_coldstart/final/" \
      --model "grpo_g8_medium:rl_baize2b_runs/baize2b_grpo_g8_medium/global_step_200/" \
      --output rl_baize2b_grpo_g8_medium_downstream_summary.json

Isolation: held-out math is synthetic (2-3 step), generated with a fresh seed;
never touches EDA-Eval-PyAether 158. The 20 code tasks are the shared set (the
medium RL sampled math ~99% of the time, so code reflects SFT level; noted in
summary as not a clean held-out signal for code).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import logging
import random
import time
from typing import Any, Dict, List, Tuple

import numpy as np
import torch

logger = logging.getLogger("baize2b_medium_downstream")

RUN_DIR = "/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run"
REWARD_FN = f"{RUN_DIR}/baize_posttrain_rl_math_code_rewards_v2.py"
CODE_SRC = f"{RUN_DIR}/rl_math_code_data_gsm8k.jsonl"


def load_reward_module(path: str):
    spec = importlib.util.spec_from_file_location("baize_reward_mc_v2", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _import_medium_gen():
    import importlib.util as iu
    spec = iu.spec_from_file_location("medium_gen", f"{RUN_DIR}/baize_posttrain_rl_medium_math_data.py")
    mod = iu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_heldout(math_n: int = 200) -> List[Dict[str, Any]]:
    mg = _import_medium_gen()
    rng = random.Random(20261216)  # fresh seed, disjoint from training seed 20261215
    math_problems = [mg._gen_medium(rng) for _ in range(math_n)]
    code_rows = []
    with open(CODE_SRC, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if r["reward_model"].get("task_type") == "code":
                code_rows.append(r)
    records = []
    for p in math_problems:
        records.append({
            "prompt": [{"role": "user",
                        "content": f"Solve the following math problem step by step.\n\n{p['question']}"}],
            "reward_model": {"task_type": "math", "answer": p["answer"],
                             "answer_format": "latex", "test": "", "entry_point": ""},
        })
    for c in code_rows:
        records.append({
            "prompt": [{"role": "user", "content": c["prompt"][0]["content"]}],
            "reward_model": c["reward_model"],
        })
    return records


def mcnemar(pre_correct: List[bool], post_correct: List[bool]) -> Dict[str, Any]:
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
               max_response_len: int) -> Tuple[List[Dict[str, Any]], float]:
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

    t0 = time.time()
    results = []
    for i, item in enumerate(data):
        text = tokenizer.apply_chat_template(
            item["prompt"], tokenize=False, add_generation_prompt=True)
        ids = tokenizer.encode(text, add_special_tokens=True)
        if len(ids) > 512:
            ids = ids[-512:]
        input_ids = torch.tensor([ids], dtype=torch.long).to(device)
        attn = torch.ones_like(input_ids)

        out = model.generate(
            input_ids=input_ids, attention_mask=attn,
            max_new_tokens=max_response_len, do_sample=False,
            top_p=0.95, pad_token_id=pad_id,
            eos_token_id=list(eos_ids) if eos_ids else None)
        resp_ids = out[0, input_ids.shape[1]:].tolist()
        stop = len(resp_ids)
        for k, tk in enumerate(resp_ids):
            if tk == pad_id or tk in eos_ids:
                stop = k
                break
        resp_text = tokenizer.decode(resp_ids[:stop], skip_special_tokens=True)
        rm = item["reward_model"]
        score = reward_fn.compute_score(
            "math_code", resp_text, rm.get("answer", ""), rm, arm="math_code", step=0)
        results.append({"idx": i, "task_type": rm.get("task_type", "math"),
                        "score": float(score), "response": resp_text,
                        "answer": rm.get("answer", "")})
        if (i + 1) % 50 == 0:
            logger.info("  evaluated %d/%d (%.1fs)", i + 1, len(data), time.time() - t0)

    del model
    torch.cuda.empty_cache()
    return results, time.time() - t0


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
        "n_math": int(sum(is_math)),
        "n_code": int(sum(is_code)),
    }


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
                        datefmt="%H:%M:%S")
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", action="append", required=True,
                    help="label:path (repeatable)")
    ap.add_argument("--device", default="cuda:0")
    ap.add_argument("--max-response-len", type=int, default=512)
    ap.add_argument("--n-math", type=int, default=200)
    ap.add_argument("--output", default=f"{RUN_DIR}/rl_baize2b_medium_downstream_summary.json")
    args = ap.parse_args()

    rmod = load_reward_module(REWARD_FN)
    data = build_heldout(args.n_math)
    logger.info("held-out data: %d problems", len(data))

    models = []
    for m in args.model:
        label, path = m.split(":", 1)
        models.append((label, path))

    all_results = []
    all_times = {}
    for label, path in models:
        logger.info("=== %s ===", label)
        res, dt = eval_model(path, data, rmod, args.device, args.max_response_len)
        all_results.append((label, res))
        all_times[label] = round(dt, 1)
        a = agg(data, res, label)
        logger.info("%s: overall=%.4f math=%.4f code=%.4f", label,
                    a["overall_pass_rate"], a["math_pass_rate"], a["code_pass_rate"])

    summary = {
        "experiment": "baize2b_medium_downstream",
        "data": "heldout_medium_math(seed 20261216, %d) + 20 shared code" % args.n_math,
        "reward_fn": REWARD_FN,
        "n_problems": len(data),
        "max_response_len": args.max_response_len,
        "temperature": 0.0,
        "models": {label: agg(data, res, label) for label, res in all_results},
        "eval_time_sec": all_times,
    }

    if len(all_results) >= 2:
        for i in range(len(all_results)):
            for j in range(i + 1, len(all_results)):
                la, ra = all_results[i]
                lb, rb = all_results[j]
                pre = [r["score"] > 0 for r in ra]
                post = [r["score"] > 0 for r in rb]
                summary[f"mcnemar_{la}_vs_{lb}"] = mcnemar(pre, post)

    summary["cheat_rate_report"] = rmod.get_cheat_rate_report()
    summary["note"] = ("Held-out medium math (2-3 step, fresh seed) greedy eval with reward v2. "
                       "Code tasks are the shared 20 (medium RL sampled math ~99% of the time; "
                       "code reflects SFT level, not a clean RL signal).")

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    logger.info("saved %s", args.output)

    pertask_path = args.output.replace("_summary.json", "_pertask.jsonl")
    with open(pertask_path, "w", encoding="utf-8") as f:
        for label, res in all_results:
            for r in res:
                f.write(json.dumps({"label": label, "idx": r["idx"],
                                    "task_type": r["task_type"], "pass": r["score"] > 0,
                                    "score": r["score"]}, ensure_ascii=False) + "\n")
    logger.info("saved %s", pertask_path)
    for label, res in all_results:
        a = agg(data, res, label)
        logger.info("FINAL %s overall=%.4f math=%.4f code=%.4f",
                    label, a["overall_pass_rate"], a["math_pass_rate"], a["code_pass_rate"])


if __name__ == "__main__":
    main()
