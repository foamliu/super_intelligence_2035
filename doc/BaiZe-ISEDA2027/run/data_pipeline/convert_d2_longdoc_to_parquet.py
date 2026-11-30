#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""convert_d2_longdoc_to_parquet.py — D2 长上下文阶段长文档转换器。

把 5 个 D2 长文档源（各自格式不同）统一转成 parquet 的 content 列，
供 preprocess_data.py --mode content 分词为 Megatron .bin/.idx/.json。

支持的 kind：
  wholebooks    Whole-Books:       parquet, {id,source,title,text}
  nextlong      NExtLong-128K:     jsonl, {text}
  longalign     LongAlign-10k:     jsonl, {dataset,id,messages,length}
  prolong       ProLong-512K:      MDS streaming (需 Llama-3 tokenizer)
  mixcontext    mix-context-128k:  parquet, {input_ids} (需 Llama-3 tokenizer)

输出格式：parquet（content 列），与 convert_d1_sft_to_parquet.py 一致。
末尾由分词器附 EOD。

作者：data agent · 2026-11-30
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any, Iterator, List, Optional, Tuple

import pyarrow as pa
import pyarrow.parquet as pq

_BATCH_SIZE = 2048

# ────────────────── helpers ──────────────────

def _iter_parquet(path: Path) -> Iterator[dict]:
    """逐行读取 parquet 文件。"""
    table = pq.read_table(str(path))
    for batch in table.to_batches():
        cols = batch.column_names
        for i in range(batch.num_rows):
            yield {c: batch.column(c)[i].as_py() for c in cols}


def _iter_jsonl(path: Path) -> Iterator[dict]:
    """逐行读取 JSONL 文件。"""
    with open(str(path), "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def _iter_mds(path: Path, llama_tokenizer=None) -> Iterator[dict]:
    """读取 Mosaic ML Streaming (MDS) 格式文件。需要 streaming 库（v0.13+ API）。

    prolong-data-512K 结构：
      <root>/arxiv/index.json + proc00-64/...
      <root>/book-524288/index.json + proc00-64/...
      ...

    每个子目录是一个独立的 StreamingDataset，含 {domain, indices, input_ids}。
    input_ids 是 Llama-3 token IDs，需 decode 为文本。
    """
    if llama_tokenizer is None:
        raise ValueError("prolong kind 需要 --llama-tokenizer-path 参数")
    try:
        from streaming import StreamingDataset
    except ImportError:
        raise ImportError("prolong kind 需要 streaming 库（pip install mosaicml-streaming）")

    # 找所有含 index.json 的子目录（每个是一个 MDS split）
    mds_dirs = sorted([d for d in path.iterdir() if d.is_dir() and (d / "index.json").exists()])
    if not mds_dirs:
        # 也许 path 本身就是 MDS 目录
        if (path / "index.json").exists():
            mds_dirs = [path]
        else:
            raise FileNotFoundError(f"在 {path} 下未找到任何含 index.json 的 MDS 子目录")

    for mds_dir in mds_dirs:
        try:
            ds = StreamingDataset(local=str(mds_dir), split=None, shuffle=False)
            n = len(ds)
            for i in range(n):
                sample = ds[i]
                input_ids = sample.get("input_ids", [])
                if hasattr(input_ids, "tolist"):
                    input_ids = input_ids.tolist()
                if not input_ids:
                    continue
                text = llama_tokenizer.decode(input_ids, skip_special_tokens=True)
                if text and text.strip():
                    yield {"text": text}
        except Exception as e:
            print(f"  [warn] MDS dir {mds_dir.name} read error: {e}")
            continue


def _resolve_input_files(in_path: Path, kind: str) -> List[Tuple[Path, Any]]:
    """返回 [(file_path, reader_func), ...]"""
    if kind == "prolong":
        return [(in_path, None)]  # MDS 特殊处理
    if in_path.is_dir():
        results = []
        for f in sorted(in_path.rglob("*.parquet")):
            if ".cache" in str(f):
                continue
            results.append((f, _iter_parquet))
        for f in sorted(in_path.rglob("*.jsonl")):
            if ".cache" in str(f):
                continue
            results.append((f, _iter_jsonl))
        for f in sorted(in_path.rglob("*.json")):
            if ".cache" in str(f):
                continue
            # Skip metadata/summary files that are not data records
            fname = f.name.lower()
            if fname in ("_summary.json", "dataset_info.json", "config.json",
                         "dataset_infos.json", "README.json", "licenses.json"):
                continue
            results.append((f, _iter_jsonl))
        return results
    else:
        suffix = in_path.suffix.lower()
        if suffix == ".parquet":
            return [(in_path, _iter_parquet)]
        elif suffix in (".jsonl", ".json"):
            return [(in_path, _iter_jsonl)]
        else:
            raise ValueError(f"Unsupported input file type: {in_path}")


# ────────────────── per-kind extractors ──────────────────

def _extract_wholebooks(record: dict, min_chars: int = 0) -> Optional[str]:
    """Whole-Books: 直接提取 text 列。"""
    text = record.get("text", "")
    if not text or not isinstance(text, str):
        return None
    text = text.strip()
    if min_chars > 0 and len(text) < min_chars:
        return None
    return text


def _extract_nextlong(record: dict, min_chars: int = 0) -> Optional[str]:
    """NExtLong-128K: 直接提取 text 字段。"""
    text = record.get("text", "")
    if not text or not isinstance(text, str):
        return None
    text = text.strip()
    if min_chars > 0 and len(text) < min_chars:
        return None
    return text


def _extract_longalign(record: dict, min_chars: int = 0) -> Optional[str]:
    """LongAlign-10k: 展平 messages 为纯文本。"""
    messages = record.get("messages", [])
    if not messages or not isinstance(messages, list):
        return None
    segs: List[str] = []
    for msg in messages:
        if not isinstance(msg, dict):
            continue
        role = msg.get("role", "")
        content = (msg.get("content") or "").strip()
        if not content:
            continue
        segs.append(f"{role}: {content}")
    text = "\n\n".join(segs)
    if min_chars > 0 and len(text) < min_chars:
        return None
    return text if text else None


def _extract_prolong(record: dict, min_chars: int = 0) -> Optional[str]:
    """ProLong: MDS reader 已 decode 为 text。"""
    text = record.get("text", "")
    if not text or not isinstance(text, str):
        return None
    text = text.strip()
    if min_chars > 0 and len(text) < min_chars:
        return None
    return text


def _extract_mixcontext(record: dict, min_chars: int = 0,
                        llama_tokenizer=None) -> Optional[str]:
    """mix-context: parquet, input_ids 字段（Llama-3 token IDs）。"""
    input_ids = record.get("input_ids", [])
    if not input_ids:
        return None
    if llama_tokenizer is None:
        raise ValueError("mixcontext kind 需要 --llama-tokenizer-path")
    text = llama_tokenizer.decode(input_ids, skip_special_tokens=True)
    text = text.strip()
    if not text:
        return None
    if min_chars > 0 and len(text) < min_chars:
        return None
    return text


_EXTRACTORS = {
    "wholebooks": _extract_wholebooks,
    "nextlong": _extract_nextlong,
    "longalign": _extract_longalign,
    "prolong": _extract_prolong,
    "mixcontext": _extract_mixcontext,
}

# ────────────────── conversion ──────────────────

def convert_one_file(file_path: Path, reader_func, out_dir: Path,
                     prefix: str, file_idx: int, kind: str,
                     min_chars: int, max_docs: Optional[int],
                     llama_tokenizer=None) -> dict:
    extractor = _EXTRACTORS[kind]
    out_path = out_dir / f"{prefix}_p{file_idx:04d}.parquet"
    written = 0
    skipped = 0
    t0 = time.time()
    writer = None
    batch_texts: List[str] = []

    # 构造迭代器
    if kind == "prolong":
        records = _iter_mds(file_path, llama_tokenizer)
    elif kind == "mixcontext":
        records = reader_func(file_path)
    else:
        records = reader_func(file_path)

    for record in records:
        # Defensive: skip non-dict records (e.g. metadata JSON with int/array values)
        if not isinstance(record, dict):
            skipped += 1
            continue
        if kind == "mixcontext":
            text = extractor(record, min_chars, llama_tokenizer)
        else:
            text = extractor(record, min_chars)
        if not text:
            skipped += 1
            continue
        batch_texts.append(text)
        if len(batch_texts) >= _BATCH_SIZE:
            table = pa.table({"content": pa.array(batch_texts, type=pa.string())})
            if writer is None:
                writer = pq.ParquetWriter(str(out_path), table.schema)
            writer.write_table(table)
            written += len(batch_texts)
            batch_texts = []
        if max_docs is not None and written + len(batch_texts) >= max_docs:
            break

    if batch_texts:
        table = pa.table({"content": pa.array(batch_texts, type=pa.string())})
        if writer is None:
            writer = pq.ParquetWriter(str(out_path), table.schema)
        writer.write_table(table)
        written += len(batch_texts)

    if writer is not None:
        writer.close()

    fsize = out_path.stat().st_size if out_path.exists() else 0
    elapsed = time.time() - t0
    print(f"[convert] {prefix}_p{file_idx:04d}: {written} docs "
          f"(skipped={skipped}) -> {out_path.name} "
          f"({fsize/1e6:.1f} MB, {elapsed:.0f}s)")
    return {"file": str(out_path), "docs": written, "skipped": skipped,
            "bytes": fsize, "elapsed": elapsed}


def main() -> None:
    ap = argparse.ArgumentParser(
        description="D2 长文档转换器：多格式 HF 长文档源 -> parquet (content 列)")
    ap.add_argument("--input-path", required=True,
                    help="输入文件或目录（.parquet / .jsonl / .json / MDS 目录）")
    ap.add_argument("--output-dir", required=True, help="parquet 输出目录")
    ap.add_argument("--prefix", required=True, help="parquet 文件名前缀")
    ap.add_argument("--kind", required=True, choices=list(_EXTRACTORS.keys()),
                    help="数据源类型")
    ap.add_argument("--min-chars", type=int, default=0,
                    help="最小文档字符数过滤（0=不过滤）")
    ap.add_argument("--max-docs", type=int, default=None,
                    help="每文件仅前 N 条（冒烟测试）")
    ap.add_argument("--llama-tokenizer-path", default=None,
                    help="Llama-3 tokenizer 路径（prolong/mixcontext 必须）")
    args = ap.parse_args()

    in_path = Path(args.input_path)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    llama_tokenizer = None
    if args.kind in ("prolong", "mixcontext"):
        if not args.llama_tokenizer_path:
            raise ValueError(f"{args.kind} kind 需要 --llama-tokenizer-path")
        from transformers import AutoTokenizer
        print(f"[convert] 加载 Llama-3 tokenizer: {args.llama_tokenizer_path}")
        llama_tokenizer = AutoTokenizer.from_pretrained(args.llama_tokenizer_path)
        print(f"[convert] tokenizer vocab_size={llama_tokenizer.vocab_size}")

    files = _resolve_input_files(in_path, args.kind)
    if not files:
        print(f"[convert] ERROR: no input files found under {in_path}")
        return
    print(f"[convert] {args.prefix}: {len(files)} input files, kind={args.kind}, "
          f"min_chars={args.min_chars}")

    total_docs = 0
    total_skipped = 0
    total_bytes = 0
    t0 = time.time()
    for i, (f, reader) in enumerate(files):
        st = convert_one_file(f, reader, out_dir, args.prefix, i, args.kind,
                              args.min_chars, args.max_docs, llama_tokenizer)
        total_docs += st["docs"]
        total_skipped += st["skipped"]
        total_bytes += st["bytes"]

    elapsed = time.time() - t0
    print(f"[convert] {args.prefix} DONE: {len(files)} parquet, "
          f"{total_docs} docs (skipped={total_skipped}), "
          f"{total_bytes/1e9:.2f} GB, {elapsed:.0f}s")

    manifest_path = out_dir / "_manifest.json"
    manifest = {
        "kind": args.kind,
        "input_path": str(in_path),
        "prefix": args.prefix,
        "n_files": len(files),
        "n_docs": total_docs,
        "n_skipped": total_skipped,
        "total_bytes": total_bytes,
        "min_chars": args.min_chars,
        "elapsed_s": elapsed,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open(str(manifest_path), "w") as mf:
        json.dump(manifest, mf, indent=2, ensure_ascii=False)
    print(f"[convert] manifest -> {manifest_path}")


if __name__ == "__main__":
    main()
