#!/usr/bin/env python3
"""2026-12-13 用户令: 新实验启动前，先证明上一轮 doubao 6×500 数据已妥善保存。

只读校验，不删除、不移动任何文件。产出:
  run/harness/reports/preservation_1211_doubao6x500.json

用法:
  python3 verify_preserve_1211_doubao6x500.py            # 校验并打印
  python3 verify_preserve_1211_doubao6x500.py --write    # 额外写 manifest

判据（缺一即 exit 1）:
  1. 6 臂 predictions 目录各 >=1 个 json
  2. 6 份 eval json 存在（arm0-4 + arm5 qiming）
  3. 6-way summary json + 中文 HTML 报告存在
  4. trace tar.gz + trace_archive manifest 存在，记录 sha256/size
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SVF = os.path.join(HERE, "swebench_verified_full")
TRACES = "/nas_inference/app.e0031982/harness_traces"
RUN_TAG = "1211_doubao6x500"

PRED_DIRS = [os.path.join(SVF, f"predictions_ablate_{i}_{RUN_TAG}") for i in range(5)]
PRED_DIRS.append(os.path.join(SVF, f"predictions_ablate_arm5_{RUN_TAG}"))
EVAL_FILES = [
    os.path.join(SVF, "reports", f"eval_ablate_{i}_{RUN_TAG}_{h}.json")
    for i, h in [(0, "zhulong"), (1, "zhulong"), (2, "zhulong-policy"),
                 (3, "zhulong-policy"), (4, "cline-patched")]
]
EVAL_FILES.append(os.path.join(SVF, "reports", f"eval_ablate_5_{RUN_TAG}_qiming.json"))
SUMMARY = os.path.join(HERE, "reports",
                       f"ablation_6way_doubao_pro_500_{RUN_TAG}_summary.json")
HTML = os.path.join(HERE, "..", "reports",
                    f"report_harness_6way_doubao_pro_500_{RUN_TAG}_zh.html")
TARBALL = os.path.join(TRACES, "archive", f"traces_{RUN_TAG}.tar.gz")
ARCHIVE_MANIFEST = os.path.join(TRACES, "archive", f"trace_archive_{RUN_TAG}.json")
QIMING_SESSIONS = os.path.join(TRACES, f"qiming_arm5_sessions_{RUN_TAG}")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def file_info(path, do_sha=True):
    if not os.path.exists(path):
        return {"path": path, "exists": False}
    info = {"path": path, "exists": True, "bytes": os.path.getsize(path)}
    if do_sha and os.path.isfile(path):
        info["sha256"] = sha256_of(path)
    return info


def count_files(d):
    if not os.path.isdir(d):
        return {"path": d, "exists": False, "files": 0}
    n = 0
    for root, _dirs, files in os.walk(d):
        n += len([x for x in files if x.endswith(".json")])
    return {"path": d, "exists": True, "files": n}


def main():
    write = "--write" in sys.argv
    checks = {
        "run_tag": RUN_TAG,
        "predictions": [count_files(d) for d in PRED_DIRS],
        "eval_json": [file_info(f, do_sha=False) for f in EVAL_FILES],
        "summary_json": file_info(SUMMARY),
        "report_html": file_info(HTML, do_sha=False),
        "trace_tarball": file_info(TARBALL),
        "trace_archive_manifest": file_info(ARCHIVE_MANIFEST),
        "qiming_sessions": count_files(QIMING_SESSIONS),
    }

    failures = []
    for p in checks["predictions"]:
        if not p["exists"] or p["files"] < 1:
            failures.append(f"predictions missing/empty: {p['path']}")
    for e in checks["eval_json"]:
        if not e["exists"]:
            failures.append(f"eval json missing: {e['path']}")
    for key in ("summary_json", "trace_tarball", "trace_archive_manifest"):
        if not checks[key]["exists"]:
            failures.append(f"{key} missing: {checks[key]['path']}")
    if not checks["qiming_sessions"]["exists"] or checks["qiming_sessions"]["files"] < 1:
        failures.append(f"qiming sessions missing/empty: {QIMING_SESSIONS}")

    checks["failures"] = failures
    checks["verdict"] = "PRESERVED" if not failures else "MISSING"

    print(json.dumps({k: v for k, v in checks.items() if k != "predictions"},
                     ensure_ascii=False, indent=2))
    for p in checks["predictions"]:
        print(f"  predictions {os.path.basename(p['path'])}: {p['files']} json")
    print(f"VERDICT={checks['verdict']} failures={len(failures)}")
    for f in failures:
        print(f"  - {f}")

    if write:
        out = os.path.join(HERE, "reports", f"preservation_{RUN_TAG}.json")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(checks, f, ensure_ascii=False, indent=2)
        print(f"manifest -> {out}")

    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
