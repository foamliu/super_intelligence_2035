#!/usr/bin/env python3
"""check.py -- Deterministic scoring for the waveform VQA benchmark.

Each bench item has: answer_type in {int, float, choice, frac, hex}, a ground
truth `answer`, and a `tolerance`.  This script extracts the predicted answer
from (possibly verbose) model text and applies a deterministic, reproducible
check.  NO LLM judge is used.

Usage:
    # self-test: verify every GT answer scores correct against itself
    python check.py --selftest

    # score a predictions file (JSONL: {"qid":..,"pred":..} per line)
    python check.py --predictions runs/pred.jsonl --out runs/scored.json

    # score a predictions file and write a summary
    python check.py --predictions runs/pred.jsonl --summary runs/summary.json
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.join(ROOT, "bench.jsonl")


def load_bench(path=BENCH):
    items = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


# ---------------------------------------------------------------------------
# Answer extraction (robust to verbose model output)
# ---------------------------------------------------------------------------
def _last_number(text):
    nums = re.findall(r"[-+]?\d*\.?\d+", text)
    if not nums:
        return None
    return nums[-1]


def _last_int(text):
    nums = re.findall(r"[-+]?\d+", text)
    if not nums:
        return None
    return int(nums[-1])


def extract_pred(pred_text, answer_type):
    """Pull the canonical prediction out of free-form model text."""
    t = (pred_text or "").strip()
    low = t.lower()
    if answer_type == "int":
        return _last_int(t)
    if answer_type == "float":
        n = _last_number(t)
        return float(n) if n is not None else None
    if answer_type == "hex":
        m = re.search(r"0x([0-9a-fA-F]+)", t)
        if m:
            return int(m.group(1), 16)
        return _last_int(t)
    if answer_type == "frac":
        m = re.search(r"(\d+)\s*:\s*(\d+)", t)
        if m:
            return (int(m.group(1)), int(m.group(2)))
        return None
    if answer_type == "choice":
        # 1) Try explicit answer patterns first (most reliable for CoT output)
        for pat in [
            r"(?:the\s+answer\s+is|answer\s*[:：]\s*)\s*\**\s*([A-Za-z]+)",
            r"\banswer\s*[:：]?\s*\(?\s*([A-Za-z]+)",
        ]:
            m = re.search(pat, t, re.IGNORECASE)
            if m and m.group(1).lower() in ("a", "b", "yes", "no", "y", "n"):
                w = m.group(1).lower()
                return "yes" if w == "y" else ("no" if w == "n" else w)
        # 2) Fallback: use LAST occurrence of a/b/yes/no (CoT mentions letters early)
        matches = [w for w in re.findall(r"[A-Za-z]+", t)
                   if w.lower() in ("a", "b", "yes", "no")]
        if matches:
            return matches[-1].lower()
        return None


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def check_one(item, pred_text):
    """Return (correct: bool, extracted, detail: str)."""
    atype = item["answer_type"]
    gt = item["answer"]
    tol = item.get("tolerance", 0)
    pred = extract_pred(pred_text, atype)
    if pred is None:
        return False, None, "no_answer_extracted"
    if atype in ("int", "float"):
        ok = abs(pred - gt) <= tol + 1e-9
        return ok, pred, "abs_diff=%.4f tol=%s" % (abs(pred - gt), tol)
    if atype == "hex":
        ok = pred == gt if isinstance(gt, int) else pred == int(gt, 16)
        return ok, pred, "pred=0x%x gt=%s" % (pred, gt)
    if atype == "frac":
        a, b = pred
        g = _gcd(a, b)
        a0, b0 = a // g, b // g
        # parse gt "na:nb"
        ga, gb = map(int, str(gt).split(":"))
        gg = _gcd(ga, gb)
        ga0, gb0 = ga // gg, gb // gg
        ok = (a0 == ga0 and b0 == gb0)
        return ok, pred, "pred=%d:%d gt=%s" % (a0, b0, gt)
    if atype == "choice":
        gt_l = str(gt).lower()
        # normalize yes/no
        norm = {"y": "yes", "n": "no"}
        pred_n = norm.get(pred, pred)
        gt_n = norm.get(gt_l, gt_l)
        ok = pred_n == gt_n
        return ok, pred, "pred=%s gt=%s" % (pred_n, gt_n)
    return False, pred, "unknown_type"


def selftest(bench_path=BENCH):
    items = load_bench(bench_path)
    n_ok = 0
    for it in items:
        # render GT as a string the way a model might
        gt = it["answer"]
        gt_str = str(gt)
        ok, ext, detail = check_one(it, gt_str)
        if not ok:
            print("FAIL %s: gt=%r detail=%s" % (it["qid"], gt, detail))
        else:
            n_ok += 1
    print("[check] self-test: %d/%d correct" % (n_ok, len(items)))
    return n_ok == len(items)


def score_file(pred_path, out_path=None, summary_path=None, bench_path=BENCH):
    items = load_bench(bench_path)
    by_qid = {it["qid"]: it for it in items}
    preds = {}
    with open(pred_path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            preds[obj["qid"]] = obj.get("pred", obj.get("answer", ""))
    results = []
    for it in items:
        qid = it["qid"]
        pred_text = preds.get(qid, "")
        ok, ext, detail = check_one(it, pred_text)
        results.append(dict(qid=qid, level=it["level"], skill=it["skill"],
                            correct=ok, extracted=ext, gt=it["answer"],
                            detail=detail, pred_text=pred_text))
    if out_path:
        with open(out_path, "w") as f:
            for r in results:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    n = len(results)
    n_correct = sum(1 for r in results if r["correct"])
    by_level = defaultdict(lambda: [0, 0])
    for r in results:
        by_level[r["level"]][1] += 1
        if r["correct"]:
            by_level[r["level"]][0] += 1
    by_skill = defaultdict(lambda: [0, 0])
    for r in results:
        by_skill[r["skill"]][1] += 1
        if r["correct"]:
            by_skill[r["skill"]][0] += 1
    summary = dict(n=n, n_correct=n_correct, accuracy=round(n_correct / n, 4),
                   by_level={k: dict(correct=v[0], total=v[1],
                                     acc=round(v[0] / v[1], 4)) for k, v in by_level.items()},
                   by_skill={k: dict(correct=v[0], total=v[1],
                                     acc=round(v[0] / v[1], 4)) for k, v in by_skill.items()})
    if summary_path:
        with open(summary_path, "w") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--predictions")
    ap.add_argument("--out")
    ap.add_argument("--summary")
    ap.add_argument("--bench", default=BENCH)
    args = ap.parse_args()
    if args.selftest:
        sys.exit(0 if selftest(args.bench) else 1)
    if not args.predictions:
        ap.error("provide --selftest or --predictions")
    score_file(args.predictions, args.out, args.summary, args.bench)


if __name__ == "__main__":
    main()
