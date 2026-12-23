# Copyright (c) 2025, NVIDIA CORPORATION.  All rights reserved.
# Licensed under the Apache License, Version 2.0 (the "License");
#
# BaiZe 2B: Blend Hot-Switch Bridge Compatibility Shim v2 (CLAMP edition)
#
# Fix: v1 used `dsi[mask] += offset` which can push indices beyond ds_size,
# causing Megatron's modulo wrap to land in [0, offset) = S1 consumed data.
# v2 uses `dsi[mask] = offset + (dsi[mask] % (ds_size - offset))` which wraps
# within [offset, ds_size) = unconsumed data only. Zero S1/S2 overlap guaranteed.
#
# Trade-off: if per-shard demand > available (ds_size - offset), some S2 samples
# repeat within the unconsumed range. This is strictly better than S1 overlap.
#
# Author: BaiZe Data Agent · 2026-12-07

import json
import logging
import os

logger = logging.getLogger(__name__)
_SHIM_APPLIED = False


def apply_blend_cursor_offset_shim() -> None:
    """Monkey-patch BlendedDataset._build_indices to apply cursor offsets (CLAMP edition)."""
    global _SHIM_APPLIED
    if _SHIM_APPLIED:
        logger.info("blend_hot_switch_bridge_compat_clamp: shim already applied")
        return

    from megatron.core.datasets.blended_dataset import BlendedDataset
    _orig_build_indices = BlendedDataset._build_indices

    def _patched_build_indices(self):
        result = _orig_build_indices(self)
        cursor_json_path = os.environ.get("BLEND_CURSOR_OFFSETS_JSON", "")
        if not cursor_json_path:
            return result
        if not os.path.isfile(cursor_json_path):
            logger.warning("blend_hot_switch: cursor JSON not found: %s", cursor_json_path)
            return result

        with open(cursor_json_path, "r") as f:
            cfg = json.load(f)
        consumed_per_source = cfg["consumed_per_source"]
        shared_mask = cfg.get("shared_source_mask", [])
        s2_keys = cfg.get("s2_source_keys", [])
        desc = cfg.get("description", "")

        logger.info("blend_hot_switch: applying cursor offsets CLAMP (%s)", desc)
        print(f"[blend-hot-switch] Applying cursor offsets (CLAMP v2): {desc}", flush=True)

        import numpy
        di = result[0]
        dsi = numpy.array(result[1], dtype=numpy.int64)
        n = len(consumed_per_source)

        total_clamped = 0
        total_samples = 0

        for s in range(n):
            is_shared = shared_mask[s] if s < len(shared_mask) else True
            if not is_shared:
                continue
            offset = int(consumed_per_source[s])
            if offset == 0:
                continue
            mask = di == s
            cnt = int(mask.sum())
            total_samples += cnt

            ds_size = len(self.datasets[s])
            avail = ds_size - offset

            sk = s2_keys[s] if s < len(s2_keys) else f"src_{s}"

            if avail <= 0:
                logger.warning("blend_hot_switch: Source %s has no remaining data (ds_size=%d offset=%d)", sk, ds_size, offset)
                print(f"[blend-hot-switch] Source {s} ({sk}): offset={offset} ds_size={ds_size} samples={cnt} avail=0 WARNING: no unconsumed data", flush=True)
                continue

            # CLAMP: wrap within [offset, ds_size) instead of [0, ds_size)
            # This guarantees zero overlap with S1 consumed range [0, offset)
            dsi[mask] = offset + (dsi[mask] % avail)

            # Count how many samples are duplicated (demand > available)
            repeats = max(0, cnt - avail)
            total_clamped += repeats
            wrap_pct = 100.0 * repeats / cnt if cnt > 0 else 0
            print(f"[blend-hot-switch] Source {s} ({sk}): offset={offset} ds_size={ds_size} samples={cnt} avail={avail} repeats={repeats} ({wrap_pct:.1f}%)", flush=True)

        result = (di, dsi)

        path_to_cache = getattr(self.config, "path_to_cache", None)
        if path_to_cache:
            try:
                p = os.path.join(path_to_cache,
                    f"{self.unique_description_hash}-BlendedDataset-"
                    f"{self.split.name}-dataset_sample_index.npy")
                numpy.save(p, dsi)
                print(f"[blend-hot-switch] Saved offset cache (CLAMP): {p}", flush=True)
            except Exception as e:
                logger.warning("blend_hot_switch: save cache failed: %s", e)

        clamp_pct = 100.0 * total_clamped / total_samples if total_samples > 0 else 0
        print(f"[blend-hot-switch] Cursor offsets applied (CLAMP v2). di.shape={di.shape} total_repeats={total_clamped}/{total_samples} ({clamp_pct:.2f}%)", flush=True)
        return result

    BlendedDataset._build_indices = _patched_build_indices
    _SHIM_APPLIED = True
    logger.info("blend_hot_switch_bridge_compat_clamp: cursor offset shim applied (CLAMP v2)")
    print("[blend-hot-switch] Bridge compat shim applied (CLAMP v2)", flush=True)
