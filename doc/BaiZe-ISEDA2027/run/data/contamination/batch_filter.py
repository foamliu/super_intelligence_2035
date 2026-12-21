#!/usr/bin/env python3
"""
batch_filter.py — Batch filter contaminated docs from all parquet files of a source.

Usage:
    python3 batch_filter.py \
        --scan-result d1_scan_magicoder.json \
        --input-dir /nas_user/.../Magicoder/parquet/ \
        --output-dir /nas_user/.../Magicoder/parquet_clean/ \
        --text-column content

Produces:
    - Filtered parquet files in output-dir (same filenames)
    - Summary printed to stdout
"""
import argparse
import json
import os
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description='Batch filter contaminated docs from all parquet files')
    parser.add_argument('--scan-result', required=True,
                        help='Path to scan result JSON')
    parser.add_argument('--input-dir', required=True,
                        help='Input directory with parquet files')
    parser.add_argument('--output-dir', required=True,
                        help='Output directory for filtered parquet files')
    parser.add_argument('--text-column', default='content')
    args = parser.parse_args()

    # Load scan result
    with open(args.scan_result, 'r') as f:
        scan = json.load(f)

    # Build contaminated indices per filename
    contaminated_map = {}  # filename -> set of doc indices
    for fr in scan.get('file_results', []):
        file_path = fr['file']
        fname = Path(file_path).name
        indices = set()
        for doc in fr.get('doc_results', []):
            indices.add(doc['doc_index'])
        if indices:
            contaminated_map[fname] = indices

    os.makedirs(args.output_dir, exist_ok=True)

    import pyarrow as pa
    import pyarrow.parquet as pq

    total_original = 0
    total_filtered = 0
    total_removed = 0
    files_processed = 0

    input_dir = Path(args.input_dir)
    parquet_files = sorted(input_dir.glob('*.parquet'))

    for pf in parquet_files:
        fname = pf.name
        out_path = Path(args.output_dir) / fname

        table = pq.read_table(str(pf))
        total_rows = table.num_rows
        total_original += total_rows

        indices_to_remove = contaminated_map.get(fname, set())
        total_removed += len(indices_to_remove)

        if indices_to_remove:
            keep_indices = [i for i in range(total_rows) if i not in indices_to_remove]
            # Cast string columns to large_string to avoid offset overflow on big files
            cast_schema = []
            needs_cast = False
            for field in table.schema:
                if field.type == pa.string():
                    cast_schema.append((field.name, pa.large_string()))
                    needs_cast = True
                else:
                    cast_schema.append((field.name, field.type))
            if needs_cast:
                table = table.cast(pa.schema(cast_schema))
            filtered_table = table.take(keep_indices)
            pq.write_table(filtered_table, str(out_path))
            total_filtered += len(keep_indices)
            print(f"  {fname}: {total_rows} -> {len(keep_indices)} (removed {len(indices_to_remove)})")
        else:
            # No contamination, just copy
            pq.write_table(table, str(out_path))
            total_filtered += total_rows
            print(f"  {fname}: {total_rows} -> {total_rows} (clean)")

        files_processed += 1

    print(f"\n[batch_filter] === SUMMARY ===")
    print(f"  Files processed: {files_processed}")
    print(f"  Total docs: {total_original} -> {total_filtered} (removed {total_removed})")
    print(f"  Removal rate: {total_removed / max(total_original, 1) * 100:.4f}%")
    print(f"  Output dir: {args.output_dir}")


if __name__ == '__main__':
    main()
