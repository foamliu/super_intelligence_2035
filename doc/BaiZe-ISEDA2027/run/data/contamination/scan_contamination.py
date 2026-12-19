#!/usr/bin/env python3
"""
scan_contamination.py — 扫描训练数据文件，检测与 PyAether 评测集的 n-gram 重叠

用法:
    # 扫描单个 parquet 文件
    python3 scan_contamination.py \
        --blacklist-dir /path/to/contamination/ \
        --input /path/to/data.parquet \
        --text-column content \
        --output /path/to/scan_result.json

    # 扫描整个目录（递归找 parquet）
    python3 scan_contamination.py \
        --blacklist-dir /path/to/contamination/ \
        --input-dir /path/to/datasets/ \
        --text-column content \
        --output /path/to/scan_result.json \
        --workers 8

判据:
    - 文档级：某文档命中 ≥ 1 个 n-gram → 标记为 contaminated
    - 源级：contaminated 文档数 / 总文档数 > threshold_doc_level (%) → CONTAMINATED
    - 有命中但未超阈值 → WARNING
    - 无命中 → CLEAN
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path


def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def hash_ngram(ngram: str) -> int:
    h = hashlib.sha256(ngram.encode('utf-8')).digest()
    return int.from_bytes(h[:8], 'little')


def load_blacklist(blacklist_dir: str):
    bl_dir = Path(blacklist_dir)
    ng_path = bl_dir / 'blacklist_ngrams.json'
    with open(ng_path, 'r') as f:
        ng_data = json.load(f)
    ngram_hashes = set(ng_data['hashes'])
    n = ng_data['n']

    ep_path = bl_dir / 'blacklist_entry_points.txt'
    entry_points = set()
    with open(ep_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line:
                entry_points.add(line)

    # Pre-compile word-boundary regex patterns for entry_points
    import re as _re
    ep_patterns = []
    for ep in entry_points:
        try:
            ep_patterns.append((_re.compile(r'(?<![a-zA-Z0-9_])' + _re.escape(ep) + r'(?![a-zA-Z0-9_])'), ep))
        except _re.error:
            pass

    summary_path = bl_dir / 'blacklist_summary.json'
    with open(summary_path, 'r') as f:
        summary = json.load(f)

    print(f"[scan] Loaded blacklist: {len(ngram_hashes)} n-gram hashes, "
          f"{len(entry_points)} entry_points, n={n}")
    return ngram_hashes, ep_patterns, n, summary


def scan_text(text: str, ngram_hashes: set, ep_patterns: list, n: int,
              use_ep: bool = False):
    normalized = normalize_text(text)
    words = normalized.split()
    ngram_hits = 0
    if len(words) >= n:
        for i in range(len(words) - n + 1):
            ng = ' '.join(words[i:i + n])
            h = hash_ngram(ng)
            if h in ngram_hashes:
                ngram_hits += 1

    # entry_point 匹配默认关闭（common words 如 "solution"/"search" 误报率高）
    ep_hits = []
    if use_ep:
        for pattern, ep in ep_patterns:
            if pattern.search(text):
                ep_hits.append(ep)

    return {
        'ngram_hits': ngram_hits,
        'entry_point_hits': ep_hits,
        'contaminated': ngram_hits > 0 or len(ep_hits) > 0,
    }


def scan_parquet_file(file_path, text_column, ngram_hashes, ep_patterns, n, use_ep=False):
    try:
        import pyarrow.parquet as pq
        table = pq.read_table(file_path, columns=[text_column])
        texts = table.column(text_column).to_pylist()
    except Exception:
        import pandas as pd
        df = pd.read_parquet(file_path, columns=[text_column])
        texts = df[text_column].tolist()

    results = []
    for i, text in enumerate(texts):
        text = str(text) if text else ''
        result = scan_text(text, ngram_hashes, ep_patterns, n, use_ep)
        result['doc_index'] = i
        result['text_preview'] = text[:200]
        results.append(result)

    return {
        'file': str(file_path),
        'total_docs': len(results),
        'contaminated_docs': sum(1 for r in results if r['contaminated']),
        'total_ngram_hits': sum(r['ngram_hits'] for r in results),
        'total_ep_hits': sum(len(r['entry_point_hits']) for r in results),
        'doc_results': [r for r in results if r['contaminated']],
    }


def scan_jsonl_file(file_path, text_column, ngram_hashes, ep_patterns, n, use_ep=False):
    results = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                text = obj.get(text_column, obj.get('content', obj.get('text', '')))
                if text is None:
                    text = ''
                text = str(text)
            except (json.JSONDecodeError, Exception):
                text = line
            try:
                result = scan_text(text, ngram_hashes, ep_patterns, n, use_ep)
                result['doc_index'] = i
                result['text_preview'] = text[:200]
                results.append(result)
            except Exception:
                results.append({'doc_index': i, 'ngram_hits': 0,
                                'entry_point_hits': [], 'contaminated': False,
                                'text_preview': text[:200]})

    return {
        'file': str(file_path),
        'total_docs': len(results),
        'contaminated_docs': sum(1 for r in results if r['contaminated']),
        'total_ngram_hits': sum(r['ngram_hits'] for r in results),
        'total_ep_hits': sum(len(r['entry_point_hits']) for r in results),
        'doc_results': [r for r in results if r['contaminated']],
    }


def scan_text_file(file_path, ngram_hashes, ep_patterns, n, use_ep=False):
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        text = f.read()
    result = scan_text(text, ngram_hashes, ep_patterns, n, use_ep)
    result['doc_index'] = 0
    result['text_preview'] = text[:200]
    return {
        'file': str(file_path),
        'total_docs': 1,
        'contaminated_docs': 1 if result['contaminated'] else 0,
        'total_ngram_hits': result['ngram_hits'],
        'total_ep_hits': len(result['entry_point_hits']),
        'doc_results': [result] if result['contaminated'] else [],
    }


def find_files(input_dir, mode='auto'):
    input_dir = Path(input_dir)
    files = []
    if mode in ('auto', 'parquet'):
        files.extend(list(input_dir.rglob('*.parquet')))
    if mode in ('auto', 'jsonl'):
        files.extend(list(input_dir.rglob('*.jsonl')))
    if mode in ('auto', 'json') and mode != 'jsonl':
        files.extend(list(input_dir.rglob('*.json')))
    if mode == 'text':
        for ext in ['*.txt', '*.py', '*.c', '*.cpp', '*.java', '*.js',
                     '*.v', '*.sv', '*.tcl', '*.sh', '*.md']:
            files.extend(list(input_dir.rglob(ext)))
    return sorted(set(files))


def main():
    parser = argparse.ArgumentParser(
        description='Scan training data for PyAether eval contamination')
    parser.add_argument('--blacklist-dir', required=True)
    parser.add_argument('--input', help='Single input file')
    parser.add_argument('--input-dir', help='Directory to scan recursively')
    parser.add_argument('--text-column', default='content')
    parser.add_argument('--mode', default='auto',
                        choices=['auto', 'parquet', 'jsonl', 'text'])
    parser.add_argument('--output', required=True)
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--use-ep', action='store_true',
                        help='Enable entry_point matching (default: off, n-gram only)')
    args = parser.parse_args()

    ngram_hashes, ep_patterns, n, bl_summary = load_blacklist(args.blacklist_dir)

    if args.input:
        files = [args.input]
    elif args.input_dir:
        files = find_files(args.input_dir, args.mode)
    else:
        print("ERROR: must provide --input or --input-dir", file=sys.stderr)
        sys.exit(1)

    print(f"[scan] Found {len(files)} files to scan")
    if not files:
        with open(args.output, 'w') as f:
            json.dump({'files_scanned': 0, 'total_docs': 0,
                       'contaminated_docs': 0, 'verdict': 'NO_DATA'}, f, indent=2)
        return

    all_results = [None] * len(files)
    start_time = time.time()

    def _scan_one(idx_file):
        """Scan a single file. Returns (idx, result_dict)."""
        idx, file_path = idx_file
        ext = Path(file_path).suffix.lower()
        try:
            if ext == '.parquet':
                result = scan_parquet_file(file_path, args.text_column,
                                           ngram_hashes, ep_patterns, n, args.use_ep)
            elif ext in ('.jsonl', '.json'):
                result = scan_jsonl_file(file_path, args.text_column,
                                         ngram_hashes, ep_patterns, n, args.use_ep)
            else:
                result = scan_text_file(file_path, ngram_hashes, ep_patterns, n, args.use_ep)
            print(f"[scan] {file_path}: {result['total_docs']} docs, {result['contaminated_docs']} contaminated", flush=True)
            return idx, result
        except Exception as e:
            print(f"[scan] {file_path}: ERROR: {e}", flush=True)
            return idx, {'file': str(file_path), 'error': str(e),
                         'total_docs': 0, 'contaminated_docs': 0,
                         'total_ngram_hits': 0, 'total_ep_hits': 0,
                         'doc_results': []}

    num_workers = max(1, args.workers)
    if num_workers == 1 or len(files) <= 1:
        # Sequential mode (backward compatible)
        for idx, file_path in enumerate(files):
            _, result = _scan_one((idx, file_path))
            all_results[idx] = result
    else:
        # Parallel mode using ThreadPoolExecutor
        from concurrent.futures import ThreadPoolExecutor, as_completed
        with ThreadPoolExecutor(max_workers=num_workers) as executor:
            futures = {executor.submit(_scan_one, (idx, fp)): idx
                       for idx, fp in enumerate(files)}
            for future in as_completed(futures):
                idx, result = future.result()
                all_results[idx] = result

    elapsed = time.time() - start_time
    total_docs = sum(r.get('total_docs', 0) for r in all_results)
    total_contaminated = sum(r.get('contaminated_docs', 0) for r in all_results)
    total_ngram_hits = sum(r.get('total_ngram_hits', 0) for r in all_results)
    total_ep_hits = sum(r.get('total_ep_hits', 0) for r in all_results)
    contam_rate = (total_contaminated / total_docs * 100) if total_docs > 0 else 0
    threshold_doc = bl_summary.get('threshold_doc_level', 0.01)

    if total_docs == 0:
        verdict = 'NO_DATA'
    elif contam_rate > threshold_doc:
        verdict = 'CONTAMINATED'
    elif total_contaminated > 0:
        verdict = 'WARNING'
    else:
        verdict = 'CLEAN'

    output = {
        'scan_time': time.strftime('%Y-%m-%d %H:%M:%S'),
        'elapsed_seconds': round(elapsed, 2),
        'blacklist_summary': bl_summary,
        'files_scanned': len(all_results),
        'total_docs': total_docs,
        'contaminated_docs': total_contaminated,
        'contamination_rate_pct': round(contam_rate, 4),
        'total_ngram_hits': total_ngram_hits,
        'total_entry_point_hits': total_ep_hits,
        'threshold_doc_level_pct': threshold_doc,
        'verdict': verdict,
        'file_results': all_results,
    }
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\n[scan] === SUMMARY ===")
    print(f"  Files: {len(all_results)} | Docs: {total_docs} | "
          f"Contaminated: {total_contaminated} ({contam_rate:.4f}%)")
    print(f"  n-gram hits: {total_ngram_hits} | EP hits: {total_ep_hits}")
    print(f"  Verdict: {verdict} | Elapsed: {elapsed:.1f}s")
    print(f"  Output: {args.output}")


if __name__ == '__main__':
    main()


