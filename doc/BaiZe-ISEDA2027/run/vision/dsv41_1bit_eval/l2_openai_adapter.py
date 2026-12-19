#!/usr/bin/env python3
"""
DS-V4.1 1-bit L2 six-set eval via OpenAI-compatible /v1/completions endpoint.
Adapts posttrain's baize_l2_hf_*_direct.py prompting/extraction to call a llama-server endpoint
instead of loading HF transformers. Completion-style (no chat template) to match original scripts.
MMLU: original uses logit-lens (impossible via API) → switched to generation-based (extract letter).

Usage:
  python3 l2_openai_adapter.py --task gsm8k --endpoint http://127.0.0.1:8188 --limit 100
  python3 l2_openai_adapter.py --task all --endpoint http://127.0.0.1:8188 --limit 100
"""
import argparse, json, os, re, subprocess, sys, time, urllib.request, urllib.error

ENDPOINT = "http://127.0.0.1:8188"
MODEL = "dsv41"
RESULTS_BASE = "/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/l2_eval_20261216/results"

def api_complete(prompt, max_tokens=256, stop=None, timeout=300):
    body = {"model": MODEL, "prompt": prompt, "max_tokens": max_tokens,
            "temperature": 0, "stop": stop or []}
    req = urllib.request.Request(f"{ENDPOINT}/v1/completions",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        d = json.loads(resp.read())
    dt = time.time() - t0
    text = d["choices"][0]["text"]
    usage = d.get("usage", {})
    timings = d.get("timings", {})
    return text, dt, usage, timings

# ── GSM8K ──
GSM8K_ARROW = "/nas_data/app.e0031982/.cache/datasets/openai___gsm8k/main/0.0.0/740312add88f781978c0658806c59bc2815b9866/gsm8k-test.arrow"
GSM8K_SHOT = [
    {"q":"Janet's ducks lay 16 eggs per day. She eats three for breakfast every morning and bakes muffins for her friends every day with four. She sells the remainder at the farmers' market daily for $2 per fresh duck egg. How much in dollars does she make every day at the farmers' market?","a":"Janet sells 16 - 3 - 4 = 9 duck eggs a day.\nShe makes 9 * 2 = $18 every day at the farmers' market.\n#### 18"},
    {"q":"A robe takes 2 bolts of blue fiber and half that much white fiber. How many bolts in total does it take?","a":"It takes 2/2 = 1 bolt of white fiber.\nSo the total amount of bolts is 2 + 1 = 3 bolts.\n#### 3"},
    {"q":"Josh decides to try flipping a house. He buys a house for $80,000 and then puts in $50,000 in repairs. This increased the value of the house by 150%. How much profit did he make?","a":"The cost of the house and repairs came out to 80,000 + 50,000 = 130,000.\nHe increased the value by 80,000 * 1.5 = 120,000.\nThe new value is 120,000 + 80,000 = 200,000.\nProfit = 200,000 - 130,000 = 70,000.\n#### 70000"},
    {"q":"James decides to run 3 sprints 3 times a week. He runs 60 meters each sprint. How many total meters does he run a week?","a":"He sprints 3 * 3 = 9 times per week.\nSo he runs 9 * 60 = 540 meters per week.\n#### 540"},
]
def gsm8k_prompt(q):
    p = ""
    for ex in GSM8K_SHOT:
        p += f"Question: {ex['q']}\nAnswer: {ex['a']}\n\n"
    p += f"Question: {q}\nAnswer:"
    return p
def gsm8k_extract(text):
    m = re.search(r"####\s*([\d,]+)", text)
    if m: return int(m.group(1).replace(",", ""))
    m = re.search(r"(?:answer is|equals?)\s*\$?\s*([\d,]+)", text, re.I)
    if m: return int(m.group(1).replace(",", ""))
    nums = re.findall(r"\d+", text)
    return int(nums[-1]) if nums else None
def gsm8k_gt(ans):
    m = re.search(r"####\s*([\d,]+)", ans)
    return int(m.group(1).replace(",", "")) if m else None

def eval_gsm8k(limit, max_tokens=512):
    import pyarrow.ipc as ipc
    with open(GSM8K_ARROW, "rb") as f:
        rows = ipc.open_stream(f).read_all().to_pylist()
    rows = rows[:limit]
    results, correct, no_ans = [], 0, 0
    for i, prob in enumerate(rows):
        q, gt = prob["question"], gsm8k_gt(prob["answer"])
        prompt = gsm8k_prompt(q)
        text, dt, usage, _ = api_complete(prompt, max_tokens=max_tokens, stop=["\n\n\n"])
        pred = gsm8k_extract(text)
        ok = (pred is not None and pred == gt)
        if ok: correct += 1
        if pred is None: no_ans += 1
        results.append({"idx": i, "gt": gt, "pred": pred, "ok": ok, "dt": round(dt,2), "gen": text[:300]})
        print(f"  [{i+1}/{len(rows)}] {'OK' if ok else 'FAIL'} gt={gt} pred={pred} ({dt:.1f}s) | acc={correct}/{i+1}={correct/(i+1)*100:.1f}%")
    acc = correct / len(rows) if rows else 0
    return {"model": "DSV41-1bit-IQ1_S", "task": "gsm8k", "limit": limit, "accuracy": acc,
            "correct": correct, "total": len(rows), "no_answer": no_ans, "prompting": "4-shot-completion",
            "max_tokens": max_tokens, "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "details": results}

# ── MATH ──
MATH500_ARROW = "/nas_data/app.e0031982/.cache/datasets/HuggingFaceH4___math-500/default/0.0.0/6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be/math-500-test.arrow"
MATH_SHOT = [
    {"problem": "What is $\\sqrt[3]{8}$?", "solution": "We have $\\sqrt[3]{8} = 2$ since $2^3 = 8$. The answer is $\\boxed{2}$."},
    {"problem": "Compute $(-3) + 5$.", "solution": "$(-3) + 5 = 2$. The answer is $\\boxed{2}$."},
    {"problem": "What is $10 - 4 \\times 2$?", "solution": "$4 \\times 2 = 8$. $10 - 8 = 2$. The answer is $\\boxed{2}$."},
    {"problem": "If $f(x) = 2x + 1$, what is $f(3)$?", "solution": "$f(3) = 2(3) + 1 = 7$. The answer is $\\boxed{7}$."},
]
def math_prompt(problem):
    p = ""
    for ex in MATH_SHOT:
        p += f"Problem: {ex['problem']}\nSolution: {ex['solution']}\n\n"
    p += f"Problem: {problem}\nSolution:"
    return p
def math_extract_boxed(text):
    idx = text.rfind("\\boxed{")
    if idx < 0:
        m = re.search(r"answer is\s*:?\s*(.+?)(?:\.|\n|$)", text, re.I)
        if m: return m.group(1).strip().strip(".")
        nums = re.findall(r"-?\d+(?:\.\d+)?", text)
        return nums[-1] if nums else None
    start = idx + len("\\boxed{")
    depth, end = 1, start
    while end < len(text) and depth > 0:
        if text[end] == '{': depth += 1
        elif text[end] == '}': depth -= 1
        if depth == 0: break
        end += 1
    return text[start:end].strip() if depth == 0 else None
def math_normalize(ans):
    if ans is None: return None
    ans = str(ans).strip().replace("\\,","").replace("\\ ","").replace(" ","")
    ans = ans.replace("\\text{","").replace("}","").replace("\\left","").replace("\\right","").replace("\\dfrac","\\frac")
    try:
        f = float(ans)
        return str(int(f)) if f == int(f) else str(f)
    except ValueError: return ans

def eval_math(limit, max_tokens=512):
    import pyarrow.ipc as ipc
    with open(MATH500_ARROW, "rb") as f:
        rows = ipc.open_stream(f).read_all().to_pylist()
    rows = rows[:limit]
    results, correct, no_ans = [], 0, 0
    for i, prob in enumerate(rows):
        q, gt = prob["problem"], prob["answer"]
        prompt = math_prompt(q)
        text, dt, _, _ = api_complete(prompt, max_tokens=max_tokens, stop=["\n\n\n"])
        pred = math_extract_boxed(text)
        pn, gn = math_normalize(pred), math_normalize(gt)
        ok = (pn is not None and pn == gn)
        if ok: correct += 1
        if pred is None: no_ans += 1
        results.append({"idx": i, "subject": prob.get("subject",""), "level": prob.get("level",""),
                        "gt": gt, "pred": pred, "pred_norm": pn, "ok": ok, "dt": round(dt,2), "gen": text[:300]})
        print(f"  [{i+1}/{len(rows)}] {'OK' if ok else 'FAIL'} L{prob.get('level','?')} gt={str(gn)[:25]} pred={str(pn)[:25]} ({dt:.1f}s) | acc={correct}/{i+1}={correct/(i+1)*100:.1f}%")
    acc = correct / len(rows) if rows else 0
    return {"model": "DSV41-1bit-IQ1_S", "task": "math-500", "limit": limit, "accuracy": acc,
            "correct": correct, "total": len(rows), "no_answer": no_ans, "prompting": "4-shot-completion",
            "max_tokens": max_tokens, "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "details": results}

# ── HumanEval ──
HUMANEVAL_ARROW = "/home/app.e0031982/.cache/huggingface/datasets/openai___openai_humaneval/openai_humaneval/0.0.0/7dce6050a7d6d172f3cc5c32aa97f52fa1a2e544/openai_humaneval-test.arrow"
def humaneval_extract(generated):
    completion = generated
    for stop in ["\ndef ", "\nclass ", "\n\n\n", "\nif __name__"]:
        idx = completion.find(stop)
        if idx > 0: completion = completion[:idx]
    return completion
def run_test_code(code, test, entry_point, timeout=10):
    full = code + "\n\n" + test + f"\n\ncheck({entry_point})"
    try:
        r = subprocess.run([sys.executable, "-c", full], capture_output=True, timeout=timeout, text=True)
        return r.returncode == 0
    except (subprocess.TimeoutExpired, Exception): return False

def eval_humaneval(limit, max_tokens=512):
    import pyarrow.ipc as ipc
    with open(HUMANEVAL_ARROW, "rb") as f:
        rows = ipc.open_stream(f).read_all().to_pylist()
    rows = rows[:limit]
    results, passed = [], 0
    for i, prob in enumerate(rows):
        prompt = prob["prompt"]
        text, dt, _, _ = api_complete(prompt, max_tokens=max_tokens, stop=["\ndef ", "\nclass ", "\nif __name__"])
        completion = humaneval_extract(text)
        full_code = prompt + completion
        ok = run_test_code(full_code, prob["test"], prob["entry_point"])
        if ok: passed += 1
        results.append({"task_id": prob.get("task_id", f"HumanEval_{i}"), "entry_point": prob["entry_point"],
                        "pass": ok, "gen_time_s": round(dt,2), "completion_length": len(completion)})
        print(f"  [{i+1}/{len(rows)}] {prob.get('task_id','')} {'PASS' if ok else 'FAIL'} ({dt:.1f}s, {len(completion)} chars) | pass@1={passed}/{i+1}={passed/(i+1)*100:.1f}%")
    p1 = passed / len(rows) if rows else 0
    return {"model": "DSV41-1bit-IQ1_S", "task": "humaneval", "limit": limit, "pass_at_1": p1,
            "passed": passed, "total": len(rows), "prompting": "0-shot-completion",
            "max_tokens": max_tokens, "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "details": results}

# ── MBPP ──
MBPP_ARROW = "/home/app.e0031982/.cache/huggingface/datasets/google-research-datasets___mbpp/full/0.0.0/4bb6404fdc6cacfda99d4ac4205087b89d32030c/mbpp-test.arrow"
def mbpp_prompt(problem):
    text = problem["text"]
    tests = "\n".join(problem.get("test_list", []))
    return f"You are an expert Python programmer, and here is your task: {text}\nYour code should pass these tests:\n{tests}\n\n[BEGIN]\n"
def mbpp_extract(generated):
    code = generated
    for stop in ["[END]", "```", "\n\n\n\n"]:
        idx = code.find(stop)
        if idx > 0: code = code[:idx]
    code = re.sub(r"^```python\s*\n?", "", code)
    code = re.sub(r"^```\s*\n?", "", code)
    return code.strip()
def mbpp_run(code, test_list, timeout=10):
    if not test_list: return False
    full = code + "\n\n" + "\n".join(test_list)
    try:
        r = subprocess.run([sys.executable, "-c", full], capture_output=True, timeout=timeout, text=True)
        return r.returncode == 0
    except (subprocess.TimeoutExpired, Exception): return False

def eval_mbpp(limit, max_tokens=512):
    import pyarrow.ipc as ipc
    with open(MBPP_ARROW, "rb") as f:
        rows = ipc.open_stream(f).read_all().to_pylist()
    rows = rows[:limit]
    results, passed = [], 0
    for i, prob in enumerate(rows):
        prompt = mbpp_prompt(prob)
        text, dt, _, _ = api_complete(prompt, max_tokens=max_tokens, stop=["[END]", "\n\n\n\n"])
        code = mbpp_extract(text)
        ok = mbpp_run(code, prob.get("test_list", []))
        if ok: passed += 1
        results.append({"task_id": prob.get("task_id", f"MBPP_{i}"), "pass": ok,
                        "gen_time_s": round(dt,2), "code_length": len(code)})
        print(f"  [{i+1}/{len(rows)}] {prob.get('task_id','')} {'PASS' if ok else 'FAIL'} ({dt:.1f}s, {len(code)} chars) | pass@1={passed}/{i+1}={passed/(i+1)*100:.1f}%")
    p1 = passed / len(rows) if rows else 0
    return {"model": "DSV41-1bit-IQ1_S", "task": "mbpp", "limit": limit, "pass_at_1": p1,
            "passed": passed, "total": len(rows), "prompting": "0-shot-completion",
            "max_tokens": max_tokens, "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "details": results}

# ── MMLU (generation-based, not logit-lens) ──
MMLU_ARROW = "/home/app.e0031982/.cache/huggingface/datasets/cais___mmlu/all/0.0.0/c30699e8356da336a370243923dbaf21066bb9fe/mmlu-test.arrow"
MMLU_LETTERS = ["A","B","C","D"]
MMLU_SHOT = [
    {"q":"What is the capital of France?","choices":["London","Paris","Berlin","Madrid"],"ans":"B"},
    {"q":"Which planet is closest to the Sun?","choices":["Venus","Mercury","Earth","Mars"],"ans":"B"},
    {"q":"What is 2 + 2?","choices":["3","4","5","6"],"ans":"B"},
    {"q":"Water is composed of hydrogen and which other element?","choices":["Carbon","Oxygen","Nitrogen","Helium"],"ans":"B"},
    {"q":"Which language is primarily used for statistical computing?","choices":["Java","Python","R","C++"],"ans":"C"},
]
def mmlu_prompt(question, choices):
    p = "The following are multiple choice questions (with answers).\n\n"
    for ex in MMLU_SHOT:
        p += f"Question: {ex['q']}\n"
        for i, c in enumerate(ex["choices"]): p += f"{MMLU_LETTERS[i]}. {c}\n"
        p += f"Answer: {ex['ans']}\n\n"
    p += f"Question: {question}\n"
    for i, c in enumerate(choices): p += f"{MMLU_LETTERS[i]}. {c}\n"
    p += "Answer:"
    return p
def mmlu_extract(text):
    text = text.strip()
    for L in MMLU_LETTERS:
        if text.startswith(L): return L
    m = re.search(r'\b([A-D])\b', text)
    if m: return m.group(1)
    return None

def eval_mmlu(limit, max_tokens=32):
    import pyarrow.ipc as ipc
    with open(MMLU_ARROW, "rb") as f:
        rows = ipc.open_stream(f).read_all().to_pylist()
    rows = rows[:limit]
    results, correct = [], 0
    for i, row in enumerate(rows):
        q, choices = row["question"], row["choices"]
        gt = MMLU_LETTERS[row["answer"]]
        prompt = mmlu_prompt(q, choices)
        text, dt, _, _ = api_complete(prompt, max_tokens=max_tokens, stop=["\n"])
        pred = mmlu_extract(text)
        ok = (pred == gt)
        if ok: correct += 1
        results.append({"idx": i, "subject": row.get("subject",""), "gt": gt, "pred": pred, "ok": ok, "dt": round(dt,2), "raw": text[:50]})
        print(f"  [{i+1}/{len(rows)}] {'OK' if ok else 'FAIL'} gt={gt} pred={pred} raw={text.strip()[:20]} ({dt:.1f}s) | acc={correct}/{i+1}={correct/(i+1)*100:.1f}%")
    acc = correct / len(rows) if rows else 0
    return {"model": "DSV41-1bit-IQ1_S", "task": "mmlu", "limit": limit, "accuracy": acc,
            "correct": correct, "total": len(rows), "method": "generation_5shot",
            "max_tokens": max_tokens, "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "details": results}

# ── BBH ──
BBH_BASE = "/home/app.e0031982/.cache/huggingface/datasets/lukaemon___bbh"
BBH_SHOT = {
    "boolean_expressions": [
        {"input":"not ( True ) and ( True ) is","target":"False","cot":"not ( True ) = False. False and ( True ) = False. So the answer is False."},
        {"input":"True and not not ( not False ) is","target":"True","cot":"not False = True. not ( True ) = False. not ( False ) = True. True and ( True ) = True. So the answer is True."},
        {"input":"( True or False ) and not ( False ) is","target":"True","cot":"( True or False ) = True. not ( False ) = True. True and True = True. So the answer is True."},
    ],
    "date_understanding": [
        {"input":"Today is April 4, 2005. What is the date one week from today in MM/DD/YYYY?","target":"04/11/2005","cot":"Today is 04/04/2005. One week later is 04/11/2005. So the answer is 04/11/2005."},
        {"input":"Today is December 25, 2008. What is the date 10 days ago in MM/DD/YYYY?","target":"12/15/2008","cot":"Today is 12/25/2008. 10 days ago is 12/15/2008. So the answer is 12/15/2008."},
        {"input":"Yesterday was 12/31/2020. What is today in MM/DD/YYYY?","target":"01/01/2021","cot":"Yesterday was 12/31/2020. Today is 01/01/2021. So the answer is 01/01/2021."},
    ],
    "multistep_arithmetic_two": [
        {"input":"((-3 + 4) * (2 + 1)) =","target":"3","cot":"(-3 + 4) = 1. (2 + 1) = 3. 1 * 3 = 3. So the answer is 3."},
        {"input":"((2 * 3) + (4 - 1)) =","target":"9","cot":"(2 * 3) = 6. (4 - 1) = 3. 6 + 3 = 9. So the answer is 9."},
        {"input":"((5 - 2) * (3 + 2)) =","target":"15","cot":"(5 - 2) = 3. (3 + 2) = 5. 3 * 5 = 15. So the answer is 15."},
    ],
}
def bbh_prompt(subtask, question):
    p = ""
    for ex in BBH_SHOT[subtask]:
        p += f"Q: {ex['input']}\nA: {ex['cot']}\n\n"
    p += f"Q: {question}\nA:"
    return p
def bbh_extract(text, subtask):
    m = re.search(r"answer is\s*:?\s*(.+?)(?:\.|\n|$)", text, re.I)
    if m:
        ans = m.group(1).strip().strip(".")
        if subtask == "boolean_expressions":
            if "true" in ans.lower(): return "True"
            if "false" in ans.lower(): return "False"
        return ans
    if subtask == "boolean_expressions":
        t = text.strip().lower()
        if "true" in t and "false" not in t: return "True"
        if "false" in t and "true" not in t: return "False"
    nums = re.findall(r"-?\d+(?:\.\d+)?", text)
    return nums[-1] if nums else None
def bbh_normalize(ans, subtask):
    if ans is None: return None
    ans = str(ans).strip().strip(".")
    if subtask == "boolean_expressions":
        if "true" in ans.lower(): return "True"
        if "false" in ans.lower(): return "False"
    if subtask == "multistep_arithmetic_two":
        try: return str(int(float(ans)))
        except (ValueError, TypeError): return ans
    return ans

def eval_bbh(limit, max_tokens=256, subtasks=None):
    import pyarrow.ipc as ipc
    subtasks = subtasks or ["boolean_expressions"]
    all_results = {}
    for subtask in subtasks:
        arrow_path = f"{BBH_BASE}/{subtask}/0.0.0/982bb89fd79532a8ac676a61fc42eb1aeec63f99/bbh-test.arrow"
        with open(arrow_path, "rb") as f:
            rows = ipc.open_stream(f).read_all().to_pylist()
        rows = rows[:limit]
        results, correct = [], 0
        for i, prob in enumerate(rows):
            q, gt = prob["input"], prob["target"]
            prompt = bbh_prompt(subtask, q)
            text, dt, _, _ = api_complete(prompt, max_tokens=max_tokens, stop=["\n\n\n"])
            pred = bbh_extract(text, subtask)
            pn, gn = bbh_normalize(pred, subtask), bbh_normalize(gt, subtask)
            ok = (pn is not None and pn == gn)
            if ok: correct += 1
            results.append({"idx": i, "input": q[:200], "gt": gt, "pred": pred, "pred_norm": pn, "ok": ok, "dt": round(dt,2), "gen": text[:200]})
            print(f"  [{subtask} {i+1}/{len(rows)}] {'OK' if ok else 'FAIL'} gt={gn} pred={pn} ({dt:.1f}s) | acc={correct}/{i+1}={correct/(i+1)*100:.1f}%")
        acc = correct / len(rows) if rows else 0
        all_results[subtask] = {"accuracy": acc, "correct": correct, "total": len(rows), "limit": limit, "details": results}
    tc = sum(r["correct"] for r in all_results.values())
    tp = sum(r["total"] for r in all_results.values())
    overall = tc / tp if tp else 0
    return {"model": "DSV41-1bit-IQ1_S", "task": "bbh", "subtasks": subtasks, "limit": limit,
            "overall_accuracy": overall,
            "per_subtask": {st: {"accuracy": r["accuracy"], "correct": r["correct"], "total": r["total"]} for st, r in all_results.items()},
            "max_tokens": max_tokens, "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "full_details": all_results}

TASKS = {
    "gsm8k": (eval_gsm8k, 512),
    "math": (eval_math, 512),
    "humaneval": (eval_humaneval, 512),
    "mbpp": (eval_mbpp, 512),
    "mmlu": (eval_mmlu, 32),
    "bbh": (eval_bbh, 256),
}

def main():
    global ENDPOINT, MODEL
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", default="all")
    ap.add_argument("--endpoint", default="http://127.0.0.1:8188")
    ap.add_argument("--model", default="dsv41")
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--subtasks", default=None, help="comma-separated BBH subtasks (default: boolean_expressions)")
    args = ap.parse_args()
    ENDPOINT = args.endpoint
    MODEL = args.model
    subtasks = args.subtasks.split(",") if args.subtasks else None
    tasks = list(TASKS.keys()) if args.task == "all" else [args.task]
    for task in tasks:
        fn, mt = TASKS[task]
        print(f"\n{'='*60}")
        print(f"[{time.strftime('%H:%M:%S')}] TASK={task} limit={args.limit} max_tokens={mt}")
        print(f"{'='*60}")
        try:
            summary = fn(args.limit, max_tokens=mt, subtasks=subtasks) if task == "bbh" else fn(args.limit, max_tokens=mt)
        except Exception as e:
            print(f"  ERROR: {e}")
            import traceback; traceback.print_exc()
            summary = {"model": "DSV41-1bit-IQ1_S", "task": task, "error": str(e)}
        outdir = os.path.join(RESULTS_BASE, f"dsv41_1bit_{task}")
        os.makedirs(outdir, exist_ok=True)
        with open(os.path.join(outdir, "results.json"), "w") as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        print(f"  Saved → {outdir}/results.json")

if __name__ == "__main__":
    main()
