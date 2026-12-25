#!/usr/bin/env python3
"""arm6 qiming 英文单路 eval JSON 后处理：把「空 patch 能力失败」从 infra 修正为 failed。

背景（2026-12-26）：swebench run_evaluation 对 model_patch 为空的预测不建 task 目录、不写 report.json，
eval_qiming_arm6_en.sh 的抽取逻辑会把这类实例标成 infra_or_quota 的 "(no_report)"。
但按 12-14 用户令口径：
  - model_patch 非空                      => 有效（resolved/failed 由 check.py 判）
  - model_patch 空 且 usage.total_tokens>0 => 能力失败（failed，入 Pass@1 分母）
  - model_patch 空 且 total_tokens=0      => infra（不入分母，需重跑）
因此把 "(no_report)" 里「空 patch 且 token>0」的实例从 infra 移到 failed，保持与 arm5 中文基线同口径
（arm5 空 patch 均计入 failed，infra=0）。

用法:
  python3 postfix_arm6_eval_emptypatch.py <eval_json> <pred_dir>
原地覆盖 eval_json（先备份 .pre）。
"""
import json, glob, os, sys, shutil
from pathlib import Path

def main():
    eval_json = Path(sys.argv[1])
    pred_dir = Path(sys.argv[2])
    j = json.loads(eval_json.read_text())

    # 建 instance_id -> (model_patch, total_tokens) 索引
    pred_map = {}
    for f in glob.glob(str(pred_dir / "qiming__*.json")):
        try:
            d = json.load(open(f))
            items = d if isinstance(d, list) else [d]
            for p in items:
                iid = p.get("instance_id", "")
                if not iid:
                    continue
                mp = (p.get("model_patch") or "").strip()
                u = p.get("usage") if isinstance(p.get("usage"), dict) else {}
                tt = u.get("total_tokens", p.get("total_tokens"))
                pred_map[iid] = (mp, tt)
        except Exception as e:
            print(f"  WARN skip {f}: {e}")

    infra = j.get("infra_or_quota", [])
    failed = j.get("failed", [])
    keep_infra = []
    moved = []
    for it in infra:
        iid = str(it).split("(")[0]
        mp, tt = pred_map.get(iid, ("", 0))
        if mp == "" and not tt:
            keep_infra.append(it)          # 空 patch 且 token=0 => 真 infra（quota）
        else:
            failed.append(iid)             # 空 patch token>0（能力）/ 非空 patch 但 eval 超时或 error（非 infra）
            moved.append(iid)
    j["infra_or_quota"] = keep_infra
    j["failed"] = sorted(set(failed))

    bak = eval_json.with_suffix(".json.pre")
    if not bak.exists():
        shutil.copy2(eval_json, bak)
    eval_json.write_text(json.dumps(j, ensure_ascii=False, indent=2))
    print(f"[postfix] moved {len(moved)} empty-patch-ability -> failed: {moved}")
    print(f"  resolved={len(j.get('resolved',[]))} failed={len(j.get('failed',[]))} infra={len(j.get('infra_or_quota',[]))}")
    print(f"  -> {eval_json} (backup {bak})")

if __name__ == "__main__":
    main()
