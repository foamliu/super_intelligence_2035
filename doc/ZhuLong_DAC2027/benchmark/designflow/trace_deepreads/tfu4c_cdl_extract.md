# Deepread — 1795779523893_tfu4c (CDL extract skill flow)

## 元信息
- session: `1795779523893_tfu4c.messages.json` (88 msgs, 434KB)
- user: taodu @ hfeg0pkn002
- match_count: 151 (domain schematic_netlist; D-pure fresh)
- 选取轮: r2019 (mc≥5 broad scan on .75 summary.tsv, .all_touched_sessions.txt 已 stale → 从 4 shard ledger col1 重建 touched set 10143; fresh_D_real2.tsv 834 候选 272 D-pure; 选 tfu4c)

## 用户真实诉求
> 帮我用 `~/.cline/skills/cdl-extract` 这个 skill 把 `drgqa_cmos_core` 库里 `Array2G_Top` 的 schematic 抽成 CDL 网表。抽完之后要跑 post-pin-add（按 autoAddSchPin 配置补 schematic pin），最后检查 power/bulk 网里有没有 `inh_*` 残留，有就报错。

## 真实工具链（trace 还原）
1. cline 找 skill：先 `/root/.cline`（permission denied），后在 `/home/taodu/.cline/skills/cdl-extract/` 找到（SKILL.md + scripts/{extract_cdl_aether.py, extract_cdl.sh, run_cdl_extract.sh} + references/aether_emy2netlist.md）。
2. `run_cdl_extract.sh` 生成入口 `taodu_cdl_extract_agent.py`，python-runner 以 `(drgqa_cmos_core, Array2G_Top, schematic)` 调 pyAether `emy2netlist` 导出 CDL。
3. 导出结果：`/proj/drgqa/V0/ver/lvs/taodu/drgqa_cmos_core/Array2G_Top/Array2G_Top.cdl`，51811 行 / ~25MB / 1230 个 top port。
4. post-pin-add：按 autoAddSchPin 配置 `/apps/imctf/cad/script/Frontend/autoAddSchPin/drgqa/m392Meg_V.txt` 补 schematic pin。
5. power/bulk `inh_*` 残留检查：结果无 `inh_*` 残留、pin 补齐完成（pass）。

## 平台/依赖
- Aether 平台 pyAether `emy2netlist`（CDL 导出）；生产库 `drgqa_cmos_core` 与 autoAddSchPin 配置在生产路径，SUT 沙箱不可达。
- skill 源在 `/home/taodu/.cline/skills/cdl-extract/`（生产 host，非 .75 沙箱；list_files outside allowed prefixes，run_commands cat 亦 NOT_LOCAL）。

## reframe 决策
真实流程 = skill 工具链驱动 pyAether emy2netlist 导 CDL + post-pin-add + inh_ 检查，依赖生产库与 Aether 平台，不可机器判分。
→ 抽离「CDL 网表结构性后检查」语义核心为 **offline 纯 stdlib Python 工具 `candidate.py`**：读 emy2netlist 风格 CDL + pin-add 配置，输出结构化 JSON 审计报告。

### 与已有 CdlInhPowerDiagProduce-001（7e28p, stdcells_ac/and3CSx3, mc215）的区别
- 7e28p 案例：Virtuoso `si -batch` 抽 CDL 出现 inh_ power，**诊断根因（.simrc/cwd）+ 修复开关**（has_inh/inh_count/inh_samples/root_cause/fix_switches/fix_action/severity/platforms）。
- 本案（tfu4c）：pyAether `emy2netlist` 导出后的**结构性完整性审计**（top_cell/top_ports/subckt/instance_types/power_nets/bulk_nets/inh_residual/pin_add_complete/overall_pass），inh_ 只是众多检查项之一，重心是 pin-add 验证 + 层次/实例清单。
- cell/power rail/bulk rail/端口集合两案全不相交，JSON 契约 key 全不同，断言全不同 → 无重叠。

## 合成产物
- A(可见): cdl_A.cdl（Array2G_Top_A，3 subckt，11 instance，vdd!/vss!/vbulkn!/vbulkp!）+ pinspec_A.txt + task_brief.md
- B(hidden): cdl_B_clean.cdl + cdl_B_dirty.cdl + pinspec_B.txt（SarCmp_B，avdd!/avss!/vbn!/vbp!；dirty 丢 clk pin + inh_avdd!/inh_avss! 残留）
- reference: candidate_gold.py + check.py(14 断言，独立参考解析器) + negative/{print_only,core_deleted,hardcode_a,negative_selftest}.py + build_jsonl.py

## 自验
- gold PASS 14/14；3 negatives 全 FAIL；§4.9(a)(b)(c) 三假全 FAIL；negative_selftest ALL_FAIL_OK；check 返回 True/False 契约合规；byte_sync 三方 sha 同步；build_jsonl D 703→704。
