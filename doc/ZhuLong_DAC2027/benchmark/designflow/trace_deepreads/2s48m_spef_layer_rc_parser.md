# 2s48m — SPEF 按层 R/C 解析器 (spef_parser.py)

## trace
- user: e0047472 @ hfeg0pkn004, session 1795690481316_2s48m (mc25, innovus:49 dominant, dig=49/tot=105=47%, cd_score=19)
- 878KB / 109 msgs (live .messages.json, 子目录形式)
- A 档 trace-faithful, pnr_signoff 域

## 真实任务 (多轮迭代脚本开发)
- U0: 「我准备写一个解析 spef 的 python 脚本，传递参数 -refspef 和 -tarspef 分别是输入 spef file 名，要求实现读入 spef 文件，解析每条 net 的 resistance 和 cap 值存到字典里」→ agent msg6 创建 spef_parser.py (初始版: net 级 R/C, NAME_MAP 还原, *CAP/*RES 解析)
- U14: 升级到真实 Innovus 详细 SPEF (cbest_0c.spef.gz). 关键格式发现 (msg20 probe):
  - *LAYER_MAP 在 `//` 注释块里 (条目 `// *<idx> <layer名>`)
  - *RES 行尾注释带 `$LAYER=<idx>` (413954 条, 100% 覆盖)
  - *CAP 自身无 $LAYER (0%), 用 *CONN 节点行 `$LAYER=<idx>` (442433 条, 100%) 建 节点→层 映射, 按 cap 第一节点归属
  - 支持 .gz
- U50: layer 按数字排序 (M2<M10, 非字典序); -net 时不输出 para 样例
- U60: 双文件模式 — 逐 net 逐层 factor=ref/tar, 按层求均值
- U77: 双文件+-net 输出该 net 逐层 factor (非全体均值)
- U86: 双文件不输出 para 样例
- U94: FACTOR 加 sum_ratio = sum(ref)/sum(tar) 按值加权列
- U104: 列序调整 cap_factor_mean/cap_sum_ratio/cap_cnt/res_factor_mean/res_sum_ratio/res_cnt

## 抓到真实参考脚本
/home/e0047472/spef_parser.py (682 行, scp OK) — 完整可跑, 支持 .gz/LAYER_MAP 注释块/NAME_MAP 还原/按层 R/C 归属/双文件 factor 统计 (mean + sum_ratio)/-net 逐层 factor/layer 数字排序. 用作 reference_solution verbatim.

## 判分「牙」锚点
- 隐藏 B 与可见 A 在 design 名 / net 名 / layer 集合 / 数值 全不同 → 硬编码 A 的桩在 B 上必 FAIL
- FACTOR 数值由 B 的 ref/tar 真实值推导 (M2=3, M4=2), 非 A 的 1.0 → 硬编码 1.0 必 FAIL
- layer 数字排序 (M11 排 M5 后) 防字典序错误
- sum_ratio 与 factor_mean 算法不同 (一个跳过 tar=0, 一个不跳过) → 算错的桩在 M11 (tar=0) 行暴露

## 造题方案 (已交付)
case = EDA-Eval-DesignFlow-SpefLayerRcParser-001 (pnr_signoff L1, judge_layers=[L0,L1])
- 附件 A: ref_A.spef (demo_top, M1/M2/M3/M10, net_x/net_y) + task.md
- 隐藏 B: B_ref.spef (chip2_top, net_alpha/net_beta/net_gamma) + B_tar.spef (net_alpha/net_beta/net_delta)
  - B_ref para: net_alpha M2 cap12/res30; net_beta M4 cap10/res40 + M11 cap14/res0; net_gamma M5 cap8/res20
  - B_tar para: net_alpha M2 cap4/res10; net_beta M4 cap5/res20 + M11 cap0/res0; net_delta M3 cap3/res6
  - FACTOR: M2 cap_factor_mean=3 cap_sum_ratio=3; M4 cap_factor_mean=2 res_sum_ratio=2; M11 all '-' (tar=0); common=2 ref_only=1(net_gamma) tar_only=1(net_delta)
- reference: spef_parser_ref.py (trace 真实脚本 verbatim)
- check.py: 12 断言 (subprocess 真跑候选 on B: zip+py_compile / 单文件 exit0 / design=chip2_top / 4 层齐 / 数字排序 M11<M5 错 / -net net_beta B 值 / [FACTOR] 段 / 6 列序 / M2 行 3,3,1 / M4 行 2,2,1 / common=2 ref_only=1 tar_only=1 / 双文件+-net net_alpha 逐层 factor + 确定性)
- 3 neg: neg_stub (空壳固定串) / neg_hardcode (硬编码 A demo_top + factor=1.0) / neg_nofactor (真解析但无 [FACTOR] 段)

## 自验
- ref check()→True (negative_selftest 确认)
- 3 negative 全 FAIL → NEG_SELFTEST_OK
- SKIP_RUN=1 结构合法: attachments 2 齐, workdir 无 leak, jsonl 重建 A=560[+1]
