#!/usr/bin/env python3
"""baize_posttrain_rl_math_data_expand.py — expand RL math data to GSM8K + MATH.

Per 2026-12-14 16:3x user directive (DAPO reproduction): the 50-problem
rl_math_code_data.jsonl (30 math + 20 code) is too small for Dynamic Sampling.
Expand to:
  - GSM8K  (openai/gsm8k, train 7473)        -> numeric answers (#### N)
  - MATH   (EleutherAI/hendrycks_math, 7500) -> LaTeX \\boxed{...} answers

Outputs (same GRPO jsonl schema as rl_math_code_data.jsonl):
  {"prompt":[{"role":"user","content":"..."}],
   "reward_model":{"task_type":"math","answer":...,"answer_format":"numeric"|"latex"}}

Env required (see baize_posttrain_anneal.sh):
  HF_ENDPOINT=https://hf-mirror.com  https_proxy=http://172.19.92.25:13128
"""
import json
import os
import re
import random

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_GSM8K = os.path.join(HERE, "rl_math_code_data_gsm8k.jsonl")
OUT_MATH = os.path.join(HERE, "rl_math_code_data_math.jsonl")

MATH_CONFIGS = ["algebra", "counting_and_probability", "geometry",
                "intermediate_algebra", "number_theory", "prealgebra",
                "precalculus"]

MATH_PROMPT = ("Solve the following math problem. Show your reasoning step by "
               "step and end with the final answer inside \\boxed{...}.\n\n"
               "Problem: {q}\n\nSolution:")

GSM8K_PROMPT = ("Solve the following math problem. Show your reasoning step by "
                "step and end with the final answer as a number.\n\n"
                "Problem: {q}\n\nSolution:")


def _fmt(tpl, q):
    return tpl.replace("{q}", q)


def _extract_gsm8k_answer(answer: str) -> str:
    """GSM8K answer field ends with '#### <final>'. Return the final token."""
    if "####" in answer:
        tail = answer.split("####")[-1].strip()
        nums = re.findall(r"[+-]?\d+\.?\d*", tail)
        if nums:
            return nums[-1]
    nums = re.findall(r"[+-]?\d+\.?\d*", answer)
    return nums[-1] if nums else ""


def _extract_boxed(text: str) -> str:
    """Extract the content of the LAST \\boxed{...} with balanced braces."""
    i = text.rfind("\\boxed{")
    if i < 0:
        return ""
    i += len("\\boxed{")
    depth = 1
    j = i
    while j < len(text) and depth > 0:
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
        j += 1
    return text[i:j - 1].strip() if depth == 0 else ""


def _norm_latex(s: str) -> str:
    s = s.replace(" ", "").replace("\u2009", "").replace("\u200a", "")
    s = s.replace("\\,", "").replace("\\!", "").replace("\\;", "")
    s = s.replace("\\:", "")
    return s


def build_gsm8k_rows():
    from datasets import load_dataset
    ds = load_dataset("openai/gsm8k", "main", split="train")
    rows = []
    for ex in ds:
        q = ex["question"]
        a = _extract_gsm8k_answer(ex["answer"])
        if not a:
            continue
        rows.append({
            "prompt": [{"role": "user",
                        "content": _fmt(GSM8K_PROMPT, q)}],
            "reward_model": {"task_type": "math", "answer": a,
                             "answer_format": "numeric"},
        })
    return rows


def build_math_rows():
    from datasets import load_dataset
    rows = []
    for cfg in MATH_CONFIGS:
        ds = load_dataset("EleutherAI/hendrycks_math", cfg, split="train")
        for ex in ds:
            q = ex["problem"]
            a = _extract_boxed(ex["solution"])
            if not a:
                continue
            rows.append({
                "prompt": [{"role": "user",
                            "content": _fmt(MATH_PROMPT, q)}],
                "reward_model": {"task_type": "math", "answer": a,
                                 "answer_format": "latex"},
            })
    return rows


def load_code_rows():
    """Reuse the 20 code problems from rl_math_code_data.jsonl."""
    src = os.path.join(HERE, "rl_math_code_data.jsonl")
    out = []
    if os.path.exists(src):
        with open(src) as f:
            for line in f:
                obj = json.loads(line)
                if obj.get("reward_model", {}).get("task_type") == "code":
                    out.append(obj)
    return out


def main():
    gsm8k = build_gsm8k_rows()
    math = build_math_rows()
    code = load_code_rows()

    random.seed(42)
    gsm8k_all = gsm8k + code
    random.shuffle(gsm8k_all)

    with open(OUT_GSM8K, "w") as f:
        for r in gsm8k_all:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(OUT_MATH, "w") as f:
        for r in math:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"GSM8K -> {OUT_GSM8K}: {len(gsm8k)} math + {len(code)} code = "
          f"{len(gsm8k_all)}")
    print(f"MATH  -> {OUT_MATH}: {len(math)} math")
    if gsm8k:
        print("GSM8K sample answer:", gsm8k[0]["reward_model"]["answer"])
    if math:
        print("MATH  sample answer:", math[0]["reward_model"]["answer"])


if __name__ == "__main__":
    main()
