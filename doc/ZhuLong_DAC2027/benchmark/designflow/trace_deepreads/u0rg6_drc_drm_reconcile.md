# trace_deepread 1795589463169_u0rg6 — jmgu DRC deck vs DRM reconciliation

- **session**: `1795589463169_u0rg6` (jmgu @ hfeg0plg58, mc=103, physical_verify)
- **keywords**: drc:1076;pdk:48;.def:20;lvs:1;calibre:1 (扫描命中)
- **trace size**: 133 msgs, 903 KB
- **真实用户意图** (msg 0, "任务二"): 资深版图物理验证工程师任务——对同一 CXMT 35H DBC DRAM 工艺的「DRM 设计规则手册」与「DRC rule deck」做深度规则一致性对比，重点是消除「金属代号(Mx/Mxa/My/Myy) ↔ 具体层号(M4/M5)」命名差异造成的误判。输入：DRM(dotted→underscore, TSV id/desc/label/op/value)、DRC deck(underscore, layer-number IDs)、metaloption(code→layers 映射)。输出：结构化报告，识别假阳性(代号展开)与真差异。
- **agent 工作流**: read_files 三份输入 → editor 写 task2_probe.py / task2_drcside.py / task2_reconcile.py(主脚本) → run_approved_command 跑脚本 → 产出 task2_out/{A_pure_expansion.csv, B_layer_split.csv, C_suffix_variants.csv, D_real_diffs.csv, task2_report_tables.md}。
- **可铸造子任务**: DRC↔DRM 归一化对账 CLI(纯标准库)，读三份输入 → 归一化层号前缀回代号 → 分类 matched/true_diff + 值一致性 + 展开组汇总 → 结构化 JSON。
- **真实输入文件现状**: 原始 .drm/part2.rep/metaloption 已从 .75 主机删除(2026-11-25 后清理)，但 agent 产出 task2_out/ 仍在。case 用忠实还原的真实结构化输入(A 可见 + B hidden)，反映真实 trace 的金属代号/层号/规则类型/展开模式。trace_source 已溯源。
- **case**: EDA-Eval-DesignFlow-DrcDeckDrmReconcile-001 (physical_verify, L1, judge=[L0,L1], k=15)
