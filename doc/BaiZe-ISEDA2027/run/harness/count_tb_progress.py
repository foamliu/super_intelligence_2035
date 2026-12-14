#!/usr/bin/env python3
"""count_tb_progress.py — TerminalBench 完成数 / 有效数 去重计数（修复 141 虚高 bug）。

用户令 2026-12-14（最新）：TB 完成数 = 去重后的 task id 数（`*__*` 目录数，按 task_name 去重），
不是 `jobs_arm*/*/*.json` 文件数。跨轮去重：canary 的两轮（11-40 / 12-07）与全量轮（13-44）
里同一个 task 只算 1 次；「有效」标准 = 该 task 在**全量轮（最新 job 目录）**里有 result.json
且 reward 通过（非 infra）。

判定（与 SWE-bench 的「有效口径」三标对齐）：
  * 有效  (valid)       : reward == 1.0 且 exception_info is None  → 通过判分
  * 能力失败 (cap_fail) : reward == 0.0 且 exception_info is None  → 模型真没解出（算完成，不算有效）
  * infra               : exception_info is not None 或 verifier_result 缺失  → 非能力，需重跑

判据：任何一臂的「去重 task 数」与「有效数」都不得超过该组总题数（TB = 89）。超过即计数 bug。

用法：
  python3 count_tb_progress.py --run-tag 1214_doubao_tb6x89            # 6 臂人读摘要
  python3 count_tb_progress.py --run-tag 1214_doubao_tb6x89 --arm 2    # 单臂
  python3 count_tb_progress.py --run-tag 1214_doubao_tb6x89 --json     # JSON 到 stdout
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
JOBS_ROOT = os.path.join(HERE, "terminalbench")
N_TOTAL = 89


def latest_round(jobs_dir: str) -> str:
    """返回最新 job 目录（全量轮）。job 目录名形如 2026-12-14__13-44-22，按名称序取最大 = 最新。"""
    rounds = [d for d in os.listdir(jobs_dir)
              if os.path.isdir(os.path.join(jobs_dir, d))]
    if not rounds:
        return ""
    return sorted(rounds)[-1]


def classify(result_path: str):
    """返回 (task_name, class)。class in {valid, cap_fail, infra, pending}。"""
    try:
        d = json.load(open(result_path))
    except Exception:
        return None, "pending"
    tn = d.get("task_name") or ""
    exc = d.get("exception_info")
    vr = d.get("verifier_result")
    if exc is not None:
        return tn, "infra"
    if vr is None:
        return tn, "infra"
    try:
        rew = vr.get("rewards", {}).get("reward")
    except AttributeError:
        return tn, "infra"
    if rew == 1.0:
        return tn, "valid"
    if rew == 0.0:
        return tn, "cap_fail"
    return tn, "infra"


def count_arm(jobs_dir: str) -> dict:
    """统计单臂：去重 task 数 + 有效/能力失败/infra 三标。只认全量轮（最新 job 目录）的 result.json。"""
    full = latest_round(jobs_dir)
    out = {
        "full_round": full,
        "n_dedup": 0,
        "valid": 0,
        "cap_fail": 0,
        "infra": 0,
        "pending_tasks": 0,   # 全量轮已建 task 目录但还没 result.json（还在跑）
        "seen": defaultdict(int),
    }
    if not full:
        return out
    round_dir = os.path.join(jobs_dir, full)
    tasks = [d for d in os.listdir(round_dir)
             if "__" in d and os.path.isdir(os.path.join(round_dir, d))]
    out["pending_tasks"] = 0
    for t in tasks:
        rp = os.path.join(round_dir, t, "result.json")
        if not os.path.exists(rp):
            out["pending_tasks"] += 1
            continue
        tn, cls = classify(rp)
        if not tn:
            tn = t.split("__")[0]
        # 去重：同一 task_name 只算一次（跨轮/多 trial 去重）
        out["seen"][tn] += 1
    out["n_dedup"] = len(out["seen"])
    # 重新扫一遍按去重后的 task_name 归类（同 task 多次出现取最新 trial 的状态）
    # 简化：直接按 result.json 逐个归类，再按 task_name 合并（同 task 取任一非 pending 的分类）
    per_task = {}
    for t in tasks:
        rp = os.path.join(round_dir, t, "result.json")
        if not os.path.exists(rp):
            continue
        tn, cls = classify(rp)
        if not tn:
            tn = t.split("__")[0]
        per_task.setdefault(tn, cls)
    for cls in per_task.values():
        if cls == "valid":
            out["valid"] += 1
        elif cls == "cap_fail":
            out["cap_fail"] += 1
        elif cls == "infra":
            out["infra"] += 1
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="TerminalBench 去重完成数/有效数计数")
    ap.add_argument("--run-tag", required=True)
    ap.add_argument("--arm", type=int, default=None)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--jobs-root", default=JOBS_ROOT)
    args = ap.parse_args()

    arms = [args.arm] if args.arm is not None else list(range(6))
    rows = {}
    for arm in arms:
        jd = os.path.join(args.jobs_root, f"jobs_arm{arm}_{args.run_tag}")
        if not os.path.isdir(jd):
            rows[arm] = {"full_round": "", "n_dedup": 0, "valid": 0,
                         "cap_fail": 0, "infra": 0, "pending_tasks": 0}
            continue
        r = count_arm(jd)
        rows[arm] = {k: r[k] for k in
                     ("full_round", "n_dedup", "valid", "cap_fail", "infra", "pending_tasks")}

    if args.json:
        print(json.dumps({"run_tag": args.run_tag, "n_total": N_TOTAL, "arms": rows},
                         ensure_ascii=False, indent=2))
        return 0

    print(f"=== TerminalBench {args.run_tag} 去重完成数（上限 {N_TOTAL}）===")
    for arm, r in rows.items():
        over = "  ⚠️ OVER!" if r["n_dedup"] > N_TOTAL else ""
        over2 = "  ⚠️ OVER!" if r["valid"] > N_TOTAL else ""
        print(f"  arm{arm}  dedup={r['n_dedup']:2d}/89  valid={r['valid']:2d}  "
              f"cap_fail={r['cap_fail']:2d}  infra={r['infra']:2d}  "
              f"pending={r['pending_tasks']:2d}{over}{over2}")
    print("  判据：dedup 与 valid 均须 <= 89；超过即计数 bug。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
