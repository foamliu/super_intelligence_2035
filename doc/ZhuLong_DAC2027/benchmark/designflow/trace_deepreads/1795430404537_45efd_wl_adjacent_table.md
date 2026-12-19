# trace_deepread · 1795430404537_45efd · ziyuny @ hfeg0pnd001

- user: ziyuny, host: hfeg0pnd001 (10.129.32.189), session: 1795430404537_45efd, mc=60
- domain keywords: drc:248 / calibre:95 / .spi:69 / lvs:52 / .gds:43 / .cdl:33

## 真实意图（逐字）

用户调 `wl-adjacent-detect` skill：对 BL 耦合测试 GDS
`/proj/ddgoa/V0/ver/lvs_argus/BL_coupling_tpc_help_444matspace_rev7_modifyWL_1113bk/A_mblx744_e_wlo_WL/A_mblx744_e_wlo_WL.gds`
（顶层 cell `A_mblx744_e_wlo_WL`）跑 Calibre DRC（`EXTERNAL < 0.182`），找相邻
WL 对，再按用户给的 4 级递推规则出 4 张 CSV 对表。用户在首条消息里写明了 4 级
数学条件（Δ = WL 编号差；表 n 保留 Δ×2 mod 2^n == 0，即 Δ % 2^(n-1) == 0）。

## assistant 工具链 / 关键产物

1. **S0 侦察**：list_allowed_files 确认 GDS 存在 + .cdl/.spi 网表在旁；get_agent_policy_status 确认 python-runner/shell-runner 可用。
2. **S1 pattern 翻译**：
   - 写 `census_nets.py` 普查 .spi/.cdl 顶层 pin → 顶层 pin 只有 H_WLo* 族（592 bit × 4 family）。
   - 写 `gds_text_census.py`（v1/v2/v3 迭代修 bug）流式解析 GDS 二进制 TEXT 记录 → ground truth：顶层 cell `A_mblx744_e_wlo_WL`，4736 个 WL 标签（4 族 × 592 bit × 2 份），全在 layer=504/texttype=251（M3A_pin）；H_WLe<565> 仅 1 个、在子 cell 内部（deck `TEXT DEPTH PRIMARY` 只读顶层 → 抓不到 → e-e 对本 GDS 为 0，数据事实）。
   - 定宽松 pattern `?WL?<?>`（SVRF），严格 pattern `^[A-Za-z_]*WL[oe][0-9A-Za-z_]*<[0-9]+>$`。
3. **S2 Calibre**：rundrc.sh 提交 bsub Job<3967760>，space=0.182，13 rulecheck，0 violation，1 秒跑完；deck 副本 LAYER PATH/PRIMARY/4 行 NET/3 行 EXTERNAL 核对无误。
4. **S3 体检**：写 `s3_triage.py` → unattached-text=0、ERROR=0；ordinal 越界 12 hit 集中在无标签链（hsp/m2a/m1a attach 步）+ MERGE 步，m3a attach 链零告警 → 判「无标签链已知退化现象」。
5. **S4 parser**：`parse_wl_pairs.py`（skill 自带）读 12 个 .rep → 1705 对/1134 WL；multi-member(≥3)=0、跨链 WARNING=0、one-sided=1184（=子 cell 内部标签网，TEXT DEPTH PRIMARY 抓不到，与预期吻合）。
6. **S5 CSV**：`rep2csv.py` → `wl_adjacent_table.csv`（RFC4180）。
7. **S6 4 级后处理**：写 `make_wl_tables.py` 按用户规则出 4 张 CSV：
   - wl_same_type_all.csv: 1134 WL / 1705 对（全 o-o）
   - wl_same_type_d2.csv: 368 WL / 232 对（Δ%2==0）
   - wl_same_type_d4.csv: 109 对（Δ%4==0）
   - wl_same_type_d8.csv: 91 对（Δ%8==0）
   - Δ 直方图与各级和自洽（偶 Δ 和=232 ✓，%4==0 和=109 ✓，%8==0 和=91 ✓）。
8. **验收**：写 `csv_validate.py` 抽查 4 CSV 内容 + unnamed 审计。

## 合成决策

- **层级**：L1 produce（纯 stdlib，无真 EDA 工具调用 → judge_layers [L0,L1]）。
- **抽取核心**：后处理逻辑 = 读 .rep（CLUSTER 对行，跳过 empty-vector/告警/非WL/跨类型）+ bit 解析 + 4 级 delta 过滤 + per-WL 邻接表 CSV。Calibre/GDS 部分是上游工具，given。
- **A（可见）**：task_brief.md（4 级规则 + .rep 格式 + 命名约定）+ sample.rep（小，单 family H_WLo，14 对 + 噪声）。
- **hidden B**：hidden.rep（4 family H_WLo/H_WLe/H_WLo1/H_WLe1，both e/o，66 对，多 rulecheck 段，跨类型/非WL 噪声行）+ scenario_B.json（期望邻接 + 行数 58/36/21/19 + spot 对 + 禁用 A token）。B 与 A 零重叠（family/对/行数全不同）。
- **check.py 17 断言**：见 case JSON test_rationale。
- **查重**：已存在 DrcDeckCodeDescAudit/RuleProvenanceExtract/RuleCompare/SuffixXform/SummaryCountCompare/SvrfDeckStructureAnalyze/SvdbSinglePointNetQuery 等 → 角度全不同（本 case = WL 相邻对 .rep 解析 + 4 级 delta 递推过滤 + per-WL 邻接 CSV，非 deck 解析/比较/SVDB 查询）。
