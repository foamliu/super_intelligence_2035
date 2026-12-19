import json, os, re, sys, random
os.environ['https_proxy'] = 'http://172.19.92.25:13128'
os.environ['http_proxy'] = 'http://172.19.92.25:13128'
os.environ['HF_HUB_ENABLE_HF_TRANSFER'] = '0'

from datasets import load_dataset

random.seed(42)
RUN_DIR = os.path.dirname(os.path.abspath(__file__))

ds = load_dataset('nvidia/OpenMathInstruct-2', split='train_1M', streaming=True)

gsm8k_items = []
math_items = []
count = 0
for ex in ds:
    count += 1
    src = ex.get('problem_source', '')
    problem = ex.get('problem', '').strip()
    solution = ex.get('generated_solution', '').strip()
    answer = ex.get('expected_answer', '').strip()
    if not problem or not solution or not answer:
        continue
    if len(solution) > 3000:
        continue

    if 'gsm8k' in src:
        sol = solution.rstrip()
        if f'#### {answer}' not in sol:
            if sol.endswith(answer):
                sol = sol[:-len(answer)].rstrip()
            sol = sol + f'\n#### {answer}'
        gsm8k_items.append({
            'messages': [
                {'role': 'user', 'content': f'Question: {problem}\nAnswer:'},
                {'role': 'assistant', 'content': sol}
            ]
        })
    elif 'math' in src:
        sol = solution.rstrip()
        if f'\\boxed{{{answer}}}' not in sol:
            if not re.search(r'\\boxed', sol):
                sol = sol + f'\nThe answer is $\\boxed{{{answer}}}$.'
        math_items.append({
            'messages': [
                {'role': 'user', 'content': f'Problem: {problem}\nSolution:'},
                {'role': 'assistant', 'content': sol}
            ]
        })

    if len(gsm8k_items) >= 15000 and len(math_items) >= 35000:
        break
    if count % 100000 == 0:
        print(f'[{count}] gsm8k={len(gsm8k_items)} math={len(math_items)}', flush=True)

random.shuffle(gsm8k_items)
random.shuffle(math_items)

selected = gsm8k_items[:15000] + math_items[:35000]
random.shuffle(selected)

outpath = os.path.join(RUN_DIR, 'sft_openmath2_50k.jsonl')
with open(outpath, 'w') as f:
    for item in selected:
        f.write(json.dumps(item, ensure_ascii=False) + '\n')

print(f'Done: {len(selected)} examples -> {outpath}')
print(f'  gsm8k-sourced: {sum(1 for x in selected if "Question:" in x["messages"][0]["content"])}')
print(f'  math-sourced:  {sum(1 for x in selected if "Problem:" in x["messages"][0]["content"])}')
