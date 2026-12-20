# Deepread: 1795604645918_nmjkq (wenhanz@hfeg0plg91, mc119)

## 用户意图
wenhanz 是 stdcell 版图设计工程师，用 Calibre/Argus 跑 fullchip 级 DRC 后看到上百个违例。
绝大多数是 chip-level 规则（sealring/border/SOH dummy/density/via redundancy/latch-up guardring/well width），
stdcell 设计者不需要修。用户构建了 `stdcell-drc-check` skill，核心是 `classify_drc_rules.py` 脚本，
解析 DRC .out 文件，按规则名前缀分类为 chip-level（可忽略）vs stdcell-relevant（需关注），一键过滤。

## 关键文件
- `scripts/classify_drc_rules.py`：解析 DRC .out，提取 rule_name/comment/violation_count，按前缀分类
- `scripts/drc_location.py`：按 `/rundata/{project}/{version}/ver/drc_argus/{Library}/{Cell}/{Cell}.drc.out` 定位报告
- DRC .out 格式：规则名行 → `  0 描述` → `; 注释` → `p N N` 违例坐标

## 分类体系（从 skill 描述提取）
| 规则前缀 | 类别 | chip/stdcell |
|---|---|---|
| SEALRING | chip-sealring | chip |
| DGX_F_023 / BORD | chip-border | chip |
| NC1/NC2/SN1/SN2/WL/AR_SOH | chip-soh-dummy | chip |
| DENSITY | chip-density | chip |
| V1/V1A/V2A_F_012 | chip-via-redundancy | chip |
| LU_S_007/LU_S_009/LU_W_012/LU_F_012 | chip-lu-guardring | chip |
| PW_W_000 | chip-well-width | chip |
| M0A_S_026 | chip-m0a-space | chip |
| M1A_S_030 | chip-m1a-voltage | chip |
| PDK_FB_PCA_TOUCH | chip-pca-touch | chip |
| PDK_FB_SKEW_CHECK | chip-skew-check | chip |
| PDK_FB_FMARK | chip-fmark | chip |
| M1_LS_04 | stdcell-m1-spacing | stdcell |
| 其他 | unknown-check | unknown |

## 合成决策
- L1 离线 Python（纯标准库，不依赖 EDA 工具）
- 造 nand3x2.drc.out (A, 20 rules/81 violations) + invLx2.drc.out (B, 20 rules/116 violations)
- check.py 14 断言：解析/分类/计数/JSON summary/cross-input guard/3-run 确定性
- 3 neg: empty/print/grep 全 FAIL distinct

## INFRA
- .75 eda_flow open_session + ssh 10.129.8.223 (hfeg0plg91 IP) 秒级
- session 在子目录 `/home/wenhanz/.cline/data/sessions/1795604645918_nmjkq/1795604645918_nmjkq.messages.json`
- 457KB / 70 msgs，第一条是 skill 调用（stdcell-drc-check），后续多为空 user msg（工具审批）
- classify_drc_rules.py 原始解析器 regex `[A-Z][A-Z0-9]+_[A-Z]+_[0-9]+...` 无法匹配多段规则名（NC1_SOH_F_007_02/PDK_FB_PCA_TOUCH_00/DENSITY_M1_001）→ 参考解改进为 `[A-Z][A-Z0-9]+_` split + `^[A-Z][A-Z0-9_]+$` 校验
