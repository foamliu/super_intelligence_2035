#!/usr/bin/env python3
"""Archive (pack + checksum) harness traces for one run_tag.

User order 2026-12-11: every experiment report must carry an 【归档信息】section with a
"packaged trace" path + size + SHA256 + coverage (run_tag / arm / case count). Traces must
be isolatable & traceable per run_tag.

Trace layout (all under /nas_inference/app.e0031982/harness_traces/):
  - cline/zhulong (arm0-8): cline_data_ablate_{id}_{run_tag}/<harness>__<iid>/sessions/*.messages.json
  - qiming   (arm9)       : qiming_arm9_sessions_{run_tag}/<iid>/sessions/{transcript,meta,log,...}

Usage:
  python3 archive_traces_by_runtag.py --run-tag doubao10x500 \
      --out-dir /nas_inference/app.e0031982/harness_traces/archive
"""
from __future__ import annotations
import argparse, hashlib, json, os, re, sys, tarfile
from pathlib import Path

TRACES_ROOT = Path(os.environ.get(
    "HARNESS_TRACES_ROOT", "/nas_inference/app.e0031982/harness_traces"))


def find_cline_arms(run_tag: str) -> list[tuple[int, Path]]:
    """按 run_tag 自动发现 cline/zhulong trace 目录（2026-12-11: 支持 10 臂/6 臂任意布局）。"""
    arms = []
    for d in sorted(TRACES_ROOT.glob(f"cline_data_ablate_*_{run_tag}")):
        if not d.is_dir():
            continue
        m = re.search(r"cline_data_ablate_(\d+)_", d.name)
        i = int(m.group(1)) if m else -1
        arms.append((i, d))
    return arms


def find_qiming_arm(run_tag: str) -> tuple[int, Path] | None:
    """按 run_tag 自动发现 qiming trace 目录（arm 号从目录名解析）。"""
    for cand in sorted(TRACES_ROOT.glob(f"qiming_*_sessions_{run_tag}")):
        if cand.is_dir():
            m = re.search(r"qiming_arm(\d+)_sessions_", cand.name)
            i = int(m.group(1)) if m else 9
            return i, cand
    # 兼容旧布局（不带 run_tag 的 legacy 目录，仅当无 tagged 目录时回退）
    legacy = TRACES_ROOT / "qiming_arm9_sessions"
    if legacy.is_dir():
        return 9, legacy
    return None


def count_cline_cases(arm_dir: Path) -> int:
    # each <harness>__<iid>/sessions/<sid>/<sid>.messages.json counts one completed trace case
    n = 0
    for sub in arm_dir.iterdir():
        if sub.is_dir() and "__" in sub.name:
            if list(sub.glob("sessions/*/*.messages.json")):
                n += 1
    return n


def count_qiming_cases(arm_dir: Path) -> int:
    n = 0
    for sub in arm_dir.iterdir():
        if sub.is_dir() and "__" in sub.name:
            if list(sub.glob("sessions/*/transcript.json")) or list(sub.glob("sessions/*/meta.json")):
                n += 1
    return n


def dir_size(d: Path) -> int:
    total = 0
    for f in d.rglob("*"):
        if f.is_file():
            try:
                total += f.stat().st_size
            except OSError:
                pass
    return total


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Pack + checksum harness traces per run_tag")
    ap.add_argument("--run-tag", required=True, help="e.g. doubao10x500")
    ap.add_argument("--out-dir", default=str(TRACES_ROOT / "archive"))
    ap.add_argument("--no-tar", action="store_true", help="skip tarball, only write manifest")
    args = ap.parse_args()

    run_tag = args.run_tag
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    cline_arms = find_cline_arms(run_tag)
    qiming_arm = find_qiming_arm(run_tag)

    coverage = []
    total_size = 0
    total_cases = 0

    for i, d in cline_arms:
        cases = count_cline_cases(d)
        size = dir_size(d)
        coverage.append({
            "arm": f"arm{i}", "harness_dir": d.name, "path": str(d),
            "cases": cases, "bytes": size,
        })
        total_cases += cases
        total_size += size

    if qiming_arm is not None:
        i, d = qiming_arm
        cases = count_qiming_cases(d)
        size = dir_size(d)
        coverage.append({
            "arm": f"arm{i}", "harness_dir": d.name, "path": str(d),
            "cases": cases, "bytes": size,
        })
        total_cases += cases
        total_size += size

    manifest = {
        "run_tag": run_tag,
        "traces_root": str(TRACES_ROOT),
        "arms_found": [c["arm"] for c in coverage],
        "total_cases": total_cases,
        "total_bytes": total_size,
        "coverage": coverage,
        "archive_file": None,
        "archive_sha256": None,
    }

    if not args.no_tar and coverage:
        tar_path = out_dir / f"traces_{run_tag}.tar.gz"
        with tarfile.open(tar_path, "w:gz") as tf:
            for c in coverage:
                arcname = Path(c["harness_dir"]).name
                tf.add(c["path"], arcname=arcname)
        manifest["archive_file"] = str(tar_path)
        manifest["archive_bytes"] = tar_path.stat().st_size
        manifest["archive_sha256"] = sha256_file(tar_path)

    manifest_path = out_dir / f"trace_archive_{run_tag}.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))

    print(json.dumps(manifest, indent=2, ensure_ascii=False))
    print(f"\nmanifest -> {manifest_path}", file=sys.stderr)
    if manifest["archive_file"]:
        print(f"archive  -> {manifest['archive_file']} (sha256={manifest['archive_sha256']})",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
