#!/usr/bin/env python3
"""
SWE-bench Verified Mini (50) direct-prediction eval for DS-V4.1 1-bit.

Approach:
  1. For each instance, send problem_statement + repo file listing to model
  2. Model produces a unified diff patch
  3. Apply patch to Docker container, run swebench evaluation

Usage:
  python3 direct_pred_eval.py --endpoint http://127.0.0.1:8188
"""
import argparse, json, os, re, subprocess, sys, time, uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENRICHED = Path("/nas_data/app.e0031982/code/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/harness/swebench_verified_full/enriched_500.json")
MINI_IDS = [
    "django__django-11790","django__django-11815","django__django-11848","django__django-11880",
    "django__django-11885","django__django-11951","django__django-11964","django__django-11999",
    "django__django-12039","django__django-12050","django__django-12143","django__django-12155",
    "django__django-12193","django__django-12209","django__django-12262","django__django-12273",
    "django__django-12276","django__django-12304","django__django-12308","django__django-12325",
    "django__django-12406","django__django-12708","django__django-12713","django__django-12774",
    "django__django-9296","sphinx-doc__sphinx-10323","sphinx-doc__sphinx-10435","sphinx-doc__sphinx-10466",
    "sphinx-doc__sphinx-10673","sphinx-doc__sphinx-11510","sphinx-doc__sphinx-7590","sphinx-doc__sphinx-7748",
    "sphinx-doc__sphinx-7757","sphinx-doc__sphinx-7985","sphinx-doc__sphinx-8035","sphinx-doc__sphinx-8056",
    "sphinx-doc__sphinx-8265","sphinx-doc__sphinx-8269","sphinx-doc__sphinx-8475","sphinx-doc__sphinx-8548",
    "sphinx-doc__sphinx-8551","sphinx-doc__sphinx-8638","sphinx-doc__sphinx-8721","sphinx-doc__sphinx-9229",
    "sphinx-doc__sphinx-9230","sphinx-doc__sphinx-9281","sphinx-doc__sphinx-9320","sphinx-doc__sphinx-9367",
    "sphinx-doc__sphinx-9461","sphinx-doc__sphinx-9698",
]
OUTDIR = HERE / "results_direct"
PRED_DIR = OUTDIR / "predictions"

PROMPT_TEMPLATE = """You are an expert software engineer. You need to fix a GitHub issue in the repository below.

## Repository
{repo}

## Issue
{problem_statement}

## Instructions
1. Analyze the issue carefully
2. Identify the root cause
3. Produce a minimal patch to fix the issue

Output your patch as a unified diff. The patch should be in the exact format that `git apply` can apply.
Use this format:

```diff
diff --git a/path/to/file b/path/to/file
--- a/path/to/file
+++ b/path/to/file
@@ -line,count +line,count @@
 context line
-removed line
+added line
 context line
```

Output ONLY the diff, no explanations."""

def api_chat(messages, endpoint, max_tokens=4096, timeout=300):
    import urllib.request
    body = {
        "model": "dsv41",
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0,
    }
    req = urllib.request.Request(
        f"{endpoint}/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        d = json.loads(resp.read())
    dt = time.time() - t0
    text = d["choices"][0]["message"].get("content", "")
    finish = d["choices"][0].get("finish_reason", "")
    usage = d.get("usage", {})
    return text, dt, finish, usage

def extract_diff(text):
    # Try ```diff ... ``` block
    m = re.search(r"```diff\s*\n(.*?)```", text, re.DOTALL)
    if m:
        return m.group(1).strip()
    # Try ``` ... ``` block
    m = re.search(r"```\s*\n(.*?)```", text, re.DOTALL)
    if m:
        content = m.group(1).strip()
        if content.startswith("diff --git") or content.startswith("---"):
            return content
    # Try raw diff starting with 'diff --git' or '---'
    m = re.search(r"^(diff --git.*|---\s.*)", text, re.MULTILINE)
    if m:
        start = m.start()
        return text[start:].strip()
    return text.strip()

def get_repo_file_list(image, max_files=50):
    """Get a brief file listing from the container."""
    container_name = f"swe-list-{uuid.uuid4().hex[:6]}"
    r = subprocess.run(
        ["docker", "run", "--rm", "--name", container_name, image,
         "bash", "-c", "cd /testbed && git log --oneline -3 && echo '---' && find . -name '*.py' -not -path './.git/*' | head -30 && echo '---' && ls -la"],
        capture_output=True, text=True, timeout=60
    )
    return r.stdout[:3000]

def apply_and_eval(instance, patch_text, pred_dir):
    """Apply patch in container and run swebench evaluation."""
    iid = instance["instance_id"]
    image = instance["image"]

    if not patch_text or not patch_text.strip():
        return {"resolved": False, "error": "empty patch"}

    pred_file = pred_dir / f"{iid}.json"
    pred_data = [{"instance_id": iid, "model_patch": patch_text}]
    pred_file.write_text(json.dumps(pred_data))

    log_file = pred_dir / f"{iid}.eval.log"
    run_id = f"direct_{iid.replace('/', '_')}"

    cmd = [
        sys.executable, "-m", "swebench.harness.run_evaluation",
        "--predictions_path", str(pred_file),
        "--max_workers", "1",
        "--instance_ids", iid,
        "--run_id", run_id,
        "--timeout", "900",
    ]

    try:
        with open(log_file, "w") as f:
            r = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, timeout=1200)
    except subprocess.TimeoutExpired:
        return {"resolved": False, "error": "eval timeout"}

    # Check report
    reports_dir = Path(f"/tmp/{run_id}")
    resolved = False
    report_data = {}
    for rf in reports_dir.glob("*.json"):
        try:
            rd = json.loads(rf.read_text())
            if rd.get("instance_id") == iid:
                resolved = rd.get("resolved", False)
                report_data = rd
                break
        except Exception:
            pass

    return {"resolved": resolved, "eval_report": report_data, "eval_log": str(log_file)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--endpoint", default="http://127.0.0.1:8188")
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--start-from", type=int, default=0)
    ap.add_argument("--skip-eval", action="store_true")
    args = ap.parse_args()

    OUTDIR.mkdir(parents=True, exist_ok=True)
    PRED_DIR.mkdir(parents=True, exist_ok=True)

    enriched = json.loads(ENRICHED.read_text())
    by_id = {x["instance_id"]: x for x in enriched}

    ids = MINI_IDS[args.start_from:args.start_from + args.limit]

    # Resume support
    summary_file = OUTDIR / "summary.json"
    if summary_file.exists():
        all_results = json.loads(summary_file.read_text())
        done_ids = {r["instance_id"] for r in all_results}
    else:
        all_results = []
        done_ids = set()

    for i, iid in enumerate(ids):
        if iid in done_ids:
            print(f"[{i+1}/{len(ids)}] SKIP {iid} (already done)")
            continue

        inst = by_id.get(iid)
        if not inst:
            print(f"[{i+1}/{len(ids)}] SKIP {iid} (not found)")
            continue

        print(f"[{i+1}/{len(ids)}] {iid} generating patch...", flush=True)
        t0 = time.time()

        # Get brief repo context
        try:
            repo_info = get_repo_file_list(inst["image"])
        except Exception as e:
            repo_info = f"(failed to get repo info: {e})"

        messages = [
            {"role": "user", "content": PROMPT_TEMPLATE.format(
                repo=f"{inst['repo']} @ {inst['base_commit'][:8]}\n{repo_info}",
                problem_statement=inst["problem_statement"]
            )}
        ]

        try:
            text, dt, finish, usage = api_chat(messages, args.endpoint, max_tokens=4096, timeout=300)
        except Exception as e:
            print(f"  -> API error: {e}")
            result = {"instance_id": iid, "resolved": False, "error": f"api: {e}",
                      "patch": "", "patch_len": 0, "wall": 0, "tokens": {}}
            all_results.append(result)
            summary_file.write_text(json.dumps(all_results, indent=2, ensure_ascii=False))
            continue

        patch = extract_diff(text)
        wall = round(time.time() - t0, 1)
        tokens = usage
        print(f"  -> patch_len={len(patch)} wall={wall}s finish={finish} tokens={tokens.get('completion_tokens','?')}", flush=True)

        result = {
            "instance_id": iid,
            "patch": patch[:200],
            "patch_len": len(patch),
            "wall": wall,
            "finish": finish,
            "tokens": tokens,
            "resolved": False,
        }

        if not args.skip_eval and len(patch) > 10:
            print(f"  -> evaluating...", flush=True)
            eval_result = apply_and_eval(inst, patch, PRED_DIR)
            result.update(eval_result)
            print(f"  -> resolved={result.get('resolved', False)}", flush=True)

        all_results.append(result)
        summary_file.write_text(json.dumps(all_results, indent=2, ensure_ascii=False))

        resolved_count = sum(1 for r in all_results if r.get("resolved"))
        total = len(all_results)
        print(f"  Progress: {resolved_count}/{total} resolved ({resolved_count/total*100:.1f}%)", flush=True)

    resolved_count = sum(1 for r in all_results if r.get("resolved"))
    total = len(all_results)
    final = {
        "model": "DSV41-1bit-IQ1_S",
        "benchmark": "SWE-bench Verified Mini (50)",
        "method": "direct-prediction (non-agentic)",
        "resolved": resolved_count,
        "total": total,
        "resolved_rate": resolved_count / total if total else 0,
        "endpoint": args.endpoint,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "results": all_results,
    }
    (OUTDIR / "final_summary.json").write_text(json.dumps(final, indent=2, ensure_ascii=False))
    print(f"\nDONE: {resolved_count}/{total} resolved ({resolved_count/total*100:.1f}%)")

if __name__ == "__main__":
    main()
