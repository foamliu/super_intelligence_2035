#!/usr/bin/env python3
"""
SWE-bench Verified Mini (50) agentic eval for DS-V4.1 1-bit via llama-server.

Simple text-based agent loop:
  1. Start Docker container for instance (repo @ base_commit)
  2. Send problem statement to model
  3. Model responds with bash commands in <COMMAND> blocks
  4. Execute in container, send output back
  5. After max_turns or <SUBMIT>, collect git diff
  6. Evaluate with swebench harness

Usage:
  python3 mini_agent_eval.py --endpoint http://127.0.0.1:8188 --max-turns 15 --timeout 600
"""
import argparse, json, os, re, subprocess, sys, time, uuid, tempfile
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
OUTDIR = HERE / "results"
PRED_DIR = OUTDIR / "predictions"
EVAL_DIR = OUTDIR / "eval_logs"

SYSTEM_PROMPT = """You are an expert software engineer working on resolving a GitHub issue.
You have access to a bash shell in the repository at /testbed.

For each turn:
1. Think about what to do next
2. Output a bash command wrapped in <COMMAND> ... </COMMAND> tags
3. You can run any bash command: grep, find, cat, sed, python, etc.
4. When you have made your changes and are confident, output <SUBMIT> to finish

Important:
- The repository is at /testbed (already checked out to the correct commit)
- Make minimal, targeted changes to fix the issue
- Do NOT modify test files
- After making changes, you can run tests to verify
- When done, output <SUBMIT>"""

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

def extract_command(text):
    # Format 1: <COMMAND>...</COMMAND>
    m = re.search(r"<COMMAND>\s*(.*?)\s*</COMMAND>", text, re.DOTALL)
    if m:
        return m.group(1).strip()
    # Format 2: DeepSeek DSML tool calls <｜DSML｜ invoke name="bash">...<｜DSML｜ parameter name="command" string="true">CMD</｜DSML｜ parameter>
    m = re.search(r'<｜DSML｜\s+parameter\s+name="command"[^>]*>(.*?)</｜DSML｜\s+parameter>', text, re.DOTALL)
    if m:
        return m.group(1).strip()
    # Format 3: ```bash ... ```
    m = re.search(r"```bash\s*(.*?)\s*```", text, re.DOTALL)
    if m:
        return m.group(1).strip()
    # Format 4: tool_calls in message
    return None

def run_in_container(container_id, cmd, timeout=60):
    try:
        r = subprocess.run(
            ["docker", "exec", container_id, "bash", "-c", cmd],
            capture_output=True, text=True, timeout=timeout
        )
        output = r.stdout
        if r.stderr:
            output += "\n[STDERR]\n" + r.stderr
        return output[:8000], r.returncode
    except subprocess.TimeoutExpired:
        return "[TIMEOUT]", -1
    except Exception as e:
        return f"[ERROR: {e}]", -1

def start_container(image, instance_id):
    container_name = f"swe-mini-{instance_id}-{uuid.uuid4().hex[:6]}"
    r = subprocess.run(
        ["docker", "run", "-d", "--rm", "--name", container_name, image, "tail", "-f", "/dev/null"],
        capture_output=True, text=True, timeout=120
    )
    if r.returncode != 0:
        return None, r.stderr
    return container_name, None

def stop_container(container_name):
    subprocess.run(["docker", "stop", container_name], capture_output=True, timeout=30)

def get_git_diff(container_name):
    r = subprocess.run(
        ["docker", "exec", container_name, "bash", "-c", "cd /testbed && git diff"],
        capture_output=True, text=True, timeout=30
    )
    return r.stdout

def run_agent_loop(instance, endpoint, max_turns, timeout_s):
    iid = instance["instance_id"]
    image = instance["image"]
    ps = instance["problem_statement"]

    container_name, err = start_container(image, iid)
    if not container_name:
        return {"instance_id": iid, "resolved": False, "error": f"docker start: {err}",
                "classification": "infra", "model_patch": "", "turns": 0, "wall": 0}

    t0 = time.time()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"## Issue\n\n{ps}\n\nPlease investigate and fix this issue. The repository is at /testbed."},
    ]

    turns = []
    for turn_idx in range(max_turns):
        if time.time() - t0 > timeout_s:
            turns.append({"turn": turn_idx, "event": "timeout"})
            break
        try:
            text, dt, finish, usage = api_chat(messages, endpoint, max_tokens=4096, timeout=180)
        except Exception as e:
            turns.append({"turn": turn_idx, "event": f"api_error: {e}"})
            break

        if "<SUBMIT>" in text:
            turns.append({"turn": turn_idx, "event": "submit", "dt": round(dt, 1), "tokens": usage})
            break

        cmd = extract_command(text)
        if cmd is None:
            # Check if there are tool_calls in the message (OpenAI format)
            # Sometimes the API returns tool_calls separately
            messages.append({"role": "assistant", "content": text})
            messages.append({"role": "user", "content": "Please output a bash command in <COMMAND>...</COMMAND> tags, or <SUBMIT> if done."})
            turns.append({"turn": turn_idx, "event": "no_command", "dt": round(dt, 1), "text_preview": text[:200]})
            continue

        output, rc = run_in_container(container_name, cmd, timeout=60)
        turns.append({"turn": turn_idx, "event": "exec", "cmd": cmd[:500],
                       "rc": rc, "output_len": len(output), "dt": round(dt, 1)})

        messages.append({"role": "assistant", "content": text})
        truncated_output = output[:4000] if len(output) > 4000 else output
        messages.append({"role": "user", "content": f"Command output (exit code {rc}):\n```\n{truncated_output}\n```"})

        if finish == "length":
            turns.append({"turn": turn_idx, "event": "length_limit"})

    patch = get_git_diff(container_name)
    wall = round(time.time() - t0, 1)
    stop_container(container_name)

    return {
        "instance_id": iid,
        "model_patch": patch,
        "patch_len": len(patch),
        "turns": turns,
        "n_turns": len(turns),
        "wall": wall,
        "submitted": any(t.get("event") == "submit" for t in turns),
    }

def evaluate_patch(instance, patch, pred_dir):
    """Run swebench evaluation on the patch."""
    iid = instance["instance_id"]
    pred_file = pred_dir / f"{iid}.json"
    pred_data = [{"instance_id": iid, "model_patch": patch}]
    pred_file.write_text(json.dumps(pred_data))

    log_file = EVAL_DIR / f"{iid}.log"
    EVAL_DIR.mkdir(parents=True, exist_ok=True)

    from swebench.harness.run_evaluation import main as eval_main
    import io, contextlib

    argv = [
        "swebench_eval",
        "--predictions_path", str(pred_file),
        "--max_workers", "1",
        "--instance_ids", iid,
        "--run_id", f"mini_{iid}",
        "--timeout", "900",
    ]

    try:
        old_argv = sys.argv
        sys.argv = argv
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdout = open(log_file, "w")
        sys.stderr = sys.stdout
        rc = eval_main()
        sys.stdout.close()
        sys.stdout = old_stdout
        sys.stderr = old_stderr
        sys.argv = old_argv
    except SystemExit as e:
        rc = e.code
    except Exception as e:
        rc = -1
        log_file.write_text(f"ERROR: {e}\n")

    reports_dir = Path(f"/tmp/mini_{iid}")
    resolved = False
    for rf in reports_dir.glob("*.json"):
        try:
            rd = json.loads(rf.read_text())
            if rd.get("instance_id") == iid:
                resolved = rd.get("resolved", False)
                return {"resolved": resolved, "eval_report": rd, "eval_log": str(log_file)}
        except Exception:
            pass
    return {"resolved": resolved, "eval_log": str(log_file)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--endpoint", default="http://127.0.0.1:8188")
    ap.add_argument("--max-turns", type=int, default=15)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--skip-eval", action="store_true")
    ap.add_argument("--start-from", type=int, default=0)
    args = ap.parse_args()

    OUTDIR.mkdir(parents=True, exist_ok=True)
    PRED_DIR.mkdir(parents=True, exist_ok=True)
    EVAL_DIR.mkdir(parents=True, exist_ok=True)

    enriched = json.loads(ENRICHED.read_text())
    by_id = {x["instance_id"]: x for x in enriched}

    ids = MINI_IDS[args.start_from:args.start_from + args.limit]
    all_results = []

    existing = json.loads((OUTDIR / "summary.json").read_text()) if (OUTDIR / "summary.json").exists() else []
    done_ids = {r["instance_id"] for r in existing if r.get("patch_len", 0) > 0 or r.get("submitted")}

    for i, iid in enumerate(ids):
        if iid in done_ids:
            print(f"[{i+1}/{len(ids)}] SKIP {iid} (already done)")
            all_results = existing
            continue

        inst = by_id.get(iid)
        if not inst:
            print(f"[{i+1}/{len(ids)}] SKIP {iid} (not in enriched)")
            continue

        print(f"[{i+1}/{len(ids)}] {iid} starting...")
        result = run_agent_loop(inst, args.endpoint, args.max_turns, args.timeout)
        print(f"  -> patch_len={result['patch_len']} turns={result['n_turns']} wall={result['wall']}s submitted={result['submitted']}")

        if not args.skip_eval and result["patch_len"] > 0:
            eval_result = evaluate_patch(inst, result["model_patch"], PRED_DIR)
            result.update(eval_result)
            print(f"  -> resolved={result.get('resolved', False)}")
        else:
            result["resolved"] = False

        all_results.append(result)
        (OUTDIR / "summary.json").write_text(json.dumps(all_results, indent=2, ensure_ascii=False))

        resolved_count = sum(1 for r in all_results if r.get("resolved"))
        total = len(all_results)
        print(f"  Progress: {resolved_count}/{total} resolved ({resolved_count/total*100:.1f}%)")

    resolved_count = sum(1 for r in all_results if r.get("resolved"))
    total = len(all_results)
    summary = {
        "model": "DSV41-1bit-IQ1_S",
        "benchmark": "SWE-bench Verified Mini (50)",
        "resolved": resolved_count,
        "total": total,
        "resolved_rate": resolved_count / total if total else 0,
        "endpoint": args.endpoint,
        "max_turns": args.max_turns,
        "timeout": args.timeout,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "results": all_results,
    }
    (OUTDIR / "final_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"\nDONE: {resolved_count}/{total} resolved ({resolved_count/total*100:.1f}%)")

if __name__ == "__main__":
    main()
