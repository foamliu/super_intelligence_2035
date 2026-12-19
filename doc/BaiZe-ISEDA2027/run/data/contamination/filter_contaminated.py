#!/usr/bin/env python3
"""
filter_contaminated.py — 从 parquet 文件中过滤被标记为污染的文档

用法:
    python3 filter_contaminated.py \
        --scan-result d1_scan_magicoder.json \
        --input-parquet /path/to/magicoder_p0000.parquet \
        --output-parquet /path/to/magicoder_p0000_clean.parquet \
        --text-column content

产出:
    过滤后的 parquet 文件（删除所有命中文档）
"""

import argparse
import json
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description='Filter contaminated docs from parquet based on scan results')
    parser.add_argument('--scan-result', required=True,
                        help='Path to scan result JSON')
    parser.add_argument('--input-parquet', required=True,
                        help='Input parquet file to filter')
    parser.add_argument('--output-parquet', required=True,
                        help='Output parquet file (filtered)')
    parser.add_argument('--text-column', default='content')
    args = parser.parse_args()

    # Load scan result
    with open(args.scan_result, 'r') as f:
        scan = json.load(f)

    # Collect contaminated doc indices per file
    contaminated_indices = {}
    for fr in scan.get('file_results', []):
        file_path = fr['file']
        indices = set()
        for doc in fr.get('doc_results', []):
            indices.add(doc['doc_index'])
        if indices:
            contaminated_indices[file_path] = indices

    # Find matching file in scan results
    input_path = str(Path(args.input_parquet).resolve())
    indices_to_remove = set()
    for fp, indices in contaminated_indices.items():
        if fp == input_path or fp.endswith(args.input_parquet) or args.input_parquet.endswith(fp.split('/')[-1]):
            indices_to_remove = indices
            break

    if not indices_to_remove:
        # Try matching by filename
        input_name = Path(args.input_parquet).name
        for fp, indices in contaminated_indices.items():
            if Path(fp).name == input_name:
                indices_to_remove = indices
                break

    if not indices_to_remove:
        print(f"[filter] No contaminated docs found for {args.input_parquet}")
        # Just copy the file
        import shutil
        shutil.copy2(args.input_parquet, args.output_parquet)
        return

    print(f"[filter] Removing {len(indices_to_remove)} contaminated docs from {args.input_parquet}")

    # Read and filter parquet
    try:
        import pyarrow.parquet as pq
        table = pq.read_table(args.input_parquet)
        total_rows = table.num_rows
        keep_indices = [i for i in range(total_rows) if i not in indices_to_remove]
        filtered_table = table.take(keep_indices)
        pq.write_table(filtered_table, args.output_parquet)
        print(f"[filter] {total_rows} -> {len(keep_indices)} docs (removed {len(indices_to_remove)})")
    except ImportError:
        import pandas as pd
        df = pd.read_parquet(args.input_parquet)
        total_rows = len(df)
        keep_indices = [i for i in range(total_rows) if i not in indices_to_remove]
        df_clean = df.iloc[keep_indices]
        df_clean.to_parquet(args.output_parquet, index=False)
        print(f"[filter] {total_rows} -> {len(df_clean)} docs (removed {len(indices_to_remove)})")

    print(f"[filter] Output: {args.output_parquet}")


if __name__ == '__main__':
    main()
