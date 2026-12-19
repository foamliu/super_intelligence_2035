# Deepread — 1795430404537_45efd (ziyuny, hfeg0plg104/10.129.8.134-class)

- trace: `1795430404537_45efd.messages.json`, 63 msgs, 610KB
- domain: physical_verify (Calibre DRC WL adjacent-pair detection), mc=60 (drc:248 / calibre:95 / lvs:52 / .gds:43 / .cdl:33 / .spi:69 / netlist:15)
- user: ziyuny @ hfeg0plg104
- claimed+marked: r1696 shard C (physical_verify), 2026-12-01, case=EDA-Eval-DesignFlow-WlAdjacentPairTriage-001

## 用户原始意图

ziyuny 调用自定义 skill `wl-adjacent-detect`：给 GDS 路径 + WL 命名正则 + space 阈值（缺省 0.182μm），
自动跑 Calibre DRC（rundrc.sh）找相邻 WL 对 → parser 提取 .rep → rep2csv 出 4 级递推 CSV 表。
后续多次 "go on" 推进。assistant 编排 S0 侦察(GDS pins/顶层 cell)→S1 pattern(宽松/严格正则)→
S2 Calibre(13 rulecheck,0 violation)→S3 体检(unattached=0/ERROR=0)→S4 parser(1705 对/1134 WL,
multi-member=0,跨链 WARNING=0,one-sided=1184)→S5 CSV→S6 验收。

## 任务本质（重构为 produce-task）

把「.rep 解析 + 4 级递推表」这一步抽成独立交付：参数化 Python CLI 读 Calibre DRC `.rep`，
按 RULECHECK 块解析命名 WL 对、算 Δ=|idx_a-idx_b|、出 4 级整除性递推表(all/d2/d4/d8)+嵌套校验+Δ 直方图。

## 关键产物结构（case fixture 蓝本）

- `.rep` 块格式：`RULECHECK: <name>` 起一段，块内每行 `<WL名> (x y) (x y)`；`<empty vector>`=无名命中；
  ≥3 命名 net = multi-member 块（非对）。
- WL 名正则 `^[A-Za-z_]*WL[oe][0-9]*<[0-9]+>$`，`<N>` 是序号 index；o/e 是名字里的族标记（非 bit 奇偶）。
- 4 级表：all=全部对；d2=Δ%2==0；d4=Δ%4==0；d8=Δ%8==0；严格嵌套 d8⊆d4⊆d2⊆all（整除性保证）。
- 每个 table 报 pair_count + wl_count（表内不同 WL 名数）。

## case 合成（本轮交付）

- task_id: `EDA-Eval-DesignFlow-WlAdjacentPairTriage-001`（physical_verify, L1, judge=[L0,L1]）。
- 交付：`wl_pairs.py` 纯 stdlib CLI，读 `.rep`（<path>|--stdin），输出 JSON(META/PAIRS/DELTA_HIST/TABLES/NESTING_OK)。
- A：`drc_wl_adj_A.rep`（metal-3/Mxa，H_WLo1/H_WLe1 族，8 块 6 对 2 unnamed，Δ={1,6,4,8,30,2}）。
- hidden B：`drc_wl_adj_B.rep`（metal-5/Mxb，H_WLo2/H_WLe2 族，14 块 11 对 2 unnamed 1 multi，不同 Δ 分布）。
- check：独立 oracle 重新解析 B，16 条断言（META 计数/对成员集合/Δ 正确/直方图/4 表计数/嵌套/反硬编码/
  --stdin 一致+随机抽样/malformed exit≠0）。k=16。
- 自验全绿：ref PASS 16/16 + 3 negatives(naive_stub/always_pass_stub/core_deleted) 全 FAIL +
  SKIP_RUN=1 framework accept(infra_fail=0/hook_blocks=0/no-leak/attachments copied) +
  test sha 同步(case JSON test == check.py, sha fcb0879537d1) + build_jsonl C 710→711。

## 状态
已交付，1 case 落库。
