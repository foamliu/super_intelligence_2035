#!/usr/bin/env python3
"""adaptive_429_watcher.py — 旁挂 watcher：轮询 gw_proxy 日志 → 429 反馈给 adaptive_concurrency。

用户令 2026-12-14「429 自适应回退」§A/§C：
  遇 429 ⇒ 降并发/暂停；clean 窗口 ⇒ 爬坡找最优并发。本 watcher 把 gw_proxy 的真实 429
  计数按 run_tag 独立喂给 adaptive_concurrency.py 的慢决策状态机（per-run_tag 状态文件）。

它会：
  1. 按 glob 找到本组（run_tag）的 gw_proxy 日志；
  2. 增量读取（记字节 offset，重启安全）并统计新出现的 429 命中行；
  3. 有新增 429 ⇒ `adaptive_concurrency.record("429", count=delta, run_tag)`；
     无新增 ⇒ `record("ok", run_tag)`（保持 last_ok 新鲜度）；
  4. 每次轮询打印当前建议并发（next），供运维/launch 参考。

用法：
  python3 adaptive_429_watcher.py --run-tag 1213_deepseek6x500 --once
  python3 adaptive_429_watcher.py --run-tag 1213_deepseek6x500 --interval 60
  python3 adaptive_429_watcher.py --run-tag 1213_deepseek6x500 \
      --log-glob '/tmp/gw_proxy_1213_deepseek6x500_arm*.log'
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import adaptive_concurrency as ac  # noqa: E402

MANIFEST_DIR = HERE / "manifests"


def offset_file_for(run_tag: str) -> Path:
    slug = ac._safe_slug(run_tag)
    return MANIFEST_DIR / f"adaptive_429_watcher_offsets_{slug}.json"


def default_globs(run_tag: str) -> list[str]:
    """按 run_tag 覆盖三种历史命名约定（新通用 / TB / 旧无 tag）。"""
    slug = run_tag
    return [
        f"/tmp/gw_proxy_{slug}_arm*.log",
        f"/tmp/gw_proxy_{slug}_tb_arm*.log",
    ]


def load_offsets(p: Path) -> dict:
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_offsets(p: Path, offs: dict) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(offs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def count_new_429(log_path: str, offs: dict) -> int:
    """增量统计 log 里新增的 429 命中行数，并推进 offset。返回新增命中数。"""
    p = Path(log_path)
    if not p.exists():
        return 0
    size = p.stat().st_size
    start = offs.get(log_path, 0)
    if start > size:
        # 日志被截断/轮转：从头重读
        start = 0
    hits = 0
    if size > start:
        with p.open("r", encoding="utf-8", errors="replace") as fh:
            fh.seek(start)
            for line in fh:
                if ac.QUOTA_RE.search(line):
                    hits += 1
    offs[log_path] = size
    return hits


def poll_once(run_tag: str, log_globs: list[str], offs: dict) -> int:
    files: set[str] = set()
    for g in log_globs:
        files.update(glob.glob(g))
    delta = 0
    for f in sorted(files):
        delta += count_new_429(f, offs)
    if delta > 0:
        ac.record("429", count=delta, state_path=ac.state_path_for(run_tag),
                  events_path=ac.events_path_for(run_tag), note=f"watcher {len(files)} logs")
    else:
        ac.record("ok", state_path=ac.state_path_for(run_tag),
                  events_path=ac.events_path_for(run_tag), note=f"watcher {len(files)} logs")
    return delta


def main() -> int:
    ap = argparse.ArgumentParser(description="gw_proxy 429 → adaptive_concurrency 旁挂 watcher")
    ap.add_argument("--run-tag", default=(os.environ.get("HARNESS_RUN_TAG")
                                          or os.environ.get("RUN_TAG") or ""),
                    help="实验组 tag（默认取 HARNESS_RUN_TAG/RUN_TAG）")
    ap.add_argument("--log-glob", action="append", default=None,
                    help="gw_proxy 日志 glob（可多次；默认按 run_tag 派生）")
    ap.add_argument("--interval", type=int, default=60, help="轮询间隔秒数（默认 60）")
    ap.add_argument("--once", action="store_true", help="只轮询一次后退出")
    args = ap.parse_args()

    if not args.run_tag:
        print("ERROR: 需要 --run-tag 或设置 HARNESS_RUN_TAG/RUN_TAG", file=sys.stderr)
        return 2

    log_globs = args.log_glob or default_globs(args.run_tag)
    offs_p = offset_file_for(args.run_tag)
    offs = load_offsets(offs_p)

    print(f"[watcher] run_tag={args.run_tag}  globs={log_globs}  interval={args.interval}s")

    while True:
        delta = poll_once(args.run_tag, log_globs, offs)
        save_offsets(offs_p, offs)
        state_path = ac.state_path_for(args.run_tag)
        # tick 而非 decide：把 clean_ramp 的"升"真正落到状态文件（decide 只读不落盘，
        # 否则并发只会降（429）不会升，永远被钉在 floor，违背"找到最优并发"用户令）。
        st = ac.tick(ac.load_state(state_path), ac.now_cst(), state_path=state_path)
        target, reason = ac.decide(st, ac.now_cst())
        print(f"[watcher {time.strftime('%H:%M:%S')}] 新429={delta}  "
              f"current={st.get('current')}  next={target}  ({reason})",
              flush=True)
        if args.once:
            return 0
        time.sleep(args.interval)


if __name__ == "__main__":
    raise SystemExit(main())
