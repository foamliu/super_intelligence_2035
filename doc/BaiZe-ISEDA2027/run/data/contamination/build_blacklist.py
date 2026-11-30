#!/usr/bin/env python3
"""
build_blacklist.py — 从 PyAether 评测集构建 13-gram 污染黑名单指纹库

用法:
    python3 build_blacklist.py \
        --eval-jsonl /path/to/EDA-Eval-PyAether-v20260311.jsonl \
        --output-dir /path/to/contamination/

产出:
    1. blacklist_ngrams.json   — 13-gram 哈希集合（供扫描器加载）
    2. blacklist_entry_points.txt — entry_point 函数名列表（精确匹配）
    3. blacklist_summary.json  — 统计摘要（任务数、n-gram 数、去重后数等）

设计:
    - 对每个任务的 prompt + test 字段提取字符级 13-gram
    - 归一化: 转小写 + 连续空白压缩为单空格 + 去首尾空白
    - 用 SHA256 前 8 字节 (uint64) 哈希存储，节省内存
    - entry_point 函数名单独提取，做精确匹配（函数名短，n-gram 无意义）
    - 同时记录每个 13-gram 的来源 task_id，便于追溯

判据（写入 blacklist_summary.json）:
    - 扫描器发现 training 数据中存在任一 blacklist 13-gram → 标记为命中
    - entry_point 精确匹配 → 标记为命中
    - 命中数 / 文档数 > 阈值 (默认 0.01%) → 整个源标记为污染
"""

import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path


def normalize_text(text: str) -> str:
    """归一化文本：转小写 + 连续空白压缩 + 去首尾空白"""
    text = text.lower()
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def extract_ngrams(text: str, n: int = 13) -> list:
    """从归一化文本中提取词级 n-gram（按空白分词，标准 NLP 去污染口径）
    
    参考: GPT-3 decontamination (Brown et al. 2020) 使用 word-level 13-gram。
    词级 13-gram = 13 个连续词，比字符级 13-gram（≈2-3 词）更具区分性。
    """
    normalized = normalize_text(text)
    words = normalized.split()
    if len(words) < n:
        return []
    return [' '.join(words[i:i + n]) for i in range(len(words) - n + 1)]


def hash_ngram(ngram: str) -> int:
    """将 n-gram 哈希为 uint64（SHA256 前 8 字节）"""
    h = hashlib.sha256(ngram.encode('utf-8')).digest()
    return int.from_bytes(h[:8], 'little')


def build_blacklist(eval_jsonl_path: str, output_dir: str, n: int = 13):
    """构建黑名单指纹库（PyAether 评测集）"""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 加载评测集
    tasks = []
    with open(eval_jsonl_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            tasks.append(json.loads(line))

    print(f"[build_blacklist] Loaded {len(tasks)} tasks from {eval_jsonl_path}")

    # 提取 n-gram 哈希
    ngram_hashes = set()
    ngram_source = {}  # hash -> task_id (first occurrence)
    entry_points = set()

    for task in tasks:
        task_id = task.get('task_id', 'unknown')
        prompt = task.get('prompt', '')
        test = task.get('test', '')
        entry_point = task.get('entry_point', '')

        # 合并 prompt + test 作为检测文本
        combined = prompt + '\n' + test
        ngrams = extract_ngrams(combined, n)

        for ng in ngrams:
            h = hash_ngram(ng)
            if h not in ngram_hashes:
                ngram_hashes.add(h)
                ngram_source[h] = task_id

        # entry_point 精确匹配（只保留 ≥3 字符，避免 "f"/"bf" 误报）
        if entry_point and len(entry_point) >= 3:
            entry_points.add(entry_point)

    print(f"[build_blacklist] Extracted {len(ngram_hashes)} unique {n}-grams (from "
          f"{sum(len(extract_ngrams(t.get('prompt','')+t.get('test',''), n)) for t in tasks)} total)")
    print(f"[build_blacklist] Extracted {len(entry_points)} entry_points")

    # 保存 n-gram 哈希集合
    ngrams_path = output_dir / 'blacklist_ngrams.json'
    with open(ngrams_path, 'w', encoding='utf-8') as f:
        json.dump({
            'n': n,
            'total_hashes': len(ngram_hashes),
            'hashes': sorted(list(ngram_hashes)),
        }, f)
    print(f"[build_blacklist] Saved n-gram hashes to {ngrams_path}")

    # 保存 entry_points
    ep_path = output_dir / 'blacklist_entry_points.txt'
    with open(ep_path, 'w', encoding='utf-8') as f:
        for ep in sorted(entry_points):
            f.write(ep + '\n')
    print(f"[build_blacklist] Saved entry_points to {ep_path}")

    # 保存 source mapping（用于追溯）
    source_path = output_dir / 'blacklist_source_map.json'
    with open(source_path, 'w', encoding='utf-8') as f:
        # 只保存前 1000 个用于调试（完整 map 太大）
        sample = dict(list(ngram_source.items())[:1000])
        json.dump({
            'note': 'First 1000 hash->task_id mappings for debugging',
            'total_mappings': len(ngram_source),
            'sample': sample,
        }, f, indent=2)

    # 保存统计摘要
    summary_path = output_dir / 'blacklist_summary.json'
    summary = {
        'eval_file': os.path.basename(eval_jsonl_path),
        'eval_path': eval_jsonl_path,
        'num_tasks': len(tasks),
        'ngram_size': n,
        'total_ngram_extractions': sum(
            len(extract_ngrams(t.get('prompt', '') + t.get('test', ''), n))
            for t in tasks
        ),
        'unique_ngram_hashes': len(ngram_hashes),
        'unique_entry_points': len(entry_points),
        'entry_points': sorted(list(entry_points)),
        'threshold_doc_level': 0.01,  # % 命中文档占比阈值
        'threshold_match_level': 1,    # 单个文档命中 n-gram 数阈值
        'normalization': 'lowercase + whitespace_collapse + strip (word-level n-gram)',
        'hash_method': 'SHA256 first 8 bytes -> uint64',
        'created_by': 'build_blacklist.py',
    }
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"[build_blacklist] Saved summary to {summary_path}")

    return summary


def main():
    parser = argparse.ArgumentParser(
        description='Build 13-gram contamination blacklist from PyAether eval set'
    )
    parser.add_argument(
        '--eval-jsonl',
        required=True,
        help='Path to EDA-Eval-PyAether-v20260311.jsonl'
    )
    parser.add_argument(
        '--output-dir',
        required=True,
        help='Output directory for blacklist files'
    )
    parser.add_argument(
        '--n',
        type=int,
        default=13,
        help='N-gram size (default: 13)'
    )
    parser.add_argument(
        '--all',
        action='store_true',
        help='Build combined blacklist from PyAether + all benchmarks'
    )
    parser.add_argument(
        '--benchmarks-dir',
        default='/nas_user/app.e0031982/datasets/benchmarks',
        help='Directory containing benchmark JSONL files'
    )
    args = parser.parse_args()

    if not os.path.exists(args.eval_jsonl):
        print(f"ERROR: eval jsonl not found: {args.eval_jsonl}", file=sys.stderr)
        sys.exit(1)

    if args.all:
        build_all_blacklists(args.eval_jsonl, args.benchmarks_dir,
                             args.output_dir, args.n)
    else:
        build_blacklist(args.eval_jsonl, args.output_dir, args.n)


def build_all_blacklists(pyaether_path, benchmarks_dir, output_dir, n=13):
    """构建所有评测集的合并黑名单（PyAether + HumanEval + MBPP + GSM8K + MATH + SWE-bench）"""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    ngram_hashes = set()
    entry_points = set()
    source_counts = {}

    # 字段映射：不同 benchmark 的文本字段名不同
    benchmark_configs = [
        ('pyaether', pyaether_path, ['prompt', 'test']),
        ('humaneval', os.path.join(benchmarks_dir, 'humaneval.jsonl'),
         ['prompt', 'test', 'canonical_solution']),
        ('mbpp', os.path.join(benchmarks_dir, 'mbpp.jsonl'),
         ['prompt', 'test_list', 'code']),
        ('gsm8k', os.path.join(benchmarks_dir, 'gsm8k.jsonl'),
         ['question', 'answer']),
        ('math', os.path.join(benchmarks_dir, 'math.jsonl'),
         ['problem', 'solution']),
        ('swebench', os.path.join(benchmarks_dir, 'swebench.jsonl'),
         ['problem_statement', 'patch']),
    ]

    for name, path, fields in benchmark_configs:
        if not os.path.exists(path):
            print(f"[build_all] SKIP {name}: file not found: {path}")
            continue

        tasks = []
        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                tasks.append(json.loads(line))

        count_before = len(ngram_hashes)
        for task in tasks:
            combined = ''
            for field in fields:
                val = task.get(field, '')
                if isinstance(val, list):
                    val = ' '.join(str(v) for v in val)
                combined += str(val) + '\n'
            ngrams = extract_ngrams(combined, n)
            for ng in ngrams:
                ngram_hashes.add(hash_ngram(ng))

            # entry_point extraction (only for code benchmarks, ≥3 chars)
            ep = task.get('entry_point', '')
            if ep and len(ep) >= 3:
                entry_points.add(ep)

        source_counts[name] = {
            'tasks': len(tasks),
            'new_ngrams': len(ngram_hashes) - count_before,
            'path': path,
        }
        print(f"[build_all] {name}: {len(tasks)} tasks, "
              f"+{len(ngram_hashes) - count_before} n-grams")

    # Save combined blacklist
    ngrams_path = output_dir / 'blacklist_ngrams.json'
    with open(ngrams_path, 'w', encoding='utf-8') as f:
        json.dump({'n': n, 'total_hashes': len(ngram_hashes),
                   'hashes': sorted(list(ngram_hashes))}, f)

    ep_path = output_dir / 'blacklist_entry_points.txt'
    with open(ep_path, 'w', encoding='utf-8') as f:
        for ep in sorted(entry_points):
            f.write(ep + '\n')

    summary_path = output_dir / 'blacklist_summary.json'
    summary = {
        'eval_sources': source_counts,
        'num_total_tasks': sum(s['tasks'] for s in source_counts.values()),
        'ngram_size': n,
        'unique_ngram_hashes': len(ngram_hashes),
        'unique_entry_points': len(entry_points),
        'entry_points': sorted(list(entry_points)),
        'threshold_doc_level': 0.01,
        'threshold_match_level': 1,
        'normalization': 'lowercase + whitespace_collapse + strip (word-level n-gram)',
        'hash_method': 'SHA256 first 8 bytes -> uint64',
        'created_by': 'build_blacklist.py (build_all_blacklists)',
    }
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print(f"\n[build_all] TOTAL: {len(ngram_hashes)} unique n-grams, "
          f"{len(entry_points)} entry_points from "
          f"{sum(s['tasks'] for s in source_counts.values())} tasks")
    return summary


if __name__ == '__main__':
    main()
