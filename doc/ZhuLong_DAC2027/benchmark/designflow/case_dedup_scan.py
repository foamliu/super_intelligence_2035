#!/usr/bin/env python3
"""case_dedup_scan.py — case 级语义去重扫描工具（纯标准库）

解决 trace_ledger.py 覆盖不到的 case 级重复：
  - 同 trace_source.session_file 出多个 case（违反 1-trace-1-case 互斥）
  - 跨 trace 但 prompt/check.py 高度相似（跨 shard 协调失败或 -v2 派生）

输出 TSV，交 4 shard 人工裁决（retire 一个 / 标 subtask_id / 保留）。

用法：
  python3 case_dedup_scan.py --cases-dir <path> --out <path> [--threshold 0.6] [--ngram 4]

判定逻辑（verdict_hint）：
  SAME_TRACE_DUP     同 trace + prompt_jaccard >= threshold   → 疑似真重复，应 retire 一个
  SAME_TRACE_SUBTASK 同 trace + prompt_jaccard <  threshold   → 同 trace 不同子任务，需标 subtask_id
  V2_PAIR            case_id 仅后缀 -v2 / -001-v2 差异        → 修订版对，应 retire 旧版
  CROSS_TRACE_DUP    跨 trace + prompt_jaccard >= threshold+0.1 → 跨 trace 真重复
"""
import argparse
import glob
import hashlib
import json
import os
import re
from collections import defaultdict


def normalize_text(s):
    """lowercase + 折叠空白 + 去标点，保留 token"""
    if not s:
        return ""
    s = s.lower()
    # 折叠各种空白
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def ngrams(text, n=4):
    """字符级 n-gram 集合（对 prompt 短文本鲁棒）"""
    text = normalize_text(text)
    if len(text) < n:
        return {text} if text else set()
    return {text[i:i+n] for i in range(len(text) - n + 1)}


def jaccard(set_a, set_b):
    if not set_a or not set_b:
        return 0.0
    inter = len(set_a & set_b)
    union = len(set_a | set_b)
    return inter / union if union else 0.0


def sha16(text):
    return hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:16]


def load_cases(cases_dir):
    """加载全仓 case，返回 list of dict"""
    cases = []
    for shard in ("A", "B", "C", "D"):
        for path in sorted(glob.glob(os.path.join(cases_dir, shard, "*.json"))):
            try:
                with open(path, encoding="utf-8") as f:
                    d = json.load(f)
            except Exception as e:
                continue
            tid = os.path.splitext(os.path.basename(path))[0]
            meta = d.get("metadata", {})
            ts = meta.get("trace_source", {})
            if not isinstance(ts, dict):
                ts = {}
            prompt = d.get("prompt", "")
            if isinstance(prompt, list):
                prompt = " ".join(str(p) for p in prompt)
            check = d.get("test", "")
            cases.append({
                "case_id": tid,
                "shard": shard,
                "domain": meta.get("domain", "?"),
                "session_file": ts.get("session_file", ""),
                "prompt": prompt,
                "check": check,
                "check_sha16": sha16(check),
                "check_len": len(check),
                "retired": meta.get("status", "") == "retired" or "retired" in tid.lower(),
                "prompt_ngrams": ngrams(prompt, 4),
                "check_ngrams": ngrams(check, 6),
            })
    return cases


def is_v2_pair(a, b):
    """case_id 仅 -v2 后缀差异"""
    a2 = re.sub(r"-v\d+$", "", a)
    b2 = re.sub(r"-v\d+$", "", b)
    return a2 == b2 and a != b


def scan(cases, threshold):
    """扫描全部疑似重复对"""
    # 1. 同 trace 组
    by_trace = defaultdict(list)
    for c in cases:
        if c["session_file"]:
            by_trace[c["session_file"]].append(c)

    pairs = []
    seen_pairs = set()

    for sf, group in by_trace.items():
        if len(group) < 2:
            continue
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                a, b = group[i], group[j]
                key = tuple(sorted([a["case_id"], b["case_id"]]))
                if key in seen_pairs:
                    continue
                seen_pairs.add(key)
                pj = jaccard(a["prompt_ngrams"], b["prompt_ngrams"])
                cj = jaccard(a["check_ngrams"], b["check_ngrams"])
                same_check = a["check_sha16"] == b["check_sha16"]
                if is_v2_pair(a["case_id"], b["case_id"]):
                    hint = "V2_PAIR"
                elif pj >= threshold:
                    hint = "SAME_TRACE_DUP"
                else:
                    hint = "SAME_TRACE_SUBTASK"
                pairs.append((a, b, pj, cj, same_check, 1, hint))

    # 2. 跨 trace 同 domain 扫描（按 domain 分组减少比对量）
    by_domain = defaultdict(list)
    for c in cases:
        if c["retired"]:
            continue  # retired 不参与跨 trace 扫描
        by_domain[c["domain"]].append(c)

    cross_threshold = threshold + 0.1  # 跨 trace 门槛更高
    for dom, group in by_domain.items():
        n = len(group)
        for i in range(n):
            for j in range(i + 1, n):
                a, b = group[i], group[j]
                # 同 trace 已在第 1 步覆盖
                if a["session_file"] and a["session_file"] == b["session_file"]:
                    continue
                key = tuple(sorted([a["case_id"], b["case_id"]]))
                if key in seen_pairs:
                    continue
                # 快速过滤：check.py sha 相同（直接判重）
                same_check = a["check_sha16"] == b["check_sha16"]
                if not same_check:
                    # 先算 prompt（便宜），低于门槛跳过 check
                    pj = jaccard(a["prompt_ngrams"], b["prompt_ngrams"])
                    if pj < cross_threshold:
                        continue
                    cj = jaccard(a["check_ngrams"], b["check_ngrams"])
                else:
                    pj = jaccard(a["prompt_ngrams"], b["prompt_ngrams"])
                    cj = 1.0
                if pj >= cross_threshold or same_check:
                    seen_pairs.add(key)
                    hint = "CROSS_TRACE_DUP"
                    if is_v2_pair(a["case_id"], b["case_id"]):
                        hint = "V2_PAIR"
                    pairs.append((a, b, pj, cj, same_check, 0, hint))

    return pairs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases-dir", required=True,
                    help="cases 目录（含 A/B/C/D 子目录）")
    ap.add_argument("--out", required=True, help="输出 TSV 路径")
    ap.add_argument("--threshold", type=float, default=0.6,
                    help="prompt jaccard 阈值（同 trace），默认 0.6")
    ap.add_argument("--ngram", type=int, default=4, help="prompt n-gram size")
    args = ap.parse_args()

    cases = load_cases(args.cases_dir)
    active = [c for c in cases if not c["retired"]]
    print(f"加载 case: {len(cases)} (active {len(active)}, retired {len(cases)-len(active)})")

    pairs = scan(cases, args.threshold)
    # 排序：verdict_hint 优先级 + prompt_jaccard 降序
    hint_order = {"SAME_TRACE_DUP": 0, "V2_PAIR": 1, "CROSS_TRACE_DUP": 2,
                  "SAME_TRACE_SUBTASK": 3}
    pairs.sort(key=lambda x: (hint_order.get(x[6], 9), -x[2]))

    header = ["case_id_a", "case_id_b", "shard_a", "shard_b", "domain_a",
              "domain_b", "same_trace", "prompt_jaccard", "check_jaccard",
              "check_same_sha", "check_len_a", "check_len_b",
              "session_file_a", "session_file_b", "retired_a", "retired_b",
              "verdict_hint"]
    with open(args.out, "w", encoding="utf-8") as f:
        f.write("\t".join(header) + "\n")
        for a, b, pj, cj, same_ck, same_tr, hint in pairs:
            row = [
                a["case_id"], b["case_id"], a["shard"], b["shard"],
                a["domain"], b["domain"], str(same_tr),
                "%.3f" % pj, "%.3f" % cj, str(int(same_ck)),
                str(a["check_len"]), str(b["check_len"]),
                a["session_file"][:80], b["session_file"][:80],
                str(int(a["retired"])), str(int(b["retired"])),
                hint,
            ]
            f.write("\t".join(row) + "\n")

    # 汇总
    from collections import Counter
    hint_cnt = Counter(p[6] for p in pairs)
    print(f"\n疑似重复对总数: {len(pairs)}")
    for h, n in hint_cnt.most_common():
        print(f"  {h}: {n}")
    print(f"\n输出: {args.out}")


if __name__ == "__main__":
    main()
