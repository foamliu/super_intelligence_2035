#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_audit_clean.py — thermo CLEAN 判据自查审查脚本（可复跑，结果可复现）

复现 `run/reports/thermo_clean_criteria_audit.md` 的三项证据：
  证据一：live_eval_changes.tsv 中落在 Lite-500 的行（全表 + 最近48h）
  证据二：Lite-500 check.py 文件内容哈希对比（baseline 11-28 00:00 vs HEAD）
  证据三：r1~r9 各轮 (start_commit, end_commit] 区间内触及 Lite-500 判分文件的 commit 数

用法：
  python3 run/_audit_clean.py
  python3 run/_audit_clean.py --baseline 41c78b38 --head HEAD
  python3 run/_audit_clean.py --eda-repo /nasdata/app.e0031982/code/EDA-Flow-Bench

依赖：git（命令行）、python3 标准库。无第三方包。
"""
import argparse
import csv
import hashlib
import os
import subprocess
import sys
from datetime import datetime, timezone, timedelta

# ── 默认路径 ──
ZL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # ZhuLong_DAC2027/
BENCH_DESIGNFLOW = os.path.join(ZL_ROOT, "benchmark", "designflow")
DEFAULT_EDA_REPO = "/nasdata/app.e0031982/code/EDA-Flow-Bench"
DEFAULT_EVAL_DIR = os.path.join(DEFAULT_EDA_REPO, "eval")
DEFAULT_BASELINE = "41c78b38871039f202ca0df80c2ea7c58c73bdf4"  # 11-28 00:00 前最后一个 commit
PREFIX = "EDA-Eval-DesignFlow-"
REF_SUBDIR = "benchmarks/EDA-Eval-DesignFlow/reference"
CASES_SUBDIR = "benchmarks/EDA-Eval-DesignFlow/cases"


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(f"[git ERROR] git -C {repo} {' '.join(args)}\n{r.stderr}")
    return r.stdout


def normalize_cid(cid):
    """归一化 case_id 为 (full, bare) 两种形式。
    full = 带 EDA-Eval-DesignFlow- 前缀; bare = 不带前缀。"""
    cid = cid.strip()
    if cid.startswith(PREFIX):
        return cid, cid[len(PREFIX):]
    return PREFIX + cid, cid


def load_lite_ids(tsv_path):
    """从 lite_health_all.tsv 读取 500 个 case_id，返回 (full_list, bare_set)。
    注意：tsv 里 case_id 混合带/不带前缀，需归一化。"""
    fulls = []
    bares = set()
    with open(tsv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            cid = row["case_id"].strip()
            if cid:
                full, bare = normalize_cid(cid)
                fulls.append(full)
                bares.add(bare)
    return fulls, bares


def load_live_eval(tsv_path):
    """解析 live_eval_changes.tsv（含嵌入换行/制表符的字段用 csv 解析）。"""
    rows = []
    with open(tsv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            rows.append(row)
    return rows


# ── 证据一 ──
def evidence_one(lite_fulls, lite_bares, live_rows):
    lite_hits = []
    for row in live_rows:
        cid = row.get("case_id", "").strip()
        full, bare = normalize_cid(cid)
        if bare in lite_bares:
            lite_hits.append(row)
    # 最近 48h (ts >= 2026-11-28T00:00 +08:00)
    TZ_CN = timezone(timedelta(hours=8))
    cutoff = datetime(2026, 11, 28, 0, 0, tzinfo=TZ_CN)
    def parse_ts(s):
        try:
            dt = datetime.fromisoformat(s)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=TZ_CN)  # 假定 +08:00
            return dt
        except Exception:
            return None
    recent_lite = [r for r in lite_hits if parse_ts(r.get("ts", "")) and parse_ts(r["ts"]) >= cutoff]
    recent_all = [r for r in live_rows if parse_ts(r.get("ts", "")) and parse_ts(r["ts"]) >= cutoff]
    return {
        "total_rows": len(live_rows),
        "lite_rows": len(lite_hits),
        "nonlite_rows": len(live_rows) - len(lite_hits),
        "last_lite_hit": lite_hits[-1] if lite_hits else None,
        "recent_48h_lite": len(recent_lite),
        "recent_48h_nonlite": len(recent_all) - len(recent_lite),
        "recent_48h_total": len(recent_all),
        "recent_48h_lite_rows": recent_lite,
    }


# ── 证据二 ──
def get_checkpy_blobs(repo, commit, lite_fulls):
    """用 git ls-tree 取每个 Lite case 的 check.py blob sha。"""
    blobs = {}
    for full in lite_fulls:
        path = f"{REF_SUBDIR}/{full}/check.py"
        out = git(repo, "ls-tree", commit, "--", path).strip()
        if not out:
            blobs[full] = None  # 缺失
            continue
        # 格式: 100755 blob <sha>\t<path>
        parts = out.split()
        blobs[full] = parts[2] if len(parts) >= 3 else None
    return blobs


def evidence_two(repo, baseline, head, lite_fulls):
    base_blobs = get_checkpy_blobs(repo, baseline, lite_fulls)
    head_blobs = get_checkpy_blobs(repo, head, lite_fulls)
    unchanged = sum(1 for f in lite_fulls if base_blobs[f] and head_blobs[f] and base_blobs[f] == head_blobs[f])
    missing_base = sum(1 for f in lite_fulls if not base_blobs[f])
    missing_head = sum(1 for f in lite_fulls if not head_blobs[f])
    changed = [(f, base_blobs[f], head_blobs[f]) for f in lite_fulls if base_blobs[f] != head_blobs[f]]
    # 总 sha256
    base_chain = hashlib.sha256()
    head_chain = hashlib.sha256()
    for f in lite_fulls:
        b = base_blobs[f] or "MISSING"
        h = head_blobs[f] or "MISSING"
        base_chain.update(b.encode())
        head_chain.update(h.encode())
    return {
        "baseline": baseline,
        "head": head,
        "missing_base": missing_base,
        "missing_head": missing_head,
        "unchanged": unchanged,
        "changed_count": len(changed),
        "changed_cases": changed,
        "total_sha256_base": base_chain.hexdigest(),
        "total_sha256_head": head_chain.hexdigest(),
        "total_same": base_chain.hexdigest() == head_chain.hexdigest(),
    }


# ── 证据三 ──
def lite_file_paths(repo, commit, lite_ids):
    """返回 Lite-500 的所有判分文件路径前缀集合（reference 子目录 + cases json）。"""
    paths = set()
    for cid in lite_ids:
        full = PREFIX + cid
        paths.add(f"{REF_SUBDIR}/{full}/")  # reference 子目录下任意文件
    # cases/<shard>/<case>.json — 用 git ls-tree 找
    return paths


def commits_touching_lite(repo, start, end, lite_fulls, lite_bares):
    """统计 (start, end] 区间内触及 Lite-500 判分文件的 commit 数。"""
    out = git(repo, "log", f"{start}..{end}", "--name-only", "--format=COMMIT_%H")
    blocks = out.split("COMMIT_")
    lite_prefixes = [f"{REF_SUBDIR}/{full}/" for full in lite_fulls]
    lite_case_names = set(lite_bares)  # cases/<shard>/<case>.json 用 bare 名匹配
    total_commits = 0
    lite_touch_commits = 0
    checkpy_touch_commits = 0
    for blk in blocks:
        blk = blk.strip()
        if not blk:
            continue
        lines = blk.split("\n")
        commit_hash = lines[0].strip()
        files = [l.strip() for l in lines[1:] if l.strip()]
        if not commit_hash or not files:
            continue
        total_commits += 1
        touched_lite = False
        touched_checkpy = False
        for fpath in files:
            for pfx in lite_prefixes:
                if fpath.startswith(pfx):
                    touched_lite = True
                    if fpath.endswith("/check.py"):
                        touched_checkpy = True
                    break
            # cases/<shard>/<case>.json
            # 注意：仓里 case JSON 文件名带前缀（EDA-Eval-DesignFlow-<bare>.json），
            # 而 lite_case_names 是 bare 名集合，必须先去前缀再匹配，否则会漏判。
            if fpath.startswith(CASES_SUBDIR + "/"):
                fname = os.path.basename(fpath)
                # 去掉 .json 后缀
                fname_noext = fname[:-5] if fname.endswith(".json") else fname
                # 再去 EDA-Eval-DesignFlow- 前缀（仓里文件名带前缀）
                if fname_noext.startswith(PREFIX):
                    fname_noext = fname_noext[len(PREFIX):]
                if fname_noext in lite_case_names:
                    touched_lite = True
        if touched_lite:
            lite_touch_commits += 1
        if touched_checkpy:
            checkpy_touch_commits += 1
    return total_commits, lite_touch_commits, checkpy_touch_commits


def evidence_three(repo, eval_dir, lite_fulls, lite_bares, head):
    """r1~r9 逐轮 repo_commit 漂移与 Lite-500 触及统计。"""
    rounds = []
    for r in range(1, 10):
        f = os.path.join(eval_dir, f"status_thermo_r{r}.repo_commit")
        start = None
        if os.path.isfile(f):
            with open(f) as fh:
                start = fh.read().strip()
        if r < 9:
            nf = os.path.join(eval_dir, f"status_thermo_r{r+1}.repo_commit")
            end = None
            if os.path.isfile(nf):
                with open(nf) as fh:
                    end = fh.read().strip()
            if r == 8:
                sf = os.path.join(eval_dir, f"status_thermo_r{r}.state")
                if os.path.isfile(sf):
                    for line in open(sf):
                        if line.startswith("end_commit="):
                            end = line.split("=", 1)[1].strip()
        else:
            end = head
        rounds.append({"round": r, "start": start, "end": end})

    results = []
    for rd in rounds:
        if not rd["start"] or not rd["end"]:
            results.append({**rd, "total": None, "lite_touch": None, "checkpy_touch": None})
            continue
        total, lite_t, ck_t = commits_touching_lite(repo, rd["start"], rd["end"], lite_fulls, lite_bares)
        results.append({**rd, "total": total, "lite_touch": lite_t, "checkpy_touch": ck_t})
    return results


def main():
    ap = argparse.ArgumentParser(description="thermo CLEAN 判据自查审查脚本")
    ap.add_argument("--eda-repo", default=DEFAULT_EDA_REPO)
    ap.add_argument("--baseline", default=DEFAULT_BASELINE, help="baseline commit (11-28 00:00)")
    ap.add_argument("--head", default=None, help="HEAD commit (default: git HEAD)")
    ap.add_argument("--lite-tsv", default=os.path.join(BENCH_DESIGNFLOW, "lite_health_all.tsv"))
    ap.add_argument("--live-tsv", default=os.path.join(BENCH_DESIGNFLOW, "live_eval_changes.tsv"))
    args = ap.parse_args()

    head = args.head or git(args.eda_repo, "rev-parse", "HEAD").strip()

    print("=" * 70)
    print("thermo CLEAN 判据自查审查 — 可复跑脚本")
    print("=" * 70)
    print(f"EDA-Flow-Bench repo : {args.eda_repo}")
    print(f"baseline (11-28 00:00): {args.baseline}")
    print(f"HEAD                 : {head}")
    print(f"Lite-500 TSV         : {args.lite_tsv}")
    print(f"live_eval TSV        : {args.live_tsv}")
    print()

    lite_fulls, lite_bares = load_lite_ids(args.lite_tsv)
    print(f"[Lite-500] 加载 {len(lite_fulls)} 个 case_id（{len(lite_bares)} 个唯一 bare 名）")

    # ── 证据一 ──
    print("\n" + "=" * 70)
    print("证据一：live_eval_changes.tsv 中落在 Lite-500 的行")
    print("=" * 70)
    live_rows = load_live_eval(args.live_tsv)
    e1 = evidence_one(lite_fulls, lite_bares, live_rows)
    print(f"总行数              : {e1['total_rows']}")
    print(f"落在 Lite-500 行数   : {e1['lite_rows']}")
    print(f"落在 non-Lite 行数   : {e1['nonlite_rows']}")
    if e1["last_lite_hit"]:
        lh = e1["last_lite_hit"]
        print(f"最后一次 Lite-500 行 : ts={lh.get('ts')} case_id={lh.get('case_id')} "
              f"jl {lh.get('jl_before')}->{lh.get('jl_after')} commit={lh.get('repo_commit','')[:10]}")
    print(f"最近48h Lite-500 行  : {e1['recent_48h_lite']}")
    print(f"最近48h non-Lite 行  : {e1['recent_48h_nonlite']}")
    print(f"最近48h 全表行数     : {e1['recent_48h_total']}")
    for r in e1["recent_48h_lite_rows"]:
        print(f"  - {r.get('ts')} {r.get('shard')} {r.get('case_id')} jl {r.get('jl_before')}->{r.get('jl_after')}")

    # ── 证据二 ──
    print("\n" + "=" * 70)
    print("证据二：Lite-500 check.py 文件内容哈希对比")
    print("=" * 70)
    e2 = evidence_two(args.eda_repo, args.baseline, head, lite_fulls)
    print(f"baseline            : {e2['baseline'][:12]}")
    print(f"HEAD                : {e2['head'][:12]}")
    print(f"check.py 缺失(baseline): {e2['missing_base']}")
    print(f"check.py 缺失(HEAD)    : {e2['missing_head']}")
    print(f"check.py 字节不变      : {e2['unchanged']}")
    print(f"check.py 实质变化      : {e2['changed_count']}")
    for c, b, h in e2["changed_cases"]:
        print(f"  - {c}: {b[:12]} -> {h[:12]}")
    print(f"总 sha256 (baseline) : {e2['total_sha256_base']}")
    print(f"总 sha256 (HEAD)     : {e2['total_sha256_head']}")
    print(f"总哈希相同           : {e2['total_same']}")

    # ── 证据三 ──
    print("\n" + "=" * 70)
    print("证据三：r1~r9 repo_commit 漂移 vs Lite-500 触及")
    print("=" * 70)
    e3 = evidence_three(args.eda_repo, os.path.join(args.eda_repo, "eval"), lite_fulls, lite_bares, head)
    print(f"{'轮':>3} {'start':>12} {'end':>12} {'区间commit':>10} {'Lite触及':>8} {'check.py触及':>12}")
    for rd in e3:
        print(f"r{rd['round']:<2} {(rd['start'] or 'N/A')[:12]:>12} {(rd['end'] or 'N/A')[:12]:>12} "
              f"{str(rd['total']):>10} {str(rd['lite_touch']):>8} {str(rd['checkpy_touch']):>12}")

    print("\n[done] 审查脚本执行完毕。结果应与 reports/thermo_clean_criteria_audit.md 一致。")


if __name__ == "__main__":
    main()
