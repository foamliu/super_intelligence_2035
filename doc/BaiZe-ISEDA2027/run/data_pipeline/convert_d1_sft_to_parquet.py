#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""convert_d1_sft_to_parquet.py — D1 能力退火阶段通用 SFT 转换器。

把 9 个 D1 新增 HF 数据源（各自 schema 不同）统一转成 parquet 的 content 列，
供 preprocess_data.py --mode content 分词为 Megatron .bin/.idx/.json。

支持的 kind：
  metamath       MetaMathQA:      JSON array, {query, response}
  magicoder      Magicoder:       parquet/jsonl, {instruction, response}
  agentinstruct  AgentInstruct:   parquet, conversations[{from,value}]
  opencode       OpenCodeReasoning: parquet, {input, output}
  openmath       OpenMathInstruct-2: parquet, {problem, generated_solution}
  codecontests   CodeContests:    parquet, {description, solutions[]}
  agenttrove     AgentTrove:      parquet, messages[{role,content}] (含 tool)
  sft2605        NuminaMath-CoT:  parquet, messages[{role,content}]

序列化格式（与 convert_sft_jsonl_to_parquet.py 一致）：
  <|role|>\n{content}  段间 \n\n 分隔。末尾由分词器附 EOD。
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

import pyarrow as pa
import pyarrow.parquet as pq

_BATCH_SIZE = 4096
_ROLE_TAGS = {"user": "user", "assistant": "assistant", "system": "system",
              "tool": "tool", "human": "user", "gpt": "assistant"}


# ────────────────── helpers ──────────────────

def _safe_str(x: Any) -> str:
    if x is None:
        return ""
    if isinstance(x, str):
        return x
    return json.dumps(x, ensure_ascii=False)


def _make_segment(role: str, content: str) -> Optional[str]:
    content = (content or "").strip()
    if not content:
        return None
    tag = _ROLE_TAGS.get(role, role)
    return f"<|{tag}|>\n{content}" if tag else content


def _serialize_messages(messages: list, include_tool_fields: bool = False,
                        tools: Optional[list] = None) -> str:
    segs: List[str] = []
    if include_tool_fields and tools:
        segs.append(f"<|tools|>\n{json.dumps(tools, ensure_ascii=False)}")
    for msg in messages:
        if not isinstance(msg, dict):
            continue
        role = msg.get("role", "")
        tag = _ROLE_TAGS.get(role, role)
        if include_tool_fields and role == "assistant":
            parts: List[str] = []
            content = (msg.get("content") or "").strip()
            if content:
                parts.append(content)
            rc = msg.get("reasoning_content")
            if rc:
                parts.append(f"<reasoning>\n{_safe_str(rc).strip()}")
            tc = msg.get("tool_calls")
            if tc:
                parts.append(f"<tool_calls>\n{json.dumps(tc, ensure_ascii=False)}")
            if not parts:
                continue
            segs.append(f"<|{tag}|>\n" + "\n".join(parts)) if tag else segs.append("\n".join(parts))
        else:
            seg = _make_segment(role, msg.get("content") or "")
            if seg:
                segs.append(seg)
    return "\n\n".join(segs)


# ────────────────── per-kind extractors ──────────────────

def _extract_metamath(record: dict) -> Optional[str]:
    q = record.get("query", "")
    r = record.get("response", "")
    if not q or not r:
        return None
    return "\n\n".join(filter(None, [_make_segment("user", q), _make_segment("assistant", r)]))


def _extract_magicoder(record: dict) -> Optional[str]:
    inst = record.get("instruction", "")
    resp = record.get("response", "")
    if not inst or not resp:
        return None
    return "\n\n".join(filter(None, [_make_segment("user", inst), _make_segment("assistant", resp)]))


def _extract_agentinstruct(record: dict) -> Optional[str]:
    convs = record.get("conversations")
    if not convs or not isinstance(convs, list):
        return None
    segs: List[str] = []
    for turn in convs:
        if not isinstance(turn, dict):
            continue
        seg = _make_segment(turn.get("from", ""), turn.get("value", ""))
        if seg:
            segs.append(seg)
    return "\n\n".join(segs) if segs else None


def _extract_opencode(record: dict) -> Optional[str]:
    inp = record.get("input", "")
    out = record.get("output", "")
    if not inp or not out:
        return None
    return "\n\n".join(filter(None, [_make_segment("user", inp), _make_segment("assistant", out)]))


def _extract_openmath(record: dict) -> Optional[str]:
    prob = record.get("problem", "")
    sol = record.get("generated_solution", "")
    if not prob or not sol:
        return None
    return "\n\n".join(filter(None, [_make_segment("user", prob), _make_segment("assistant", sol)]))


def _extract_codecontests(record: dict) -> Optional[str]:
    desc = record.get("description", "")
    sols = record.get("solutions")
    if not desc or not sols:
        return None
    first_sol = ""
    # CodeContests schema: solutions = struct{language: list[int], solution: list[str]}
    if isinstance(sols, dict):
        # Preferred: extract from 'solution' key (list of code strings)
        sol_list = sols.get("solution")
        if isinstance(sol_list, list) and sol_list:
            first_sol = sol_list[0]
        else:
            # Fallback: iterate values looking for a list of strings
            for v in sols.values():
                if isinstance(v, list) and v and isinstance(v[0], str):
                    first_sol = v[0]
                    break
    elif isinstance(sols, list) and sols:
        first_sol = sols[0]
    if not first_sol or not isinstance(first_sol, str):
        return None
    return "\n\n".join(filter(None, [_make_segment("user", desc), _make_segment("assistant", first_sol)]))


def _extract_agenttrove(record: dict) -> Optional[str]:
    # AgentTrove uses `conversations` field with {content, role} per turn
    # (not `messages` as in the research doc).  Fall back to `messages` for
    # any future variant that uses that key.
    messages = record.get("conversations") or record.get("messages")
    if not messages or not isinstance(messages, list):
        return None
    # Normalise {content, role} → {role, content} so _serialize_messages works
    norm = []
    for msg in messages:
        if not isinstance(msg, dict):
            continue
        role = msg.get("role") or msg.get("from") or ""
        content = msg.get("content") or msg.get("value") or ""
        if role or content:
            norm.append({"role": role, "content": content})
    if not norm:
        return None
    return _serialize_messages(norm, include_tool_fields=True, tools=record.get("tools"))


def _extract_sft2605(record: dict) -> Optional[str]:
    messages = record.get("messages")
    if not messages or not isinstance(messages, list):
        return None
    return _serialize_messages(messages, include_tool_fields=False)


_EXTRACTORS = {
    "metamath": _extract_metamath,
    "magicoder": _extract_magicoder,
    "agentinstruct": _extract_agentinstruct,
    "opencode": _extract_opencode,
    "openmath": _extract_openmath,
    "codecontests": _extract_codecontests,
    "agenttrove": _extract_agenttrove,
    "sft2605": _extract_sft2605,
}


# ────────────────── input readers ──────────────────

def _iter_jsonl(path: Path) -> Iterator[dict]:
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def _iter_json_array(path: Path) -> Iterator[dict]:
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, list):
        for item in data:
            if isinstance(item, dict):
                yield item
    elif isinstance(data, dict):
        yield data


def _iter_parquet(path: Path) -> Iterator[dict]:
    table = pq.read_table(str(path))
    data = table.to_pydict()
    n = table.num_rows
    cols = list(data.keys())
    for i in range(n):
        yield {col: data[col][i] for col in cols}


def _resolve_input_files(input_path: Path) -> List[tuple]:
    if input_path.is_dir():
        results = []
        # Use rglob (recursive) so subdirectories like split_0/ are covered
        for f in sorted(input_path.rglob("*.parquet")):
            results.append((f, _iter_parquet))
        for f in sorted(input_path.rglob("*.jsonl")):
            results.append((f, _iter_jsonl))
        for f in sorted(input_path.rglob("*.json")):
            if f.name in ("README.md", ".gitattributes"):
                continue
            results.append((f, _iter_json_array))
        return results
    else:
        suffix = input_path.suffix.lower()
        if suffix == ".parquet":
            return [(input_path, _iter_parquet)]
        elif suffix == ".jsonl":
            return [(input_path, _iter_jsonl)]
        elif suffix == ".json":
            return [(input_path, _iter_json_array)]
        else:
            raise ValueError(f"Unsupported input file type: {input_path}")


# ────────────────── conversion ──────────────────

def convert_one_file(file_path: Path, reader_func, out_dir: Path,
                     prefix: str, file_idx: int, kind: str,
                     max_docs: Optional[int]) -> dict:
    extractor = _EXTRACTORS[kind]
    out_path = out_dir / f"{prefix}_p{file_idx:04d}.parquet"
    written = 0
    t0 = time.time()
    writer = None
    batch_texts: List[str] = []

    for record in reader_func(file_path):
        text = extractor(record)
        if not text:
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
    print(f"[convert] {prefix}_p{file_idx:04d}: {written} docs -> {out_path.name} "
          f"({fsize/1e6:.1f} MB, {time.time()-t0:.0f}s)")
    return {"file": str(out_path), "docs": written, "bytes": fsize}


def main() -> None:
    ap = argparse.ArgumentParser(
        description="D1 通用 SFT 转换器：多格式 HF 数据源 -> parquet (content 列)")
    ap.add_argument("--input-path", required=True,
                    help="输入文件或目录（.parquet / .jsonl / .json）")
    ap.add_argument("--output-dir", required=True, help="parquet 输出目录")
    ap.add_argument("--prefix", required=True, help="parquet 文件名前缀")
    ap.add_argument("--kind", required=True, choices=list(_EXTRACTORS.keys()),
                    help="数据源类型")
    ap.add_argument("--max-docs", type=int, default=None,
                    help="每文件仅前 N 条（冒烟测试）")
    args = ap.parse_args()

    in_path = Path(args.input_path)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    files = _resolve_input_files(in_path)
    if not files:
        print(f"[convert] ERROR: no input files found under {in_path}")
        return
    print(f"[convert] {args.prefix}: {len(files)} input files, kind={args.kind}")

    total_docs = 0
    total_bytes = 0
    t0 = time.time()
    for i, (f, reader) in enumerate(files):
        st = convert_one_file(f, reader, out_dir, args.prefix, i, args.kind, args.max_docs)
        total_docs += st["docs"]
        total_bytes += st["bytes"]

    print(f"[convert] {args.prefix} DONE: {len(files)} parquet, {total_docs} docs, "
          f"{total_bytes/1e9:.2f} GB, {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
