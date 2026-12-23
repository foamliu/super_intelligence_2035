#!/usr/bin/env python3
"""qiming prompt 语言消融（zh vs en）报告生成器。

读取：
  - manifest  swebench_verified_full/reports/qiming_lang_ablation_flash_en_1221_manifest.json
              （main 50 分桶 empty_patch_25 / eval_error_25 + neg_control_10 + excluded_infra）
  - zh 基线   swebench_verified_full/reports/eval_ablate_5_1214_deepseekv4flash6x500_qiming.json
              （resolved=205 / failed=295 的实例集合，本题集 60 题从其中抽取）
  - en 重跑   swebench_verified_full/reports/eval_ablate_lang_ablation_flash_en_1221.json
              （run_qiming_lang_ablation_eval.sh 产出：resolved/failed/infra_or_quota）

计算：
  - 主样本救回率 = en resolved / 50（zh 下这 50 全 fail=0%）
  - McNemar（配对，zh vs en，主样本 50）
  - 负对照 10 题英文保持率（≥8/10 判英文不退化）
  - 逐题对照表

预注册判据（2026-12-21 用户令，跑完不改）：
  救回率≥20% 且 McNemar p<0.05 ⇒ 语言重要变量；<10% ⇒ 语言非主因（主因=极简无引导）；
  10-20% ⇒ 次要变量扩样本；负对照 10 题 ≥8/10 仍 pass（否则英文有损）。
"""
from __future__ import annotations
import argparse, json
from math import comb, erfc, sqrt
from pathlib import Path
from datetime import datetime

HERE = Path(__file__).resolve().parent
REPORTS = HERE / "swebench_verified_full" / "reports"
RUN_REPORTS = HERE.parent / "reports"   # doc/BaiZe-ISEDA2027/run/reports (人读 HTML)


def load_json(p: Path):
    return json.loads(p.read_text())


def mcnemar_exact(b: int, c: int):
    """返回 (b, c, chi2, p)。b=zh失败→en通过(救回), c=zh通过→en失败(退化)。"""
    n_disc = b + c
    if n_disc == 0:
        return b, c, 0.0, 1.0
    k = min(b, c)
    p = 2 * sum(comb(n_disc, i) for i in range(k + 1)) * (0.5 ** n_disc)
    p = min(p, 1.0)
    chi2 = 0.0
    if n_disc >= 25:
        chi2 = abs(b - c) ** 2 / n_disc
        p = erfc(sqrt(chi2 / 2))
    return b, c, round(chi2, 3), round(p, 4)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default=str(REPORTS / "qiming_lang_ablation_flash_en_1221_manifest.json"))
    ap.add_argument("--zh-eval", default=str(REPORTS / "eval_ablate_5_1214_deepseekv4flash6x500_qiming.json"))
    ap.add_argument("--en-eval", default=str(REPORTS / "eval_ablate_lang_ablation_flash_en_1221.json"))
    ap.add_argument("--out", default=str(RUN_REPORTS / "report_qiming_lang_ablation_zh.html"))
    args = ap.parse_args()

    manifest = load_json(Path(args.manifest))
    zh = load_json(Path(args.zh_eval))
    en = load_json(Path(args.en_eval))

    zh_resolved = set(zh.get("resolved", []))
    zh_failed = set(zh.get("failed", []))
    en_resolved = set(en.get("resolved", []))
    en_failed = set(en.get("failed", []))
    en_infra = set(x.split("(")[0] for x in en.get("infra_or_quota", []))

    main = manifest["empty_patch_25"] + manifest["eval_error_25"]
    neg = manifest["neg_control_10"]
    excluded = manifest.get("excluded_infra", [])
    bucket = {i: "empty_patch" for i in manifest["empty_patch_25"]}
    bucket.update({i: "eval_error" for i in manifest["eval_error_25"]})
    bucket.update({i: "neg_control" for i in neg})

    # ---- 主样本（50，zh 全 fail）----
    rescue = [i for i in main if i in en_resolved]
    main_en_infra = [i for i in main if i in en_infra]
    main_en_failed = [i for i in main if i in en_failed]
    n_main = len(main)
    rescue_rate = len(rescue) / n_main * 100.0
    b, c, chi2, p = mcnemar_exact(len(rescue), 0)

    # ---- 负对照（10，zh 全 pass）----
    neg_keep = [i for i in neg if i in en_resolved]
    neg_degen = [i for i in neg if i in en_failed]
    neg_infra = [i for i in neg if i in en_infra]
    nb, nc, nchi2, np = mcnemar_exact(0, len(neg_degen))

    # ---- 结论措辞 ----
    if rescue_rate >= 20.0 and p < 0.05:
        verdict = "语言是重要变量（救回率≥20% 且 McNemar p<0.05）"
    elif rescue_rate < 10.0:
        verdict = "语言非主因（救回率<10%，主因=极简无引导）"
    elif 10.0 <= rescue_rate < 20.0:
        verdict = "语言为次要变量（救回率 10-20%，需扩样本）"
    else:
        verdict = f"救回率≥20% 但 McNemar p={p}≥0.05（边缘，需扩样本确认）"
    neg_ok = len(neg_keep) >= 8
    neg_verdict = f"负对照 {len(neg_keep)}/10 仍 pass（{'英文不退化' if neg_ok else '⚠️ 英文有损'})"

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ---- 逐题对照表 ----
    def zh_status(i):
        if i in zh_resolved: return "pass"
        if i in zh_failed: return "fail"
        return "?"
    def en_status(i):
        if i in en_resolved: return "pass"
        if i in en_failed: return "fail"
        if i in en_infra: return "infra"
        return "?"

    rows = ""
    for i in main + neg:
        zs, es = zh_status(i), en_status(i)
        cls = ""
        if i in main and es == "pass":
            cls = "style='background:#e8f5e9'"
        elif i in neg and es == "fail":
            cls = "style='background:#ffebee'"
        rows += (
            f"<tr {cls}><td><code>{i}</code></td><td>{bucket[i]}</td>"
            f"<td>{zs}</td><td>{es}</td></tr>\n"
        )

    html = f"""<!DOCTYPE html>
<html lang="zh"><head><meta charset="utf-8">
<title>qiming prompt 语言消融（zh vs en）— flash</title>
<style>
body{{font-family:-apple-system,'Segoe UI',sans-serif;margin:2rem;color:#222;max-width:1100px}}
h1{{font-size:1.4rem}} h2{{font-size:1.1rem;margin-top:1.5rem}}
table{{border-collapse:collapse;width:100%;font-size:.85rem}}
th,td{{border:1px solid #ddd;padding:4px 8px;text-align:left}}
th{{background:#f5f5f5}} code{{font-size:.8rem}}
.meta{{color:#666;font-size:.8rem}} .verdict{{font-size:1rem;font-weight:600;margin:.5rem 0}}
.good{{color:#2e7d32}} .warn{{color:#c62828}}
</style></head><body>
<h1>qiming prompt 语言消融对照实验（zh vs en）— deepseek-v4-flash</h1>
<div class="meta">生成时间 {now} · 模型 deepseek-v4-flash · 题集 SWE-bench Verified 500 抽取 · 唯一自变量=system prompt 语言（en 逐字等价翻译，commit 08a3ec3）</div>
<div class="meta">主样本 50（zh 全 fail=0%，empty_patch 25 + eval_error 坏 patch 25）+ 负对照 10（zh 全 pass）+ 排除 infra 3（django-11095/14434/14500）</div>

<h2>核心结论</h2>
<div class="verdict">救回率（主样本 50）= <b>{rescue_rate:.1f}%</b>（{len(rescue)}/{n_main}）· McNemar b={b} c={c} p={p}</div>
<div class="verdict">判定：<span class="{'good' if '重要' in verdict else ''}">{verdict}</span></div>
<div class="verdict">负对照：<span class="{'good' if neg_ok else 'warn'}">{neg_verdict}</span>（退化 {len(neg_degen)}/10，McNemar p={np}）</div>
<div class="meta">预注册判据：救回率≥20% 且 p&lt;0.05 ⇒ 语言重要；&lt;10% ⇒ 非主因；10-20% ⇒ 次要扩样本；负对照 ≥8/10 仍 pass。</div>

<h2>逐题对照表（zh vs en）</h2>
<table><tr><th>instance_id</th><th>桶</th><th>zh</th><th>en</th></tr>
{rows}</table>

<h2>口径</h2>
<div class="meta">zh 基线 = eval_ablate_5_1214_deepseekv4flash6x500_qiming.json（resolved=205/failed=295，n=500）；en = eval_ablate_lang_ablation_flash_en_1221.json。同 check.py / 同 timeout 1800 / 同 maxTurns / 同判分。en infra 主样本 {len(main_en_infra)} 题、负对照 {len(neg_infra)} 题已单列（不入 Pass@1 分母）。</div>
</body></html>"""

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    print(f"[gen_report] {out} ({len(html)}B)")
    print(f"  主样本 50: en resolved={len(rescue)}  rescue_rate={rescue_rate:.1f}%  McNemar b={b} c={c} p={p}")
    print(f"  负对照 10: en resolved={len(neg_keep)}  退化={len(neg_degen)}  McNemar p={np}")
    print(f"  en infra: 主样本 {len(main_en_infra)} / 负对照 {len(neg_infra)}")
    print(f"  verdict: {verdict} | {neg_verdict}")


if __name__ == "__main__":
    main()
