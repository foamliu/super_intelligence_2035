# Deepread — 1796116744932_fc5h9 (CDL extract skill planner)

## 元信息
- session: `1796116744932_fc5h9.messages.json` (352 msgs, 1.6MB)
- user: taodu @ hfeg0plg18
- match_count: 324 (aether:194 / netlist:120 / cdl:95 / lvs:80 / schematic:75 / virtuoso:60 / drc:55 / pyaether:90, verilog=0)
- claim: C ledger r2098 (2026-12-05 08:24), 新用户，跨 4-shard ledger 0
- source: freshpool_C_20261204_newscan.tsv

## 真实任务摘要
用户 taodu 维护 agent skill `cxmt_cad_extract_cdl_netlist`（从 Virtuoso/Aether 原理图抽 CDL 网表供 LVS 用）。trace 352 msgs 分 5 段：

### 段 1: skill 重命名 + 路径引用同步
- skill 从 `cdl-extract` 重命名为 `cxmt_cad_extract_cdl_netlist`
- 12 处路径引用需同步更新（skill dir / manifest / wrapper / log path 等）
- agent grep 全仓引用逐条改，用户验收 12/12 同步

### 段 2: AF_PPRLatMux CDL 抽取（Virtuoso V-B 平台）
- env 探测判平台 = Virtuoso V-B（非 Aether）
- V-B 6 步流：open sch / env set / attach cdf / keep subckt? / stream out .scs / 读回转 .cdl
- 抽出 AF_PPRLatMux 的 CDL 网表供 LVS

### 段 3: reject 缺 cellName 的请求
- 请求未带 cellName → skill 直接 err exit 1，不进入抽取流
- status≠ok + error 字段说明缺参数

### 段 4: stdout/stderr/rc 契约（关键纠偏）
- agent 初版把诊断信息混进 stdout
- 用户纠正：stdout 必须只一行 CDL 路径（供下游 LVS pipe 读），诊断进 stderr
- 最终契约：stdout=cdl_path(单行) / stderr=diag / rc=0(success)|1(fail)

### 段 5: pre-extract 删旧 CDL（两平台 + hard-error on rm fail）
- 抽取前若旧 CDL 存在且存在性检查通过 → 先删再抽
- Aether 与 Virtuoso-V-B 两平台都执行此 pre-action
- rm 失败 → hard-error（status≠ok + pre_actions 含 delete + error 携 path），不继续抽

## 离线可判分核心（case 抽离）
剥离真实 EDA 副作用（open sch / stream out / db 操作），只判决策与契约：
1. **plan_cdl_extraction(env_probe, params) -> dict**: 平台决策（Aether vs Virtuoso-V-B）、[2b] stale-CDL delete 时机、stdout/stderr/rc 契约、pre_actions 序列
2. **validate_cdl(cdl_text, cell_name) -> dict**: 6 硬门（首行 .SUBCKT <cell> / .SUBCKT-.ENDS 配对计数 / .PININFO 存在 / inh_ 器件硬 gate / power-bulk `!` pin 在 .SUBCKT 名单 / ENDS 名匹配）

## case 产出
- **EDA-Eval-DesignFlow-CdlExtractSkillPlanner-001** (layout_aether [L0,L1], k14)
- A=可见 (V-B / AF_PPRLatMux / 合法 cdl)
- B=hidden (Aether / SA_BufX4 / vdd1! power pin)
- B2=hidden (reject 缺 cellName + invalid inh_ 器件 + .SUBCKT/.ENDS 不配对，三段同触发)
- 3 negative: empty_shell(→FAIL 1) / print_expected(→FAIL 6) / core_deleted(→FAIL 8)
- check.py 独立 oracle（baked B/B2 + 重新走 6 门校验，不 import reference）
