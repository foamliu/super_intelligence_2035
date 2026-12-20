#!/usr/bin/env python3
"""
MiniCPM5-2B L2 Reference Eval via llama.cpp (llama-server API).
Replaces HF transformers with llama-server for much faster CPU generation.
MiniCPM5-2B is a dense transformer -> llama.cpp generation works correctly.
6 tasks: GSM8K / MATH / HumanEval / MBPP / BBH(boolean_expressions) / MMLU.
"""
import argparse, json, os, re, subprocess, sys, time, urllib.request
import pyarrow.ipc as ipc

def llm_complete(base_url, prompt, n_predict=256, temperature=0, top_k=1, seed=1234, stop=None):
    data = json.dumps({
        "prompt": prompt, "n_predict": n_predict,
        "temperature": temperature, "top_k": top_k, "seed": seed,
        "stop": stop or [], "stream": False,
    }).encode()
    req = urllib.request.Request(f"{base_url}/completion", data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as resp:
        return json.loads(resp.read())["content"]

def load_arrow(path, limit=None):
    with open(path, "rb") as f:
        reader = ipc.open_stream(f)
        table = reader.read_all()
    rows = table.to_pylist()
    return rows[:limit] if limit else rows

# ===== GSM8K =====
GSM8K_ARROW = "/nas_train/app.e0031982/hf_cache/openai___gsm8k/main/0.0.0/740312add88f781978c0658806c59bc2815b9866/gsm8k-test.arrow"
GSM8K_FS = [
    {"q":"Janet's ducks lay 16 eggs per day. She eats three for breakfast every morning and bakes muffins for her friends every day with four. She sells the remainder at the farmers' market daily for $2 per fresh duck egg. How much in dollars does she make every day at the farmers' market?","a":"Janet sells 16 - 3 - 4 = 9 duck eggs a day.\nShe makes 9 * 2 = $18 every day at the farmers' market.\n#### 18"},
    {"q":"A robe takes 2 bolts of blue fiber and half that much white fiber. How many bolts in total does it take?","a":"It takes 2/2 = 1 bolt of white fiber.\nSo the total amount of bolts is 2 + 1 = 3 bolts.\n#### 3"},
    {"q":"Josh decides to try flipping a house. He buys a house for $80,000 and then puts in $50,000 in repairs. This increased the value of the house by 150%. How much profit did he make?","a":"The cost of the house and repairs came out to 80,000 + 50,000 = 130,000.\nHe increased the value by 80,000 * 1.5 = 120,000.\nThe new value is 120,000 + 80,000 = 200,000.\nProfit = 200,000 - 130,000 = 70,000.\n#### 70000"},
    {"q":"James decides to run 3 sprints 3 times a week. He runs 60 meters each sprint. How many total meters does he run a week?","a":"He sprints 3 * 3 = 9 times per week.\nSo he runs 9 * 60 = 540 meters per week.\n#### 540"},
]
def gsm8k_prompt(q):
    p = "".join(f"Question: {ex['q']}\nAnswer: {ex['a']}\n\n" for ex in GSM8K_FS)
    return p + f"Question: {q}\nAnswer:"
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

def eval_gsm8k(base_url, limit, outdir):
    print(f"\n{'='*60}\n[{time.strftime('%H:%M:%S')}] GSM8K (4-shot, llama.cpp)\n{'='*60}")
    problems = load_arrow(GSM8K_ARROW, limit)
    results, correct, no_ans = [], 0, 0
    total = len(problems)
    for i, prob in enumerate(problems):
        q, gt = prob["question"], gsm8k_gt(prob["answer"])
        t0 = time.time()
        gen = llm_complete(base_url, gsm8k_prompt(q), n_predict=256, stop=["\n\nQuestion:", "\n\n\n"])
        dt = time.time() - t0
        pred = gsm8k_extract(gen)
        ok = (pred is not None and pred == gt)
        if ok: correct += 1
        if pred is None: no_ans += 1
        results.append({"idx": i, "gt": gt, "pred": pred, "ok": ok, "dt": round(dt, 2), "gen": gen[:200]})
        print(f"  [{i+1}/{total}] {'ok' if ok else 'X'} gt={gt} pred={pred} ({dt:.1f}s) | acc={correct}/{i+1}={correct/(i+1)*100:.1f}%")
    acc = correct / total if total else 0
    json.dump({"model":"MiniCPM5-2B","task":"gsm8k","limit":limit,"accuracy":acc,"correct":correct,"total":total,"no_answer":no_ans,"prompting":"4-shot","backend":"llama.cpp","timestamp":time.strftime("%Y-%m-%d %H:%M:%S"),"details":results}, open(os.path.join(outdir,"results.json"),"w"), indent=2, ensure_ascii=False)
    print(f"  GSM8K acc={correct}/{total}={acc*100:.1f}%")
    return acc

# ===== MATH =====
MATH_ARROW = "/nas_train/app.e0031982/hf_cache/HuggingFaceH4___math-500/default/0.0.0/6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be/math-500-test.arrow"
MATH_FS = [
    {"problem":"What is $\\sqrt[3]{8}$?","solution":"We have $\\sqrt[3]{8} = 2$ since $2^3 = 8$. The answer is $\\boxed{2}$."},
    {"problem":"Compute $(-3) + 5$.","solution":"$(-3) + 5 = 2$. The answer is $\\boxed{2}$."},
    {"problem":"What is $10 - 4 \\times 2$?","solution":"$4 \\times 2 = 8$. $10 - 8 = 2$. The answer is $\\boxed{2}$."},
    {"problem":"If $f(x) = 2x + 1$, what is $f(3)$?","solution":"$f(3) = 2(3) + 1 = 7$. The answer is $\\boxed{7}$."},
]
def math_prompt(problem):
    p = "".join(f"Problem: {ex['problem']}\nSolution: {ex['solution']}\n\n" for ex in MATH_FS)
    return p + f"Problem: {problem}\nSolution:"
def math_extract(text):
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
def math_norm(ans):
    if ans is None: return None
    ans = str(ans).strip().replace("\\,","").replace("\\ ","").replace(" ","")
    ans = ans.replace("\\text{","").replace("}","").replace("\\left","").replace("\\right","").replace("\\dfrac","\\frac")
    try:
        f = float(ans)
        return str(int(f)) if f == int(f) else str(f)
    except ValueError: return ans

def eval_math(base_url, limit, outdir):
    print(f"\n{'='*60}\n[{time.strftime('%H:%M:%S')}] MATH-500 (4-shot, llama.cpp)\n{'='*60}")
    problems = load_arrow(MATH_ARROW, limit)
    results, correct, no_ans = [], 0, 0
    total = len(problems)
    for i, prob in enumerate(problems):
        q, gt = prob["problem"], prob["answer"]
        t0 = time.time()
        gen = llm_complete(base_url, math_prompt(q), n_predict=256, stop=["\n\nProblem:", "\n\n\n"])
        dt = time.time() - t0
        pred = math_extract(gen)
        pn, gn = math_norm(pred), math_norm(gt)
        ok = (pn is not None and pn == gn)
        if ok: correct += 1
        if pred is None: no_ans += 1
        results.append({"idx":i,"gt":gt,"pred":pred,"pred_norm":pn,"ok":ok,"dt":round(dt,2),"gen":gen[:300]})
        print(f"  [{i+1}/{total}] {'OK' if ok else 'X'} gt={str(gn)[:20]} pred={str(pn)[:20]} ({dt:.1f}s) | acc={correct}/{i+1}={correct/(i+1)*100:.1f}%")
    acc = correct / total if total else 0
    json.dump({"model":"MiniCPM5-2B","task":"math-500","limit":limit,"accuracy":acc,"correct":correct,"total":total,"no_answer":no_ans,"prompting":"4-shot","backend":"llama.cpp","timestamp":time.strftime("%Y-%m-%d %H:%M:%S"),"details":results}, open(os.path.join(outdir,"results.json"),"w"), indent=2, ensure_ascii=False)
    print(f"  MATH-500 acc={correct}/{total}={acc*100:.1f}%")
    return acc

# ===== HumanEval =====
HUMANEVAL_ARROW = "/nas_train/app.e0031982/hf_cache/openai___openai_humaneval/openai_humaneval/0.0.0/7dce6050a7d6d172f3cc5c32aa97f52fa1a2e544/openai_humaneval-test.arrow"
def humaneval_extract(gen):
    c = gen
    for s in ["\ndef ", "\nclass ", "\n\n\n", "\nif __name__"]:
        idx = c.find(s)
        if idx > 0: c = c[:idx]
    return c
def run_test(code, test, entry_point, timeout=10):
    full = code + "\n\n" + test + f"\n\ncheck({entry_point})"
    try:
        r = subprocess.run([sys.executable, "-c", full], capture_output=True, timeout=timeout, text=True)
        return r.returncode == 0
    except: return False

def eval_humaneval(base_url, limit, outdir):
    print(f"\n{'='*60}\n[{time.strftime('%H:%M:%S')}] HumanEval (0-shot, llama.cpp)\n{'='*60}")
    problems = load_arrow(HUMANEVAL_ARROW, limit)
    results, passed = [], 0
    total = len(problems)
    for i, prob in enumerate(problems):
        prompt, ep, test = prob["prompt"], prob["entry_point"], prob["test"]
        t0 = time.time()
        gen = llm_complete(base_url, prompt, n_predict=256, stop=["\ndef ", "\nclass ", "\nif __name__"])
        dt = time.time() - t0
        comp = humaneval_extract(gen)
        ok = run_test(prompt + comp, test, ep)
        if ok: passed += 1
        results.append({"task_id":prob.get("task_id",f"HumanEval_{i}"),"pass":ok,"gen_time_s":round(dt,2),"completion_length":len(comp)})
        print(f"  [{i+1}/{total}] {'PASS' if ok else 'FAIL'} ({dt:.1f}s, {len(comp)} chars) | pass@1={passed}/{i+1}={passed/(i+1)*100:.1f}%")
    p1 = passed / total if total else 0
    json.dump({"model":"MiniCPM5-2B","task":"humaneval","limit":limit,"pass_at_1":p1,"passed":passed,"total":total,"backend":"llama.cpp","timestamp":time.strftime("%Y-%m-%d %H:%M:%S"),"details":results}, open(os.path.join(outdir,"results.json"),"w"), indent=2, ensure_ascii=False)
    print(f"  HumanEval pass@1={passed}/{total}={p1*100:.1f}%")
    return p1

# ===== MBPP =====
MBPP_ARROW = "/nas_train/app.e0031982/hf_cache/google-research-datasets___mbpp/full/0.0.0/4bb6404fdc6cacfda99d4ac4205087b89d32030c/mbpp-test.arrow"
def mbpp_prompt(prob):
    tests = "\n".join(prob.get("test_list", []))
    return f"You are an expert Python programmer, and here is your task: {prob['text']}\nYour code should pass these tests:\n{tests}\n\n[BEGIN]\n"
def mbpp_extract(gen):
    code = gen
    for s in ["[END]", "```", "\n\n\n\n"]:
        idx = code.find(s)
        if idx > 0: code = code[:idx]
    code = re.sub(r"^```python\s*\n?", "", code)
    code = re.sub(r"^```\s*\n?", "", code)
    return code.strip()
def mbpp_run(code, test_list, timeout=10):
    if not test_list: return False
    try:
        r = subprocess.run([sys.executable, "-c", code + "\n\n" + "\n".join(test_list)], capture_output=True, timeout=timeout, text=True)
        return r.returncode == 0
    except: return False

def eval_mbpp(base_url, limit, outdir):
    print(f"\n{'='*60}\n[{time.strftime('%H:%M:%S')}] MBPP (0-shot, llama.cpp)\n{'='*60}")
    problems = load_arrow(MBPP_ARROW, limit)
    results, passed = [], 0
    total = len(problems)
    for i, prob in enumerate(problems):
        tl = prob.get("test_list", [])
        tid = prob.get("task_id", f"MBPP_{i}")
        t0 = time.time()
        gen = llm_complete(base_url, mbpp_prompt(prob), n_predict=256, stop=["[END]"])
        dt = time.time() - t0
        code = mbpp_extract(gen)
        ok = mbpp_run(code, tl)
        if ok: passed += 1
        results.append({"task_id":tid,"pass":ok,"gen_time_s":round(dt,2),"code_length":len(code)})
        print(f"  [{i+1}/{total}] {tid} {'PASS' if ok else 'FAIL'} ({dt:.1f}s, {len(code)} chars) | pass@1={passed}/{i+1}={passed/(i+1)*100:.1f}%")
    p1 = passed / total if total else 0
    json.dump({"model":"MiniCPM5-2B","task":"mbpp","limit":limit,"pass_at_1":p1,"passed":passed,"total":total,"backend":"llama.cpp","timestamp":time.strftime("%Y-%m-%d %H:%M:%S"),"details":results}, open(os.path.join(outdir,"results.json"),"w"), indent=2, ensure_ascii=False)
    print(f"  MBPP pass@1={passed}/{total}={p1*100:.1f}%")
    return p1

# ===== BBH =====
BBH_BASE = "/nas_train/app.e0031982/hf_cache/lukaemon___bbh"
BBH_FS = {
    "boolean_expressions": [
        {"input":"not ( True ) and ( True ) is","target":"False","cot":"not ( True ) = False. False and ( True ) = False. So the answer is False."},
        {"input":"True and not not ( not False ) is","target":"True","cot":"not False = True. not ( True ) = False. not ( False ) = True. True and ( True ) = True. So the answer is True."},
        {"input":"( True or False ) and not ( False ) is","target":"True","cot":"( True or False ) = True. not ( False ) = True. True and True = True. So the answer is True."},
    ],
}
def bbh_prompt(subtask, q):
    p = "".join(f"Q: {ex['input']}\nA: {ex['cot']}\n\n" for ex in BBH_FS[subtask])
    return p + f"Q: {q}\nA:"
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
def bbh_norm(ans, subtask):
    if ans is None: return None
    ans = str(ans).strip().strip(".")
    if subtask == "boolean_expressions":
        if "true" in ans.lower(): return "True"
        if "false" in ans.lower(): return "False"
    return ans

def eval_bbh(base_url, limit, outdir, subtask="boolean_expressions"):
    print(f"\n{'='*60}\n[{time.strftime('%H:%M:%S')}] BBH/{subtask} (3-shot CoT, llama.cpp)\n{'='*60}")
    arrow = f"{BBH_BASE}/{subtask}/0.0.0/982bb89fd79532a8ac676a61fc42eb1aeec63f99/bbh-test.arrow"
    problems = load_arrow(arrow, limit)
    results, correct = [], 0
    total = len(problems)
    for i, prob in enumerate(problems):
        q, gt = prob["input"], prob["target"]
        t0 = time.time()
        gen = llm_complete(base_url, bbh_prompt(subtask, q), n_predict=128, stop=["\n\nQ:", "\n\n\n"])
        dt = time.time() - t0
        pred = bbh_extract(gen, subtask)
        pn, gn = bbh_norm(pred, subtask), bbh_norm(gt, subtask)
        ok = (pn is not None and pn == gn)
        if ok: correct += 1
        results.append({"idx":i,"gt":gt,"pred":pn,"ok":ok,"dt":round(dt,2),"gen":gen[:200]})
        print(f"  [{i+1}/{total}] {'OK' if ok else 'X'} gt={gt} pred={pn} ({dt:.1f}s) | acc={correct}/{i+1}={correct/(i+1)*100:.1f}%")
    acc = correct / total if total else 0
    json.dump({"model":"MiniCPM5-2B","task":"bbh","subtasks":[subtask],"limit":limit,"overall_accuracy":acc,"per_subtask":{subtask:{"accuracy":acc,"correct":correct,"total":total}},"backend":"llama.cpp","timestamp":time.strftime("%Y-%m-%d %H:%M:%S"),"full_details":{subtask:results}}, open(os.path.join(outdir,"results.json"),"w"), indent=2, ensure_ascii=False)
    print(f"  BBH/{subtask} acc={correct}/{total}={acc*100:.1f}%")
    return acc

# ===== MMLU =====
MMLU_ARROW = "/nas_train/app.e0031982/hf_cache/cais___mmlu/all/0.0.0/c30699e8356da336a370243923dbaf21066bb9fe/mmlu-test.arrow"
LETTERS = ["A","B","C","D"]
MMLU_FS = [
    {"q":"What is the capital of France?","choices":["London","Paris","Berlin","Madrid"],"ans":"B"},
    {"q":"Which planet is closest to the Sun?","choices":["Venus","Mercury","Earth","Mars"],"ans":"B"},
    {"q":"What is 2 + 2?","choices":["3","4","5","6"],"ans":"B"},
    {"q":"Water is composed of hydrogen and which other element?","choices":["Carbon","Oxygen","Nitrogen","Helium"],"ans":"B"},
    {"q":"Which language is primarily used for statistical computing?","choices":["Java","Python","R","C++"],"ans":"C"},
]
def mmlu_prompt(q, choices):
    p = "The following are multiple choice questions (with answers).\n\n"
    for ex in MMLU_FS:
        p += f"Question: {ex['q']}\n"
        for i, c in enumerate(ex["choices"]): p += f"{LETTERS[i]}. {c}\n"
        p += f"Answer: {ex['ans']}\n\n"
    p += f"Question: {q}\n"
    for i, c in enumerate(choices): p += f"{LETTERS[i]}. {c}\n"
    return p + "Answer:"

def eval_mmlu(base_url, limit, outdir):
    print(f"\n{'='*60}\n[{time.strftime('%H:%M:%S')}] MMLU (5-shot, llama.cpp generation)\n{'='*60}")
    rows = load_arrow(MMLU_ARROW, limit)
    results, correct = [], 0
    total = len(rows)
    for i, row in enumerate(rows):
        q, choices = row["question"], row["choices"]
        gt = LETTERS[row["answer"]]
        t0 = time.time()
        gen = llm_complete(base_url, mmlu_prompt(q, choices), n_predict=2, stop=["\n"])
        dt = time.time() - t0
        gs = gen.strip()
        pred = gs[0].upper() if gs and gs[0].upper() in LETTERS else "?"
        ok = (pred == gt)
        if ok: correct += 1
        results.append({"idx":i,"gt":gt,"pred":pred,"ok":ok,"dt":round(dt,2),"gen":gen[:20]})
        print(f"  [{i+1}/{total}] {'OK' if ok else 'X'} gt={gt} pred={pred} ({dt:.1f}s) | acc={correct}/{i+1}={correct/(i+1)*100:.1f}%")
    acc = correct / total if total else 0
    json.dump({"model":"MiniCPM5-2B","task":"mmlu","limit":limit,"accuracy":acc,"correct":correct,"total":total,"method":"generation_5shot","backend":"llama.cpp","timestamp":time.strftime("%Y-%m-%d %H:%M:%S"),"details":results}, open(os.path.join(outdir,"results.json"),"w"), indent=2, ensure_ascii=False)
    print(f"  MMLU acc={correct}/{total}={acc*100:.1f}%")
    return acc

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8192")
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--outdir", default="/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/lm_eval_results/minicpm5_2b_ref/llamacpp_l2_6set")
    args = ap.parse_args()
    base = args.outdir
    tasks = [("gsm8k",eval_gsm8k),("math",eval_math),("humaneval",eval_humaneval),("mbpp",eval_mbpp),("bbh",eval_bbh),("mmlu",eval_mmlu)]
    results = {}
    for name, fn in tasks:
        outdir = os.path.join(base, name)
        os.makedirs(outdir, exist_ok=True)
        rj = os.path.join(outdir, "results.json")
        if os.path.exists(rj):
            print(f"\n[{time.strftime('%H:%M:%S')}] [skip] {name} already done")
            d = json.load(open(rj))
            results[name] = d.get("overall_accuracy") if name=="bbh" else (d.get("pass_at_1") or d.get("accuracy"))
            continue
        try:
            results[name] = fn(args.base_url, args.limit, outdir)
        except Exception as e:
            print(f"  ERROR in {name}: {e}")
            import traceback; traceback.print_exc()
            results[name] = None
    print(f"\n{'='*60}\n[{time.strftime('%H:%M:%S')}] L2 Summary (llama.cpp, limit={args.limit})\n{'='*60}")
    vals = []
    for name in ["gsm8k","math","humaneval","mbpp","bbh","mmlu"]:
        v = results.get(name)
        if v is not None:
            vals.append(v)
            print(f"  {name:12s}: {v*100:.1f}%")
        else:
            print(f"  {name:12s}: MISSING")
    l2_avg = sum(vals)/len(vals) if vals else None
    print(f"  {'L2 Avg':12s}: {l2_avg*100:.2f}%" if l2_avg else "  L2 Avg: MISSING")
    json.dump({"l2_avg":l2_avg,"results":results,"backend":"llama.cpp","limit":args.limit}, open(os.path.join(base,"l2_summary.json"),"w"), indent=2, ensure_ascii=False)

if __name__ == "__main__":
    main()
