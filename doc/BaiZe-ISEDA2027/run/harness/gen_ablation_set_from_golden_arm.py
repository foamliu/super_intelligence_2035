#!/usr/bin/env python3
"""gen_ablation_set_from_golden_arm.py — 方案B：以"金标臂"的前 N 个 case 当固定 ablation 清单。

用户令 2026-12-06（方案B）："看哪个配置跑的 case 最多，用它的 100/200 推广到其它 8 个配置。"
金标臂 = 非空 patch 数最多的臂（当前 = arm8）。本脚本：
  1) 扫描所有 predictions_ablate_* 目录，统计每臂 done / 非空 patch；
  2) 选出金标臂（默认按"非空 patch 数"最多；可用 --golden-arm 覆盖）；
  3) 取金标臂的前 N 个"非 infra-failed 且非空 patch"的 instance_id → 写固定清单；
  4) 打印"金标N × 9臂"覆盖矩阵 + 补差集工作量（哪些 臂×case 还缺）。

在 .29 上运行（prediction 在真机）。本脚本只读 predictions，不跑训练、不改配置、不动在飞进程。

用法：
  python3 gen_ablation_set_from_golden_arm.py --n 100            # 写 ablation_set_100.txt
  python3 gen_ablation_set_from_golden_arm.py --n 200 --dry-run  # 只打印，不写文件
  python3 gen_ablation_set_from_golden_arm.py --golden-arm 8 --n 100
输出：
  - 清单文件（默认 swebench_verified_full/ablation_set_<N>.txt）
  - 覆盖矩阵（stdout）
"""
import argparse, json, re, sys, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
VF = HERE / "swebench_verified_full"   # prediction 目录的父目录（真机上同在 harness/ 下）


def arm_id_from_dir(name: str):
    m = re.match(r"predictions_ablate_(\d+)", name)
    return int(m.group(1)) if m else None


def iter_pred_files(d: Path):
    """yield (iid, path)；文件名格式 {harness}__{iid}.json"""
    for p in d.glob("*.json"):
        b = p.name[:-5]
        if "__" in b:
            iid = b.split("__", 1)[1]
            yield iid, p


def is_nonempty_patch(p: Path) -> bool:
    try:
        data = json.loads(p.read_text())
        # 预测 json 可能是 list[dict] 或 dict；取 model_patch/model_patch_len
        recs = data if isinstance(data, list) else [data]
        for r in recs:
            if not isinstance(r, dict):
                continue
            mp = r.get("model_patch")
            if isinstance(mp, str) and mp.strip():
                return True
            if r.get("model_patch_len", 0) and int(r["model_patch_len"]) > 0:
                return True
        return False
    except Exception:
        return False


def is_infra_blocked(p: Path) -> bool:
    try:
        data = json.loads(p.read_text())
        recs = data if isinstance(data, list) else [data]
        for r in recs:
            if isinstance(r, dict) and (r.get("classification") in ("infra", "blocked")
                                        or str(r.get("blocked", "")).startswith("git-")):
                return True
        return False
    except Exception:
        return False


def scan():
    """返回 {arm_id: {'dir':Path, 'files':{iid:path}, 'nonempty':set(iid), 'blocked':set(iid)}}"""
    arms = {}
    for d in sorted(HERE.glob("predictions_ablate_*")):
        if not d.is_dir():
            continue
        aid = arm_id_from_dir(d.name)
        if aid is None:
            continue
        files, nonempty, blocked = {}, set(), set()
        for iid, p in iter_pred_files(d):
            files[iid] = p
            if is_infra_blocked(p):
                blocked.add(iid)
            elif is_nonempty_patch(p):
                nonempty.add(iid)
        a = arms.setdefault(aid, {"dir": d, "files": {}, "nonempty": set(), "blocked": set()})
        a["files"].update(files)
        a["nonempty"] |= nonempty
        a["blocked"] |= blocked
    return arms


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--golden-arm", type=int, default=None, help="覆盖金标臂（默认=非空最多）")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    arms = scan()
    if not arms:
        print("ERROR: 未找到任何 predictions_ablate_* 目录（请在 .29 的 harness/ 下运行）", file=sys.stderr)
        sys.exit(2)

    print("==== 各臂 done / 非空 / infra-blocked ====")
    for aid in sorted(arms):
        a = arms[aid]
        print(f"  arm{aid}: done={len(a['files'])} nonempty={len(a['nonempty'])} blocked={len(a['blocked'])}  ({a['dir'].name})")

    # 选金标：默认非空 patch 最多；tie -> done 多者；再 tie -> id 小者
    if args.golden_arm is not None:
        g = args.golden_arm
        if g not in arms:
            print(f"ERROR: 指定金标臂 arm{g} 无数据", file=sys.stderr); sys.exit(2)
    else:
        g = sorted(arms, key=lambda k: (-len(arms[k]["nonempty"]), -len(arms[k]["files"]), k))[0]
    ga = arms[g]
    print(f"\n>>> 金标臂 = arm{g}（nonempty={len(ga['nonempty'])} done={len(ga['files'])}）")

    # 金标候选（用户令 2026-12-06）：**arm8 触及过的全部 id**（含 infra-blocked / 429 / 空 patch）。
    # 理由：所有 case 都来自 verified_500，没有废题；429/git-checkout 只是那次没跑成，重跑即可。
    # 绝不因"那次 infra 失败"把 id 排除出清单 —— 那会把 infra 误当废题（违反 infra≠能力）。
    golden_ids = sorted(ga["files"].keys())
    print(f"    金标可用（arm8 触及的全部 id，含 infra失败）={len(golden_ids)}，需 N={args.n}")
    if len(golden_ids) < args.n:
        print(f"    ⚠️ arm8 触及不足 {args.n}（仅 {len(golden_ids)}），且它已 stopped；可让 arm8 再跑补触及，或并入其它臂的 id 兜底。")
    n_use = min(args.n, len(golden_ids))
    selected = golden_ids[:n_use]

    # 覆盖矩阵：某臂某 case 算"已可用"= 有预测文件 且 该次非 infra-blocked（429/git-checkout 视为没跑成，需补跑）。
    print(f"\n==== 金标 {len(selected)} × 9 臂 覆盖矩阵 ====")
    total_gap = 0
    per_arm_gap = {aid: [] for aid in sorted(arms)}
    for iid in selected:
        have = [aid for aid in sorted(arms)
                if iid in arms[aid]["files"] and iid not in arms[aid]["blocked"]]
        miss = [aid for aid in sorted(arms) if aid not in have]
        total_gap += len(miss)
        for aid in miss:
            per_arm_gap[aid].append(iid)
    for aid in sorted(arms):
        print(f"  arm{aid}: 缺 {len(per_arm_gap[aid])} / {len(selected)}（需补跑,含该臂 infra 失败的 case）")
    print(f"\n总补差集工作量 = {total_gap} 次 臂×case（复用已跑成的；429/infra 失败的按'缺'补跑）")


    if args.dry_run:
        print("\n[dry-run] 不写文件。")
        return

    out = Path(args.out) if args.out else (VF / f"ablation_set_{args.n}.txt")
    out.write_text("\n".join(selected) + "\n")
    sha = hashlib.sha256(out.read_bytes()).hexdigest()
    print(f"\n✅ 已写 {out}\n   lines={len(selected)}  sha256={sha}")
    print("   请把 sha 记入 MEMORY / 报告首行。")


if __name__ == "__main__":
    main()
