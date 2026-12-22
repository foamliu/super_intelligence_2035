#!/usr/bin/env python3
"""qiming 语言消融扩样（glm/kimi）· 样本抽取脚本。

前置：flash 消融已显著（救回率 70% p≈0，语言是重要变量）⇒ 按用户令「若显著再扩 glm/kimi」，
对 glm / kimi 两组 arm5 qiming 失败题做同样英文重跑。

样本设计（唯一自变量 = prompt 语言，其余全冻结，与 flash 轮逐字一致）：
  - 主样本 50 = empty_patch 桶 + eval_error 坏 patch 桶（中文下全 fail=0%）。
    桶容量不足时按「empty 全量 + error 补足至 50」调整（kimi empty 仅 13）。
  - 负对照 10 = 中文下已 pass 的题（验证英文不退化）。
  - seed=42（与 flash 轮同 seed，可复现）。
"""
import json, random
from pathlib import Path

HERE = Path(__file__).resolve().parent

SPEC = {
    "glm": {
        "tag": "glm526x500",
        "model": "glm-5.2",
        "port": 9135,
        "n_empty": 25,
        "n_error": 25,
        "n_neg": 10,
        "date": "1222",
    },
    "kimi": {
        "tag": "kimik266x500",
        "model": "kimi-k2.6-cloud",
        "port": 9125,
        "n_empty": 13,   # 全量（kimi empty 桶仅 13）
        "n_error": 37,   # 补足主样本至 50
        "n_neg": 10,
        "date": "1222",
    },
}
SEED = 42


def load_buckets(tag):
    d = json.load(open(HERE / f"logs/evaluation/verified_full_ablate_arm5_1214_{tag}/results.json"))
    empty = set(d.get("empty_patch_ids", []))
    error = set(d.get("error_ids", []))
    infra = set(d.get("infra_failure_ids", []))
    resolved = set(d.get("resolved_ids", []))
    error_clean = sorted(error - infra)   # error 剔除 infra（本组 infra=0，防御性保留）
    return sorted(empty), error_clean, sorted(resolved)


def main():
    for name, cfg in SPEC.items():
        rng = random.Random(SEED)
        empty, error, resolved = load_buckets(cfg["tag"])
        n_empty = min(cfg["n_empty"], len(empty))
        n_error = cfg["n_error"] if (cfg["n_empty"] <= len(empty)) else (50 - n_empty)
        n_error = min(n_error, len(error))

        sel_empty = rng.sample(empty, n_empty)
        sel_error = rng.sample(error, n_error)
        sel_neg = rng.sample(resolved, cfg["n_neg"])

        ids = sel_empty + sel_error + sel_neg
        assert len(ids) == len(set(ids)), "sample collision"

        stem = f"qiming_lang_ablation_{name}_en_{cfg['date']}"
        ids_file = HERE / f"{stem}_ids.txt"
        ids_file.write_text("\n".join(ids) + "\n")

        manifest = {
            "experiment": f"qiming_lang_ablation_{name}_en_vs_zh",
            "model": cfg["model"],
            "gw_proxy_port": cfg["port"],
            "lang": "en",
            "baseline_zh": f"predictions_ablate_arm5_1214_{cfg['tag']} (all main fail = 0%)",
            "seed": SEED,
            "n_main": n_empty + n_error,
            "n_neg_control": cfg["n_neg"],
            "empty_patch": sel_empty,
            "eval_error": sel_error,
            "neg_control": sel_neg,
            "excluded_infra": [],   # glm/kimi arm5 infra=0
            "bucket_capacity": {"empty_total": len(empty), "error_total": len(error),
                                "resolved_total": len(resolved)},
            "note": ("kimi empty 桶仅 13 ⇒ 主样本 50 = empty 13(全量) + error 37；"
                     "glm 25+25。与 flash 轮唯一不同 = 模型/桶容量，其余参数逐字一致。"),
        }
        mf = HERE / "reports" / f"{stem}_manifest.json"
        mf.parent.mkdir(parents=True, exist_ok=True)
        mf.write_text(json.dumps(manifest, ensure_ascii=False, indent=2))

        print(f"=== {name} ===")
        print(f"  main={n_empty + n_error} (empty={n_empty}, error={n_error}) neg={cfg['n_neg']}")
        print(f"  ids -> {ids_file.name} ({len(ids)} lines)")
        print(f"  manifest -> {mf.name}")
        print(f"  head: {ids[:6]}...")


if __name__ == "__main__":
    main()
