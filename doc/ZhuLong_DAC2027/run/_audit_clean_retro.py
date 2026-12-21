#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
_audit_clean_retro.py — thermo CLEAN 判据回溯重算脚本（Lite-only 口径，2026-11-30 用户令）

新判据（覆盖 §二.4 与 §三.3）：
  CLEAN : 全程 0 FUSE / 0 额度耗尽 / 0 熔断，且本轮期间 Lite-500 的判分文件无实质变化
          (a) live_eval_changes.tsv 中 case_id 落在 Lite-500 的行（窗口内）= 0
          (b) git log (start, end] 触及 Lite-500 case 目录的 commit = 0
          (a) == 0 且 (b) == 0 ⇒ CLEAN
  MIXED : (a) 或 (b) 任一非 0 ⇒ 保留但单列，不入 3-run mean±std
  VOID  : FUSE / 额度耗尽 / 熔断 / harness bug（不变，VOID 优先）

回溯 r1~r14（含已 VOID 轮）。已 VOID 轮仍 VOID（VOID 优先），不回溯成 CLEAN。

用法：
  python3 run/_audit_clean_retro.py
  python3 run/_audit_clean_retro.py --eda-repo /nasdata/app.e0031982/code/EDA-Flow-Bench

依赖：git、python3 标准库。
"""
import argparse
import csv
import os
import subprocess
import sys
from datetime import datetime, timezone, timedelta

ZL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BENCH_DESIGNFLOW = os.path.join(ZL_ROOT, "benchmark", "designflow")
DEFAULT_EDA_REPO = "/nasdata/app.e0031982/code/EDA-Flow-Bench"
PREFIX = "EDA-Eval-DesignFlow-"
REF_SUBDIR = "benchmarks/EDA-Eval-DesignFlow/reference"
CASES_SUBDIR = "benchmarks/EDA-Eval-DesignFlow/cases"
TZ_CN = timezone(timedelta(hours=8))

# ── r1~r14 轮次元数据（来源：status_thermo_r*.repo_commit / .state / .meta / .end_commit）──
# void=True 表示该轮已 VOID（FUSE/额度耗尽/熔断/harness bug），VOID 优先，不回溯成 CLEAN
# end_commit: 用下一轮 start_commit 作为本轮 end_commit（与 _audit_clean.py evidence_three 一致），
#             有明确 end_commit/end_commit 文件的优先用之；r14 仍 running 用当前 HEAD。
# start_ts/end_ts: 墙钟窗口（+08:00），用于 live_eval_changes.tsv 的 ts 过滤。来源见注释。
ROUNDS = [
    # r,  start_commit,                              end_commit,                                 start_ts,                         end_ts,                           void,  src_note
    (1, "e7a9b669c3c0a15e5230895a1e15f32ef7dd0075", "2771644fb6078dbc6e7a14ba8bc7f29a0c1fee51", "2026-11-27T00:35:51+08:00", "2026-11-27T09:33:00+08:00", False, "meta.started UTC; end=r2 start"),
    (2, "2771644fb6078dbc6e7a14ba8bc7f29a0c1fee51", "924a14db401757032e5da2660ccc212f0559ec87", "2026-11-27T09:33:00+08:00", "2026-11-27T14:32:01+08:00", True,  "meta.ended_early UTC; VOID FUSE/quota"),
    (3, "924a14db401757032e5da2660ccc212f0559ec87", "8ca2f94125c4cf6396373198f95066e2ac4dd7b0", "2026-11-27T15:20:00+08:00", "2026-11-28T01:15:00+08:00", False, "meta.started UTC; end=r4 start (repo_commit mtime)"),
    (4, "8ca2f94125c4cf6396373198f95066e2ac4dd7b0", "91e823b762b2575675ab054541b7725557237074", "2026-11-28T01:15:00+08:00", "2026-11-28T09:37:00+08:00", False, "repo_commit mtime; end=repo_commit_end file"),
    (5, "f91941c56d36bbb1133614a5d808b14ddf9ccf3e", "2fb407ac47b93f789cc1025e67d963c79cd57861", "2026-11-28T09:44:00+08:00", "2026-11-28T18:44:00+08:00", False, "repo_commit mtime; end=end_commit file"),
    (6, "bbe79cca392940526fb0ac14e53385f5c88a3ab3", "1f43fcafcabd128b63d6d50ceaeb604123638eea", "2026-11-28T18:54:00+08:00", "2026-11-28T20:14:59+08:00", True,  "repo_commit mtime; end=killed_ts; VOID harness bug"),
    (7, "1f43fcafcabd128b63d6d50ceaeb604123638eea", "ecdec41705f3dddc2bf83f43f9081a4849e96032", "2026-11-28T20:19:55+08:00", "2026-11-29T05:28:00+08:00", False, "state.start_ts; state.end_ts"),
    (8, "ecdec41705f3dddc2bf83f43f9081a4849e96032", "cf223126ae2f9cc886aca784579dc64a6b8f5b04", "2026-11-29T05:49:00+08:00", "2026-11-29T06:52:00+08:00", True,  "state; VOID FUSE/额度耗尽"),
    (9, "28545670b9b3d263120203b04049f0956875dfe0", "4685673144e44c54eaf959fd4ffb1dad372f0620", "2026-11-29T07:38:00+08:00", "2026-11-29T12:54:00+08:00", True,  "state; VOID FUSE/额度耗尽"),
    (10, "4685673144e44c54eaf959fd4ffb1dad372f0620", "56745dfe0a1d335557f8afc7f9fc20c397addff3", "2026-11-29T13:21:00+08:00", "2026-11-29T13:48:00+08:00", True,  "state; VOID FUSE/额度耗尽 (3rd consecutive)"),
    (11, "35ae7e7fac3a2a95c831c73d505debe9c998d486", "6407687a325be37b28c7b6c1ee4d4010f1b0e514", "2026-11-29T14:38:00+08:00", "2026-11-29T14:49:00+08:00", True,  "state UTC; VOID FUSE (4th consecutive)"),
    (12, "1d0a3e910061a233cd3f68e0ad60b8dd2d338626", "01da9358796df683eb2d35ac61a88932b5f86c0b", "2026-11-29T16:01:00+08:00", "2026-11-29T16:12:00+08:00", True,  "state; end=r13 start (next round); VOID FUSE (5th)"),
    (13, "01da9358796df683eb2d35ac61a88932b5f86c0b", "5293da75797d5c5b6c6fea9fa452e2311f612423", "2026-11-29T18:06:00+08:00", "2026-11-30T03:14:00+08:00", False, "state; MIXED 现行口径"),
    (14, "495b72f9eedd86c9dd4200ff20a4bbccee0eb4e4", "0abe1bc9defc", "2026-11-30T03:32:00+08:00", "2026-11-30T12:41:00+08:00", False, "收口 12:41·500/500·Pass@1=13.79%·MIXED(27 Lite-500 触及 commit·1 check.py SkillToAether)"),
    (15, "2f838fa2fc29f3bdcf85535b3af316da2eef4267", "6a5e0f0762e1eb1120b8aa80469e98e366bf5876", "2026-11-30T13:11:00+08:00", "2026-11-30T23:06:00+08:00", False, "收口 23:06·500/500·Pass@1=14.20%·0 FUSE·end=r16 start"),
    (16, "6a5e0f0762e1eb1120b8aa80469e98e366bf5876", None, "2026-11-30T23:28:00+08:00", None, False, "收口 2026-12-01 08:51·500/500·Pass@1=19.71%·0 FUSE·end=HEAD at audit time"),
]


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(f"[git ERROR] git -C {repo} {' '.join(args)}\n{r.stderr}\n")
    return r.stdout


def normalize_cid(cid):
    cid = cid.strip()
    if cid.startswith(PREFIX):
        return cid, cid[len(PREFIX):]
    return PREFIX + cid, cid


def load_lite_ids(tsv_path):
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
    rows = []
    with open(tsv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            rows.append(row)
    return rows


def parse_ts(s):
    try:
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=TZ_CN)
        return dt
    except Exception:
        return None


def live_eval_lite_hits_in_window(live_rows, lite_bares, start_ts, end_ts):
    """返回窗口内 case_id 落在 Lite-500 的 live_eval_changes 行。"""
    s = parse_ts(start_ts)
    e = parse_ts(end_ts) if end_ts else datetime.now(TZ_CN)
    hits = []
    for row in live_rows:
        ts = parse_ts(row.get("ts", ""))
        if not ts:
            continue
        if s <= ts <= e:
            cid = row.get("case_id", "").strip()
            full, bare = normalize_cid(cid)
            if bare in lite_bares:
                hits.append(row)
    return hits


def commits_touching_lite(repo, start, end, lite_fulls, lite_bares):
    """统计 (start, end] 区间内触及 Lite-500 判分文件的 commit。
    返回 (total_commits, lite_touch_commits, lite_touch_details)。
    lite_touch_details = list of (commit_sha, short_msg, [lite_files_touched])"""
    out = git(repo, "log", f"{start}..{end}", "--name-only", "--format=COMMIT_%H|%s")
    blocks = out.split("COMMIT_")
    lite_prefixes = [f"{REF_SUBDIR}/{full}/" for full in lite_fulls]
    lite_case_names = set(lite_bares)
    total = 0
    lite_touch_commits = 0
    details = []
    for blk in blocks:
        blk = blk.strip()
        if not blk:
            continue
        lines = blk.split("\n")
        header = lines[0].strip()
        if not header:
            continue
        parts = header.split("|", 1)
        commit_hash = parts[0]
        msg = parts[1] if len(parts) > 1 else ""
        files = [l.strip() for l in lines[1:] if l.strip()]
        if not files:
            continue
        total += 1
        touched_lite_files = []
        for fpath in files:
            for pfx in lite_prefixes:
                if fpath.startswith(pfx):
                    touched_lite_files.append(fpath)
                    break
            if fpath.startswith(CASES_SUBDIR + "/"):
                fname = os.path.basename(fpath)
                fname_noext = fname[:-5] if fname.endswith(".json") else fname
                if fname_noext.startswith(PREFIX):
                    fname_noext = fname_noext[len(PREFIX):]
                if fname_noext in lite_case_names:
                    touched_lite_files.append(fpath)
        if touched_lite_files:
            lite_touch_commits += 1
            details.append((commit_hash, msg, touched_lite_files))
    return total, lite_touch_commits, details


def main():
    ap = argparse.ArgumentParser(description="thermo CLEAN Lite-only 回溯重算")
    ap.add_argument("--eda-repo", default=DEFAULT_EDA_REPO)
    ap.add_argument("--lite-tsv", default=os.path.join(BENCH_DESIGNFLOW, "lite_health_all.tsv"))
    ap.add_argument("--live-tsv", default=os.path.join(BENCH_DESIGNFLOW, "live_eval_changes.tsv"))
    args = ap.parse_args()

    head = git(args.eda_repo, "rev-parse", "HEAD").strip()
    print("=" * 78)
    print("thermo CLEAN 判据回溯重算（Lite-only 口径 · 2026-11-30 用户令）")
    print("=" * 78)
    print(f"EDA-Flow-Bench repo : {args.eda_repo}")
    print(f"HEAD (audit time)   : {head}")
    print(f"Lite-500 TSV        : {args.lite_tsv}")
    print(f"live_eval TSV       : {args.live_tsv}")
    print()

    lite_fulls, lite_bares = load_lite_ids(args.lite_tsv)
    print(f"[Lite-500] 加载 {len(lite_fulls)} 个 case_id（{len(lite_bares)} 个唯一 bare 名）")
    live_rows = load_live_eval(args.live_tsv)
    print(f"[live_eval_changes] 加载 {len(live_rows)} 行")
    print()

    # ── 逐轮回溯 ──
    print("=" * 78)
    print(f"{'轮':>3} {'start_commit':>12} {'end_commit':>12} {'窗口commit':>9} "
          f"{'Lite触commit':>12} {'LE-Lite行':>9} {'旧状态':>8} {'新状态':>8}")
    print("=" * 78)

    results = []
    clean_rounds = []  # (r, pass_at_1)
    for (r, start, end, start_ts, end_ts, void, note) in ROUNDS:
        # r14 仍 running: end = HEAD
        if end is None:
            end = head
        if end_ts is None:
            end_ts = datetime.now(TZ_CN).isoformat(timespec="seconds")

        # (a) live_eval_changes.tsv 窗口内 Lite-500 行
        le_lite_hits = live_eval_lite_hits_in_window(live_rows, lite_bares, start_ts, end_ts)
        le_lite_count = len(le_lite_hits)

        # (b) git log (start, end] 触及 Lite-500 判分文件的 commit
        total_commits, lite_touch, details = commits_touching_lite(
            args.eda_repo, start, end, lite_fulls, lite_bares)

        # 旧状态
        old_status = "VOID" if void else "MIXED"  # 现行口径下非 VOID 即 MIXED（无 CLEAN 出现过）

        # 新状态（Lite-only 口径）
        if void:
            new_status = "VOID"
        elif le_lite_count > 0 or lite_touch > 0:
            new_status = "MIXED"
        else:
            new_status = "CLEAN"

        print(f"r{r:<2} {start[:12]:>12} {end[:12]:>12} {total_commits:>9} "
              f"{lite_touch:>12} {le_lite_count:>9} {old_status:>8} {new_status:>8}")

        results.append({
            "round": r,
            "start": start,
            "end": end,
            "start_ts": start_ts,
            "end_ts": end_ts,
            "total_commits": total_commits,
            "lite_touch_commits": lite_touch,
            "lite_touch_details": details,
            "le_lite_count": le_lite_count,
            "le_lite_hits": le_lite_hits,
            "void": void,
            "old_status": old_status,
            "new_status": new_status,
            "note": note,
        })

    # ── CLEAN 轮统计 ──
    print()
    print("=" * 78)
    print("CLEAN 轮统计（Lite-only 口径）")
    print("=" * 78)
    clean_list = [r for r in results if r["new_status"] == "CLEAN"]
    print(f"CLEAN 轮数: {len(clean_list)}")
    for r in clean_list:
        print(f"  - r{r['round']}: start {r['start'][:12]} end {r['end'][:12]} "
              f"({r['total_commits']} commit, 0 Lite 触及, 0 LE-Lite 行)")
    if len(clean_list) >= 3:
        print(f"\n≥3 个 CLEAN 轮 ⇒ 可算 3-run mean±std")
    else:
        print(f"\n<3 个 CLEAN 轮 ⇒ 继续体温计循环等凑齐")

    # ── MIXED 轮的污染来源明细 ──
    print()
    print("=" * 78)
    print("MIXED 轮污染来源明细（非 VOID）")
    print("=" * 78)
    for r in results:
        if r["new_status"] != "MIXED":
            continue
        print(f"\n--- r{r['round']} ---")
        print(f"  窗口: {r['start_ts']} → {r['end_ts']}")
        print(f"  commit 区间: {r['start'][:12]} → {r['end'][:12]} ({r['total_commits']} commit)")
        print(f"  Lite-500 判分文件触及 commit: {r['lite_touch_commits']}")
        for sha, msg, files in r["lite_touch_details"]:
            print(f"    - {sha[:10]} {msg[:60]}")
            for f in files:
                print(f"        · {f}")
        print(f"  live_eval_changes 窗口内 Lite-500 行: {r['le_lite_count']}")
        for row in r["le_lite_hits"]:
            print(f"    - {row.get('ts')} {row.get('shard')} {row.get('case_id')} "
                  f"jl {row.get('jl_before')}->{row.get('jl_after')}")

    # ── JSON 汇总（供报告生成用）──
    import json
    summary = {
        "audit_time": datetime.now(TZ_CN).isoformat(timespec="seconds"),
        "head": head,
        "rounds": [
            {
                "round": r["round"],
                "start_commit": r["start"],
                "end_commit": r["end"],
                "start_ts": r["start_ts"],
                "end_ts": r["end_ts"],
                "total_commits": r["total_commits"],
                "lite_touch_commits": r["lite_touch_commits"],
                "le_lite_count": r["le_lite_count"],
                "old_status": r["old_status"],
                "new_status": r["new_status"],
                "note": r["note"],
            } for r in results
        ],
        "clean_count": len(clean_list),
        "clean_rounds": [r["round"] for r in clean_list],
    }
    out_json = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "reports", "thermo_clean_retro_summary.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"\n[JSON 汇总已写入] {out_json}")
    print("[done] 回溯重算完毕。")


if __name__ == "__main__":
    main()
