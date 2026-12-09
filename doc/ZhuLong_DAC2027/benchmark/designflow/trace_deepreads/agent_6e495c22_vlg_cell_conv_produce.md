# Deepread — agent_6e495c22 (VlgCellConvProduce-001)

- session: `agent_6e495c22-ea8b-4efd-86e3-0ebaa6638ab9.messages.json`
- user/host: wellesc / hfeg0pkn001 (mc=1378, verification domain)
- session dir (on .75): `/home/wellesc/.cline/data/sessions/1796208705146_9by4v/`
- scan source: `ssh_eda_search_20261207_082212/summary.tsv`
- taskType: subagent_task (parent thread `1796208705146_9by4v`), 1135 msgs / 581 user turns
- sibling wellesc verification subagents (same parent flow `VerilogLib_Convert_Verify_V3`):
  - `agent_6e495c22` (本 case) — std-cell conversion/verify
  - `agent_99b4ca29` — conversion/fix batch
  - `agent_ac7641d8` — conversion/fix phase
  - 均 unclaimed in shard-A ledger，可作未来 A 域 case 备料

## Trace gold

用户令 assistant 在 `VerilogLib_Convert_Verify_V3_wellesc/` 流水线里把工艺原厂 Verilog 单元库
（用 transistor primitive `ntn`/`ptn` + `<cell>__gld` wrapper 表达）转换成项目内部标准单元库格式
（用 `inv_base` / `and` primitive / `fgc_pwrstate_monitor` / specify block 表达）。

assistant 写了一套转换+校验脚本：解析 org Verilog → 生成 converted SV → 跑 selfcheck.py
（生产结构校验器，断言 C1-C9：module 存在 / port 方向 / inv_base 实例化 / specify 路径 / 无 org 残留…）。

## 抽取的 case (EDA-Eval-DesignFlow-VlgCellConvProduce-001)

- 模式：produce-task — SUT 写 `convert_cell.py <org_v> <out_sv>` 读 org Verilog 单元，输出 converted SV
- 规则文件作附件：20-wrapper.md（gld wrapper 规则）/ 30-comb.md（组合单元折叠规则 Style-1 `and`+inv_base）/ 40-blacklist.md（禁用 primitive）/ 50-baseblocks.md（可用 base block：inv_base 等）
- selfcheck.py 作附件 + reference 副本（check() 直接调它判 converted 结构）
- 可见 A = `invGSx1`（1 输入 inverter，1 ntn + 1 ptn → `inv_base`）
- 隐藏 B = `nand2CSx1`（2 输入 NAND，4 transistor → Style-1 折叠成 `and` primitive + `inv_base`）— 不同 family/结构/输入数，击败 A-memoriser
- L1-only：L2.live 需要 simlib_base.sv + ntn/ptn 模块定义才能编译，超时预算，跳过
- check.py k=12 (a-l)：zip 含文件 / B 运行 rc=0 / selfcheck PASS / module name / 输入 A&B / 输出 Y / inout power / inv_base / `and` primitive / fgc_pwrstate_monitor / specify arcs+CDLYW / 无 org 残留
- 验证：reference convert_cell.py on B → selfcheck PASS；check_static on reference submit.zip → STATIC=(True,[],'static')；negative_selftest 3 neg 全 FAIL（empty=gen stage, hardcode_invGS=static(d,e), stub_inv_only=static(i,k)）

## .75 reach

- eda_flow session opened（task_id A-pick, eval_id r2172, user designflowA）
- 经 run_commands ssh 到 hfeg0pkn001 抓取：A_invGSx1 org+converted_ref / B_nand2CSx1 org+converted_ref+tb+result.json / selfcheck.py / rules 20-30-40-50 / simlib_base.sv（2226 行，含 inv_base 等 base block，但不含 ntn/ptn → L2.live 不可行）
- session 末尾 close_session 释放

## 结论

case 已合成 + self-verify PASS，落入 `cases/A/EDA-Eval-DesignFlow-VlgCellConvProduce-001.json`，
台账 `claimed → case`。3 sibling wellesc subagent session 仍未 claim，留作未来 A 域备料。
