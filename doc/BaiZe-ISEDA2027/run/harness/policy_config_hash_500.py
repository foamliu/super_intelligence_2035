#!/usr/bin/env python3
"""防再犯机制⑤ (2026-12-10 用户令): config hash 绑定。

config hash = SHA256(harness + policy_env + compaction + thinking + model + 清单 sha256)
用途:
  - launch 时写入 manifest, 把每臂「实际运行的配置」与 predictions 目录绑定;
  - eval / report 时校验 manifest 里的 config hash 与当前脚本声明一致, 否则拒绝出分。

只读 stdin / 参数, 不依赖环境, 不打印任何 key 值。

用法:
  python3 policy_config_hash_500.py [--write <manifest.json>]
"""
import json, os, sys, hashlib, datetime

MODEL = "doubao-seed-2.0-pro-cloud"
RUN_TAG = "doubao10x500"
HERE = os.path.dirname(os.path.abspath(__file__))
SVF = os.path.join(HERE, "swebench_verified_full")
IDS_FILE = os.path.join(SVF, "verified_500_ids.txt")

# 与 launch_doubao_10x500.sh / gen_report_10way_doubao_pro_500.py 的 CONFIGS 保持同一份
CONFIGS = [
    {"arm": 0, "harness": "zhulong", "policy": "none", "compaction": "basic", "thinking": "low"},
    {"arm": 1, "harness": "zhulong", "policy": "none", "compaction": "basic", "thinking": "medium"},
    {"arm": 2, "harness": "zhulong", "policy": "none", "compaction": "agentic", "thinking": "low"},
    {"arm": 3, "harness": "zhulong", "policy": "none", "compaction": "agentic", "thinking": "medium"},
    {"arm": 4, "harness": "zhulong", "policy": "policy", "compaction": "basic", "thinking": "low"},
    {"arm": 5, "harness": "zhulong", "policy": "policy", "compaction": "basic", "thinking": "medium"},
    {"arm": 6, "harness": "zhulong", "policy": "policy", "compaction": "agentic", "thinking": "low"},
    {"arm": 7, "harness": "zhulong", "policy": "policy", "compaction": "agentic", "thinking": "medium"},
    {"arm": 8, "harness": "cline-patched", "policy": "none", "compaction": "basic", "thinking": "medium"},
    {"arm": 9, "harness": "qiming", "policy": "none", "compaction": "none", "thinking": "none"},
]


def ids_sha256():
    if not os.path.exists(IDS_FILE):
        return "N/A"
    h = hashlib.sha256()
    with open(IDS_FILE, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def arm_hash(cfg, ids_sha):
    s = "|".join([
        cfg["harness"], cfg["policy"], cfg["compaction"], cfg["thinking"],
        MODEL, ids_sha,
    ])
    return hashlib.sha256(s.encode()).hexdigest()[:16]


def build_manifest():
    ids_sha = ids_sha256()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    arms = {}
    for cfg in CONFIGS:
        arms[str(cfg["arm"])] = {
            "config": cfg,
            "config_hash": arm_hash(cfg, ids_sha),
        }
    return {
        "generated": now,
        "model": MODEL,
        "run_tag": RUN_TAG,
        "ids_file": IDS_FILE,
        "ids_sha256": ids_sha,
        "arms": arms,
    }


def main():
    write_path = None
    if "--write" in sys.argv:
        i = sys.argv.index("--write")
        if i + 1 < len(sys.argv):
            write_path = sys.argv[i + 1]
    manifest = build_manifest()
    if write_path:
        with open(write_path, "w") as f:
            json.dump(manifest, f, indent=2)
        print(f"[config_hash] wrote manifest -> {write_path}")
    else:
        print(json.dumps(manifest, indent=2))
    for a, v in manifest["arms"].items():
        cfg = v["config"]
        print(f"  arm{a}: {cfg['harness']}/{cfg['policy']}/{cfg['compaction']}/{cfg['thinking']} -> {v['config_hash']}")


if __name__ == "__main__":
    main()
