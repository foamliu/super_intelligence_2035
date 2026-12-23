#!/usr/bin/env python3
"""scan_rerun_queue.py — 汇总「infra 空 patch」重跑队列（429 / quota 污染，非能力失败）。

用户令 2026-12-14「429 自适应回退」§B：
  429 / quota 导致的空 patch 必须标记 infra（非能力）并进重跑队列；
  报告单列 infra，🚫 不当能力失败；重跑补齐。

判定（与 delete_quota_blocked_1213.py / gen_report 的 scan_empty_patches 同一口径）：
  * arm0-4（run_verified_full.py 产物）：model_patch 为空 且
    （_quota_blocked=True 或 _rate_limited=True 或 usage 全 0 令牌）
    → 属于「模型从未真正生成」的 infra 空 patch，需重跑。
  * arm5（qiming 产物，无 _quota_blocked/_rate_limited 字段）：
    - model_patch 非空 但 total_tokens=0 ⇒ infra 失败（2026-12-18 用户令补漏：不是有效、
      不是能力失败）。根因 = 12-14 deepseek key 错误（空 body 403）→ 模型 API 从未返回
      真实 completion → git_patch 捕获 submodule 占位 / workdir 残留的假 patch，需重跑。
    - model_patch 为空 且 total_tokens=0 ⇒ infra（12-14 口径「空且 0-token」），需重跑。
    - model_patch 为空 且 total_tokens>0 但 output_tokens=0 ⇒ 配额 429（输入被计数、无输出），需重跑。
    - model_patch 为空 且 output_tokens>0 ⇒ 能力失败（模型真跑但没解出），🚫 保留、不重跑
      （2026-12-18 修正：旧「空+tok>0=astropy配额429」口径过宽，会把 132 例 output>0 的能力失败误删）。

用法：
  python3 scan_rerun_queue.py --run-tag 1213_deepseek6x500
  python3 scan_rerun_queue.py --run-tag 1213_deepseek6x500 --apply    # 删除，让 resume 重跑
  python3 scan_rerun_queue.py --run-tag 1213_deepseek6x500 --json-only

输出：
  manifests/rerun_queue_<run_tag>.json（机器态，.gitignore 已忽略）+ stdout 人读摘要。
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VF = HERE / "swebench_verified_full"
MANIFEST_DIR = HERE / "manifests"


def _no_usage_tokens(o: dict) -> bool:
    """True 若 prediction 零 token（API 从未返回真实 completion）=> infra。"""
    u = o.get("usage")
    if not isinstance(u, dict):
        return True
    for k in ("total_tokens", "input_tokens", "output_tokens",
              "prompt_tokens", "completion_tokens"):
        if (u.get(k) or 0) > 0:
            return False
    return True


def _total_tokens(o: dict) -> int:
    u = o.get("usage")
    if not isinstance(u, dict):
        return 0
    return int(u.get("total_tokens") or 0)


def _output_tokens(o: dict) -> int:
    u = o.get("usage")
    if not isinstance(u, dict):
        return 0
    return int(u.get("output_tokens") or 0)


def _as_list(a) -> list:
    if isinstance(a, list):
        return a
    if isinstance(a, dict):
        return [a]
    return []


def scan_arm(arm: int, run_tag: str) -> list[dict]:
    """返回该 arm 的 infra 空 patch 重跑清单（每项含 instance_id / 原因 / 文件）。"""
    if arm == 5:
        d = VF / f"predictions_ablate_arm{arm}_{run_tag}"
    else:
        d = VF / f"predictions_ablate_{arm}_{run_tag}"
    hits: list[dict] = []
    if not d.is_dir():
        return hits
    for f in sorted(glob.glob(str(d / "*.json"))):
        base = Path(f).name
        if base.startswith("predictions_"):
            continue  # 跳过 merged 汇总文件，只扫逐 instance 文件
        try:
            raw = json.load(open(f))
        except Exception:
            continue
        for o in _as_list(raw):
            patch = (o.get("model_patch") or "").strip()
            iid = o.get("instance_id") or base
            if arm == 5:
                # qiming：usage 来自 meta.json / gw log，0-token = 模型 API 从未返回真实 completion。
                if patch:
                    # 2026-12-18 用户令补漏：非空 patch 但 total_tokens=0 ⇒ infra 失败
                    # （12-14 key 错误 → 空 body 403 → git_patch 捕获 submodule 占位 / workdir 残留）
                    if _total_tokens(o) == 0:
                        hits.append({"instance_id": iid, "reason": "qiming_patch+0tok",
                                     "file": str(Path(f).relative_to(VF))})
                        break
                    continue
                # 空 patch：
                #   total=0 ⇒ API 从未返回 ⇒ infra（12-14 口径「空且 0-token」）
                #   total>0 且 output=0 ⇒ 配额 429（输入被计数但无输出）⇒ infra
                #   total>0 且 output>0 ⇒ 模型真跑但没解出 ⇒ 能力失败，保留（🚫 不重跑）
                if _total_tokens(o) == 0:
                    hits.append({"instance_id": iid, "reason": "qiming_empty+0tok",
                                 "file": str(Path(f).relative_to(VF))})
                    break
                if _output_tokens(o) == 0:
                    hits.append({"instance_id": iid, "reason": "qiming_empty+0out",
                                 "file": str(Path(f).relative_to(VF))})
                    break
                # output_tokens>0 ⇒ 能力失败（12-14 口径），不 flag
            else:
                if patch:
                    continue
                reasons = []
                if o.get("_quota_blocked"):
                    reasons.append("quota_blocked")
                if o.get("_rate_limited"):
                    reasons.append("rate_limited")
                if _no_usage_tokens(o):
                    reasons.append("zero_usage")
                if reasons:
                    hits.append({"instance_id": iid, "reason": "+".join(reasons),
                                 "file": str(Path(f).relative_to(VF))})
                    break
    return hits


def main() -> int:
    ap = argparse.ArgumentParser(description="汇总 infra 空 patch 重跑队列（429/quota 污染）")
    ap.add_argument("--run-tag", default=(os.environ.get("HARNESS_RUN_TAG")
                                          or os.environ.get("RUN_TAG") or ""),
                    help="实验组 tag（默认取 HARNESS_RUN_TAG/RUN_TAG）")
    ap.add_argument("--arms", default="0,1,2,3,4,5", help="逗号分隔 arm 列表，默认 0-5")
    ap.add_argument("--apply", action="store_true", help="删除命中文件，让 resume 重跑")
    ap.add_argument("--json-only", action="store_true", help="只输出 JSON 队列到 stdout")
    args = ap.parse_args()

    if not args.run_tag:
        print("ERROR: 需要 --run-tag 或设置 HARNESS_RUN_TAG/RUN_TAG", file=sys.stderr)
        return 2

    arms = [int(x) for x in args.arms.split(",") if x.strip() != ""]
    queue: dict = {"run_tag": args.run_tag, "arms": {}, "summary": {}}
    all_files: list[str] = []
    for arm in arms:
        hits = scan_arm(arm, args.run_tag)
        queue["arms"][str(arm)] = {
            "count": len(hits),
            "instance_ids": sorted({h["instance_id"] for h in hits}),
            "hits": hits,
        }
        all_files.extend(h["file"] for h in hits)

    n_total = len(all_files)
    queue["summary"] = {
        "total_infra_empty_patch_files": n_total,
        "distinct_instance_ids": len({h["instance_id"]
                                      for a in queue["arms"].values() for h in a["hits"]}),
    }

    if args.json_only:
        print(json.dumps(queue, ensure_ascii=False, indent=2))
        return 0

    # 落盘机器态清单
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    out = MANIFEST_DIR / f"rerun_queue_{args.run_tag}.json"
    out.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"run_tag={args.run_tag}  infra 空 patch 重跑队列 -> {out}")
    for arm in arms:
        a = queue["arms"][str(arm)]
        print(f"  arm{arm}: {a['count']} 个 infra 空 patch")
    print(f"总计 {n_total} 个文件，distinct instance={queue['summary']['distinct_instance_ids']}")

    if args.apply:
        removed = 0
        for rel in all_files:
            p = VF / rel
            if p.exists():
                p.unlink()
                removed += 1
        print(f"--apply: 已删除 {removed} 个 infra 空 patch 文件（resume 将重跑它们）")
    else:
        print("DRY RUN — 传 --apply 才会真正删除（删除后 is_predicted() 会重新预测）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
