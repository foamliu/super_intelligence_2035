#!/usr/bin/env python3
"""
SWE-bench Verified Mini (50) direct-prediction eval for DS-V4.1 1-bit.
Fixed: uses /v1/completions (not chat) to avoid DSML tag contamination.

Usage:
  python3 swebench_direct_v2.py --endpoint http://127.0.0.1:8188 --limit 50
"""
import argparse, json, os, re, subprocess, sys, time, urllib.request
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
OUTDIR = HERE / "results_v2"
PRED_DIR = OUTDIR / "predictions"

PROMPT_TEMPLATE = """You are an expert software engineer fixing a GitHub issue.

Repository: {repo} @ {base_commit}

## Issue
{problem_statement}

## Instructions
Analyze the issue, identify the root cause, and produce a minimal patch to fix it.
Output your patch as a unified diff that can be applied with `git apply`.
Use this exact format:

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

Output ONLY the diff inside a ```diff block, no explanations.

```diff
"""


def api_complete(prompt, endpoint, max_tokens=2048, timeout=600):
    body = {
        "model": "dsv41",
        "prompt": prompt,
        "max_tokens": max_tokens,
        "temperature": 0,
        "stop": ["```"],
    }
    req = urllib.request.Request(
        f"{endpoint}/v1/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        d = json.loads(resp.read())
    dt = time.time() - t0
    text = d["choices"][0]["text"]
    finish = d["choices"][0].get("finish_reason", "")
    usage = d.get("usage", {})
    return text, dt, finish, usage


def extract_diff(text):
    m = re.search(r"```diff\s*\n(.*?)```", text, re.DOTALL)
    if m:
        return m.group(1).strip()
    m = re.search(r"```\s*\n(.*?)```", text, re.DOTALL)
    if m:
        content = m.group(1).strip()
        if content.startswith("diff --git") or content.startswith("---"):
            return content
    m = re.search(r"^(diff --git.*|---\s.*)", text, re.MULTILINE)
    if m:
        return text[m.start():].strip()
    if "diff --git" in text:
        idx = text.index("diff --git")
        return text[idx:].strip()
    return text.strip()


def apply_and_eval(instance, patch_text, pred_dir):
    iid = instance["instance_id"]
    if not patch_text or not patch_text.strip():
        return {"resolved": False, "error": "empty patch"}
    if "diff --git" not in patch_text and "--- " not in patch_text:
        return {"resolved": False, "error": "not a valid diff", "patch_preview": patch_text[:200]}

    pred_file = pred_dir / f"{iid}.json"
    pred_data = [{"instance_id": iid, "model_patch": patch_text}]
    pred_file.write_text(json.dumps(pred_data))

    log_file = pred_dir / f"{iid}.eval.log"
    run_id = f"v2_{iid.replace('/', '_')}"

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

        prompt = PROMPT_TEMPLATE.format(
            repo=inst["repo"],
            base_commit=inst["base_commit"][:10],
            problem_statement=inst["problem_statement"][:3000],
        )

        try:
            text, dt, finish, usage = api_complete(prompt, args.endpoint, max_tokens=2048, timeout=600)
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
            "patch": patch[:500],
            "patch_len": len(patch),
            "wall": wall,
            "finish": finish,
            "tokens": tokens,
            "resolved": False,
        }

        if not args.skip_eval and len(patch) > 10:
            print(f"  -> evaluating...", flush=True)
            try:
                eval_result = apply_and_eval(inst, patch, PRED_DIR)
                result.update(eval_result)
                print(f"  -> resolved={result.get('resolved', False)}", flush=True)
            except Exception as e:
                result["eval_error"] = str(e)
                print(f"  -> eval error: {e}", flush=True)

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
        "method": "direct-prediction-completion-endpoint (non-agentic)",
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
