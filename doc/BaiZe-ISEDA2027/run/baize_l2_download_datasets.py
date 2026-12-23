#!/usr/bin/env python3
"""Re-download L2 eval datasets into hf_cache (cleared since 160k eval)."""
import os
os.environ["HF_DATASETS_CACHE"] = "/nas_train/app.e0031982/hf_cache"
os.environ["HF_HOME"] = "/nas_train/app.e0031982/.cache"
os.environ["HF_DATASETS_OFFLINE"] = "0"
os.environ["HF_HUB_OFFLINE"] = "0"
from datasets import load_dataset

jobs = [
    ("openai/gsm8k", "main", "test"),
    ("openai/openai_humaneval", None, "test"),
    ("HuggingFaceH4/math-500", None, "test"),
    ("google-research-datasets/mbpp", "full", "test"),
    ("lukaemon/bbh", "boolean_expressions", "test"),
    ("lukaemon/bbh", "date_understanding", "test"),
    ("lukaemon/bbh", "multistep_arithmetic_two", "test"),
    ("cais/mmlu", "all", "test"),
]
for name, cfg, split in jobs:
    try:
        ds = load_dataset(name, cfg, split=split) if cfg else load_dataset(name, split=split)
        print(f"OK  {name} {cfg} {split} -> {len(ds)} rows @ {ds.cache_files}")
    except Exception as e:
        print(f"ERR {name} {cfg} {split}: {e}")
