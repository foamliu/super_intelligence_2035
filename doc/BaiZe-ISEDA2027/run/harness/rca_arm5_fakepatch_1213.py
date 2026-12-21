#!/usr/bin/env python3
"""rca_arm5_fakepatch_1213.py — 1213 deepseek qiming 臂(arm5) Pass@1 25.8% 低分根因排查。

用户令 2026-12-18：排查 arm5 25.8% vs arm0-4 61.4~63.6% 的根因（疑似 infra 0-token 假 patch）。

判定（逐题拿证据，不猜）：
  * arm5 qiming 的 usage 来自 meta.json / gw_proxy_usage.jsonl（run_qiming_predict.py extract_usage）。
    当模型 API 从未返回真实 completion（12-14 key 错误 → 空 body 403），usage 为空 {}（input_tokens=0）。
  * 假 patch 两类：
    - fake（submodule-only）：model_patch 只含 git submodule 占位「Subproject commit <sha>」
      （diff 只有 mode 160000 gitlink，无任何 mode 100644 常规文件 hunk）→ 纯 git 状态噪声，非 issue 修复。
    - leaked（0-token 真 diff）：model_patch 含真实文件 diff，但 transcript 无 assistant 响应、
      usage 0 token → 是 /dev/shm workdir 上一 case 未复位残留，非本轮模型输出。
  * tok（真实）：usage.total_tokens > 0，模型真实输出。

输出：
  manifests/arm5_fakepatch_rca_1213.json（机器态）+ 打印人读摘要。
"""
from __future__ import annotations
import glob
import json
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SVF = HERE / "swebench_verified_full"
PRED = SVF / "predictions_ablate_arm5_1213_deepseek6x500"
TRACE = Path("/nas_inference/app.e0031982/harness_traces/qiming_arm5_sessions_1213_deepseek6x500")
MANIFEST_DIR = HERE / "manifests"

FAKE_SUB_RE = re.compile(r"mode 100\d{3}")  # regular file hunk marker


def _as_list(a):
    return a if isinstance(a, list) else [a]


def is_submodule_only(patch: str) -> bool:
    return ("Subproject commit" in patch) and (not FAKE_SUB_RE.search(patch))


def transcript_has_assistant(iid: str) -> bool:
    sdir = TRACE / iid / "sessions"
    if not sdir.is_dir():
        return False
    for meta in glob.glob(str(sdir / "*" / "meta.json")):
        td = Path(meta).parent / "transcript.json"
        if td.exists():
            try:
                items = json.loads(td.read_text()).get("items", [])
                if any(x.get("role") == "assistant" for x in items):
                    return True
            except Exception:
                pass
    return False


def main() -> int:
    files = sorted(glob.glob(str(PRED / "qiming__*.json")))
    fake, leaked, tok = [], [], []
    for f in files:
        try:
            data = json.loads(Path(f).read_text())
        except Exception:
            continue
        rec = _as_list(data)[0] if _as_list(data) else {}
        iid = rec.get("instance_id") or Path(f).name
        u = rec.get("usage") or {}
        if isinstance(u, list):
            u = u[0] if u else {}
        it = u.get("input_tokens", 0) or 0
        patch = (rec.get("model_patch") or "").strip()
        if it > 0:
            tok.append(iid)
        elif is_submodule_only(patch):
            fake.append(iid)
        else:
            leaked.append(iid)

    # 校验 leaked 均为无 assistant 响应（workdir 泄漏），而非真实 solve
    leaked_no_assist = [i for i in leaked if not transcript_has_assistant(i)]
    leaked_has_assist = [i for i in leaked if transcript_has_assistant(i)]

    manifest = {
        "run_tag": "1213_deepseek6x500",
        "arm": 5,
        "harness": "qiming",
        "pred_dir": str(PRED.relative_to(SVF)),
        "total": len(files),
        "tok_real": len(tok),
        "fake_submodule_only": {"count": len(fake), "ids": fake},
        "leaked_0tok_realdiff": {
            "count": len(leaked),
            "ids": leaked,
            "no_assistant_response": len(leaked_no_assist),
            "has_assistant_response": len(leaked_has_assist),
            "ids_has_assistant": leaked_has_assist,
        },
        "rerun_all_0tok": {
            "count": len(fake) + len(leaked),
            "ids": sorted(fake + leaked),
        },
        "evidence": {
            "summary_json": "reports/ablation_6way_deepseek_v4_pro_500_1213_deepseek6x500_summary.json",
            "eval_results": "swebench_verified_full/logs/evaluation/verified_full_ablate_arm5_1213_deepseek6x500/results.json",
            "log": "logs_deepseek_pro/arm5_qiming_1213_deepseek6x500.log",
            "note": "0-token 假 patch 根因=12-14 deepseek key 错误(空 body 403)→qiming 无 assistant 响应→git_patch 捕获 submodule 占位/workdir 残留。319=284 fake + 35 leaked。",
        },
    }

    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    out = MANIFEST_DIR / "arm5_fakepatch_rca_1213.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"total={len(files)}  tok_real={len(tok)}  fake_submodule={len(fake)}  leaked_0tok={len(leaked)}")
    print(f"  leaked: no_assistant={len(leaked_no_assist)} has_assistant={len(leaked_has_assist)}")
    print(f"rerun_all_0tok = {len(fake) + len(leaked)} (=284 fake + 35 leaked = 319)")
    print(f"manifest -> {out}")

    # 落盘待删除 id 清单（供 scan_rerun_queue / resume 用）
    ids_file = MANIFEST_DIR / "arm5_0tok_rerun_ids_1213.txt"
    ids_file.write_text("\n".join(sorted(fake + leaked)) + "\n", encoding="utf-8")
    print(f"ids -> {ids_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
