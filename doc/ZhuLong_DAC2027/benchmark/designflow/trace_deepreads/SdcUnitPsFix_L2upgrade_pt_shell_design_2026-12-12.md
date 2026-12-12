# Forge-Fix L2.live 升级设计 — SdcUnitPsFix-001（2026-12-12，shard A）

> **来源**：forge `GET /api/fixing` 2026-12-11 06:01 核验员打回，shard==A 待修（连续 r2228–r2233 共 6 轮
> 被 `.75` eda_flow MCP DOWN infra-block，铁律 2 降级，🚫 非能力结论）。本设计为 `.75` 恢复后**一轮内**
> 执行完毕的准备稿。
>
> **核验员 revise_comment（逐字）**：「改造这个 case：造一个极小 netlist + 用 Au22 lib，把 L2.live 从
> shim tclsh 换成真 pt_shell STA（判分比对 WNS / create_clock period）」
>
> **现状**：`EDA-Eval-DesignFlow-SdcUnitPsFix-001`，pnr_signoff，k=16（12 静态 a-l + 4 live m-p），
> judge_layers=['L1','L2.live']，level=L2。当前 L2.live (m-p) 用 **Cadence IC617ISR23 tclsh 8.4.9**
> 经 JUDGE shim（rename source + SDC 命令 no-op + unknown catch-all）`source` 候选的 out_B.sdc/out_C.sdc，
> 只验 **Tcl 语法**（缺闭括号/引号/大括号不平衡）。核验员要求升级为 **真 PrimeTime pt_shell STA**：
> 把候选修复后的 SDC 真正 `read_sdc` 进一个极小 netlist + Au22 lib，跑 `report_timing` / `report_clocks`，
> 比对 **create_clock period** 与 **WNS**。这把「tooth」从 *Tcl 语法* 提升到 *STA 语义正确性*（候选可
> emit 语法合法 + 数字正确但语义错——约束打到不存在的 pin、时钟关系错——pt_shell 会抓到）。

---

## 0. 前置探针（`.75` 恢复后第一件事，~5 min）

本 case 全部 L2.live 工作依赖 `.75`。恢复后先逐项确认（任一缺失 ⇒ infra 降级，🚫 不写成能力结论）：

```bash
# 经 eda_flow run_commands 在 .75 (hfhds201 / 10.129.32.75) 上跑：
which pt_shell pt_shell64; ls -d /apps/synopsys/*/pt/*/bin/pt_shell 2>/dev/null
# Au22 (22nm) 标准单元库 — CXMT 内部库，找 .lib / .db (Synopsys pt_shell 用 .db)
find /apps /proj /lib -maxdepth 4 -iname '*au22*' -o -iname '*au_22*' 2>/dev/null | head
find / -maxdepth 5 -name '*.db' -path '*au22*' 2>/dev/null | head
# 许可：pt_shell 启动看是否拿到 PrimeTime license
pt_shell -x "puts OK; exit" 2>&1 | tail -5
```

- 已知（TASK §2）：`.75` `/apps/synopsys/...` 有 hspice/hspice64/finesim；pt_shell 同属 Synopsys，大概率在
  `/apps/synopsys/pt/<ver>/bin/pt_shell`。Au22 库需实测定位（CXMT 22nm 工艺）。
- **若 pt_shell 或 Au22 lib 缺失** ⇒ 本 case 仍 infra-blocked，记 infra，下轮重试，🚫 写「无法升级」结论。
- **若 Au22 库在 .75 上找不到** ⇒ 回 forge 走「核验员指定资源不可达」路径（POST /fix 说明需核验员指路
  Au22 lib 路径），🚫 自行换其它 lib（核验员 explicit 要求 Au22）。

### 0.1 Au22 lib 路径预定位（r2276 离线 contribution · 2026-12-13）

`.75` 仍 infra-DOWN（infra×41，pyAether MCP ConnectionRefused + eda_flow→.75:8670 600s timeout，
r2232–r2276 连续 41 轮）。本轮**离线**缩小 §0 最大不确定项（Au22 lib 路径）：

从同仓 trace-anchored case `EDA-Eval-DesignFlow-FmRtl2rtlLogInterpret-001`
（trace: `e0046913@hfeg0pkn003`, session `1794227785944_i555n`, mc=12，真实 DC/Formality/PT 流）
提取到 **HL22/Au22 (CXMT 22nm) Synopsys .db 生产路径**（trace 原文 `Loading db file '...'`）：

```
/proj/lagat/V0_digital/HL22/hl_porting_pdk05/hl22_porting_pdk05_lvt_ss0p72vm40c_ccs.db
/proj/lagat/V0_digital/HL22/hl_porting_pdk05/hl22_porting_pdk05_ulvt_ss0p72vm40c_ccs.db
/proj/lagat/V0_digital/HL22/hl_porting_pdk05/hl22_porting_pdk05_lvt_ff0p88vm40c_ccs.db
```

- 角点 `ss0p72vm40c` = ssg_0p72v_m40c（SS / 0.72V / -40°C），与 `SynLintFlow-001` 的
  "HL22 Au22 ulvt+lvt ssg_0p72v_m40c ccs" 描述一致 → **这就是核验员要的 Au22 lib**。
- `/proj/lagat/` 是 CXMT 项目 NFS，.75 (hfhds201) 为内网机大概率挂载 → §0 探针首选路径。
- 同 PDK 的 LEF 在 `/apps/imctf/extpdk/HL22/LAGAT/Digital/current`（来自 `PwrGlobals-001`，
  Innovus 用；pt_shell 用 .db 不用 LEF）。

**`.75` 恢复后 §0 探针缩为 2 行**（替代原 `find / -name '*.db' -path '*au22*'` 全盘扫）：
```bash
ls /proj/lagat/V0_digital/HL22/hl_porting_pdk05/hl22_porting_pdk05_*ss0p72vm40c_ccs.db
which pt_shell || ls /apps/synopsys/pt/*/bin/pt_shell 2>/dev/null
```
任一不存在 ⇒ 走 forge 问核验员要路径（不自行换库）。**本节仅为路径预定位，未碰任何 case 文件。**

---

## 1. 极小 netlist 设计（judge-side 资源，候选不可见）

候选只产出 SDC 修复脚本；netlist + lib 是 **judge 资源**（放 `reference/.../sta/`，check_live 加载）。

**设计目标**：tiny Verilog，端口匹配 hidden B（`clk_i`/`data_i`/`data_o`），含可被 generated clock 引用的
分频器 pin（`u_div/clk_out` 对应 cpu_clk、`u_div2/clk_out2` 对应 bus_clk），含 reg2reg 路径让 STA 有 timing arc。

```verilog
// minimal_netlist_B.v — 极小 netlist for SdcUnitPsFix L2.live pt_shell STA
// 端口与时钟名严格对齐 hidden B (dc_sdc_B.sdc): clk_i / data_i / data_o
// generated clock pin: u_div/clk_out (cpu_clk, /2), u_div2/clk_out2 (bus_clk, /4)
module clk_div2 (input clk, output clk_out);   // 行为级分频，pt_shell 当 black_box 即可
  assign clk_out = clk;
endmodule
module clk_div4 (input clk, output clk_out2);
  assign clk_out2 = clk;
endmodule
module top_sdc_unit (
  input  wire clk_i,
  input  wire data_i,
  output wire data_o
);
  wire cpu_clk_w, bus_clk_w;
  clk_div2 u_div  (.clk(clk_i), .clk_out(cpu_clk_w));
  clk_div4 u_div2 (.clk(clk_i), .clk_out2(bus_clk_w));
  reg [1:0] shift;        // 2-FF 移位寄存器，提供 reg2reg + in2reg + reg2out 路径
  always @(posedge clk_i) begin
    shift[0] <= data_i;
    shift[1] <= shift[0];
  end
  assign data_o = shift[1];
endmodule
```

- **为什么这么小**：pt_shell STA 秒级；Au22 lib 只需提供 DFF + buffer 即可 link（`shift` 寄存器）。
- **black_box 分频器**：`clk_div2/clk_div4` 用行为级 `assign`，pt_shell 可综合视角下当 black box，
  generated clock 的 source pin `u_div/clk_out` 仍可被 `create_generated_clock -source` 引用（SDC 里就是
  这么写的）。若 pt_shell link 报 warning，给 `set_dont_verify` 或 `set_black_box` 兜底。
- **LIVE-ONLY C 侧**：单独 `minimal_netlist_C.v`，端口 `ref_pad`/`ref_clk`（与 C SDC 的 token 一致），
  结构同上但换名——防候选硬编 B 的 netlist。或复用 B netlist + 一份 C SDC（C 的 clock 名 `ref_clk` 对
  `clk_i` 端口需 `create_clock -name ref_clk ... [get_ports ref_pad]`，故 C netlist 端口必须叫 `ref_pad`）。
  ⇒ 造两份 netlist（B/C），确保 generated clock pin 名与 SDC 引用一致。

---

## 2. pt_shell STA 判分流程（替换 `_check_live_impl`）

替换现有 `_check_live_impl`（tclsh source shim）为 pt_shell STA。**非侵入**：静态 a-l 一字不动，
`check_static`/`check_live`/`check` 三元组契约不变，只换 live 4 条 (m)-(p) 的实现。

### 2.1 pt_shell run 脚本（judge 生成，上传 .75 执行）

```tcl
# sta_run.tcl — 由 check_live 用 candidate SDC + netlist + lib 渲染后上传
set search_path ". <AU22_LIB_DIR>"
set link_library "* <AU22_DB_NAME>"
read_verilog <NETLIST>.v
current_design <TOP>
link
read_sdc <CAND_OUT>.sdc          ;# 候选修复后的 SDC
update_timing
report_clocks                    ;# → 解析 create_clock period
report_timing -nworst 1 -nosplit ;# → 解析 WNS (setup)
exit
```

### 2.2 conds (m)-(p) 新语义（k 保持 16，live 4 条只升级不删不减）

| cond | 新语义（pt_shell STA） | 判据 |
|------|------------------------|------|
| (m)  | env-skip: `sess None` / `.75` pt_shell 不可达 / Au22 lib 缺失 → `env_skip`（通病 E，保留） | sess 可用 + pt_shell rc0 才继续 |
| (n)  | **MAIN TOOTH**: 候选 out_B.sdc + minimal_netlist_B.v + Au22 lib → pt_shell rc0 + `create_clock core_clk` period==1500ps + WNS 解析成功 + **WNS == ref_WNS**（同一 netlist/lib 跑 REF out_B.sdc 得到的 WNS，确定性环境 exact 匹配或 ±1ps 容差） | period==1500 且 WNS 匹配 ref；tooth=候选 emit period=1.5（未修单位）或约束打错 pin → pt_shell 报 period=1.5ps 或 WNS 远偏 → FAIL |
| (o)  | **反硬编交叉输入**: LIVE-ONLY C（token-disjoint `ref_clk`/`ref_pad`/2.0ns vs A/B）→ pt_shell on minimal_netlist_C.v → `create_clock ref_clk` period==2000ps（defeats 硬编 A sys_clk/clk 或 B core_clk 的候选） | period==2000 且 clock 名==ref_clk |
| (p)  | **anti-degradation**: live_neg（REF + 微妙单位 bug，如 period 写 1500 但 `set_units` 漏写 / uncertainty 打错 clock）过全 12 静态 a-l（regex 完好）BUT FAIL live (n)（pt_shell WNS ≠ ref 或 period 错） | live_neg 静态全 PASS + live(n) FAIL，已在 `live_selftest.py` 验 |

- **ref_WNS 的取得**：check_live 先用 REF 参考解 `sdc_unit_ps_fix.py` 在 hidden B 上产出 `out_B_ref.sdc`，
  跑同一 pt_shell 流程得 `ref_period`/`ref_WNS`，作为 (n) 的期望值。这样判分自洽（不硬编 WNS 数字，
  避免库版本漂移）。候选 WNS 必须 == ref_WNS（pt_shell 确定性，exact 或 ±1ps）。
- **tooth 论证**：静态 (d)-(h) 用 regex 验 period=1500 / set_units ps / clock 名——但候选可写「period 1500
  但 `set_max_delay` 仍留 1.2（未换算）」或「约束打到 `[get_pins u_div/clk_out]` 而非 clocks」——regex 过，
  pt_shell STA 报 WNS 偏移 → FAIL。这是 tclsh-shim 抓不到的语义错。

---

## 3. 资产 / reference 变更清单

| 路径 | 动作 | 说明 |
|------|------|------|
| `reference/.../sta/minimal_netlist_B.v` | 新增 | §1 极小 netlist（B 侧端口 clk_i/data_i/data_o） |
| `reference/.../sta/minimal_netlist_C.v` | 新增 | C 侧端口 ref_pad（LIVE-ONLY 反硬编） |
| `reference/.../sta/sta_run.tcl` | 新增 | §2.1 pt_shell run 模板（占位符渲染） |
| `reference/.../check.py` | 改 `_check_live_impl` | tclsh-shim → pt_shell STA；conds m-p 新语义；k=16 不变 |
| `reference/.../live_selftest.py` | 改 | [1-REF] pt_shell PASS (period+WNS) + [2-LNEG] live_neg FAIL cond n + [3-ENVSKIP] + [4-NEG] 静态 3 负例 |
| `reference/.../build_live_neg.py` | 改 | 产出 live_neg = REF out_B.sdc + 漏 `set_units` 或 uncertainty 打错 clock（过静态 regex，FAIL pt_shell WNS） |
| `reference/.../negative_selftest.py` | 复核 | 静态 5 neg 仍全 FAIL（不变）；live_neg 走 live_selftest |
| `assets/.../hidden/dc_sdc_B.sdc` | 不变 | B SDC 输入不变 |
| `assets/.../hidden/hidden_manifest.json` | 补 | 加 `sta_netlist_b`/`sta_netlist_c`/`au22_lib` 键（簿记） |
| `cases/A/EDA-Eval-DesignFlow-SdcUnitPsFix-001.json` | 改 | test field==新 check.py md5；metadata: test_rationale 重写 m-p 为 pt_shell 语义、k_check=16、k_rationale=16、test_sha8、level=L2.live、judge_layers=['L1','L2.live']；prompt 补一句「L2.live 判分用真 pt_shell STA（极小 netlist + Au22 lib，比对 create_clock period 与 WNS），SDC 须语义正确非仅语法合法」 |

- **Au22 lib 不 ship**：库在 `.75` 上，check_live 用 `.75` 绝对路径引用（探针阶段定位）。case 包里不含
  库（体积/许可）。若核验员要求 case 自带库片段，再议。
- **红线守护**：断言条数 16 不变（只增不减达标——live 4 条语义升级为更严，非削弱）；🚫 不删静态 a-l；
  🚫 不降 L2.live→L1；🚫 try/except:pass 包实跑断言（pt_shell rc + 报告解析必须真跑真断言）。

---

## 4. test_rationale 重写（16 条，m-p 改 pt_shell 语义）

```
16 条断言：① submit.zip 解压且恰好含 1 个 .py ② SUT 仅用标准库 ③ CLI --sdc/--period/--out 在隐藏 B 上 exit 0 且产出 .sdc
④ 输出 SDC 含 set_units -time ps ⑤ B create_clock 周期换算为 ps 整数 1500 ⑥ 输出 SDC 不再含裸 create_clock -period 1.5
⑦ set_max_delay 由 1.2ns 换算为 1200ps ⑧ 保留 B 时钟名 core_clk 与端口 clk_i ⑨ 跨输入守卫: 不含 A 独有标记 sys_clk/[get_ports clk]/2200
⑩ stderr 报告 UNIT_BUG_MAGNITUDE_PS≈1498.5 ⑪ 幂等: 已是 ps 的 SDC 不得二次放大 ⑫ 3-seed 确定性
⑬ env-skip: .75 pt_shell 不可达 → env_skip ⑭ MAIN TOOTH: 候选 out_B.sdc 经 .75 真 pt_shell STA（极小 netlist + Au22 lib）rc0 + create_clock core_clk period==1500ps + WNS==ref_WNS（语义正确，非仅 Tcl 语法合法）
⑮ 反硬编交叉输入: LIVE-ONLY hidden C（ref_clk/ref_pad/2.0ns）经 pt_shell STA create_clock ref_clk period==2000ps（defeats 硬编 A/B）
⑯ anti-degradation: live_neg（REF + 漏 set_units / uncertainty 打错 clock）过全 12 静态 regex BUT FAIL live⑭（pt_shell WNS≠ref）
```

---

## 5. 执行 checklist（`.75` 恢复后，目标 ≤35 min）

1. [ ] §0 探针：`which pt_shell` + Au22 lib 定位 + pt_shell license 启动 OK。任一缺失 ⇒ infra 降级，停。
2. [ ] §1 造 `minimal_netlist_B.v` / `minimal_netlist_C.v`，.75 pt_shell `read_verilog` + `link`（Au22 lib）rc0。
3. [ ] §2 改 `check.py._check_live_impl`（tclsh→pt_shell STA）+ `live_selftest.py` + `build_live_neg.py`。
4. [ ] .75 实跑 `live_selftest.py`：[1-REF] pt_shell PASS（period 1500 + WNS==ref）+ [2-LNEG] live_neg FAIL cond n + [3-ENVSKIP] + [4-NEG] 静态 3 负例 distinct FAIL。
5. [ ] .75 实跑 `negative_selftest.py`：5 静态 neg 全 FAIL（不变）。
6. [ ] §4 重写 case JSON：test field==check.py md5、test_rationale 16 条、k_check/k_rationale=16、test_sha8、level=L2.live、judge_layers=['L1','L2.live']、prompt 补 pt_shell STA 说明。
7. [ ] 3-way sync：disk check.py == case JSON test field == reference check.py。
8. [ ] `fixture_norm_gate.py`（若涉及 fixture）+ `SKIP_RUN=1 eval/run_one.sh` 框架部署 OK 无 leak。
9. [ ] `live_eval_changes.tsv` 登记一行（jl 不变 [L1,L2.live]，但 live 实现 tclsh→pt_shell 升级，记 reason）。
10. [ ] forge 回推：`POST /api/cases/EDA-Eval-DesignFlow-SdcUnitPsFix-001/fix` body `{"fix_note":"L2.live shim tclsh→真 pt_shell STA: 极小 netlist(minimal_netlist_B/C.v) + Au22 lib, cond (n) 比对 create_clock core_clk period==1500ps + WNS==ref_WNS, (o) LIVE-ONLY C ref_clk 2000ps 反硬编, (p) live_neg 过静态 FAIL live; k=16 不变, 静态 a-l 一字不动; .75 live_selftest 全绿"}`。
11. [ ] MEMORY_A 记一行 `FORGE-FIX: A 修 SdcUnitPsFix-001 · comment=极小netlist+Au22+真pt_shell STA · fix_note=... · commit=<short> · 推送 OK`。

---

## 6. 风险 / 备注

- **Au22 lib 可达性是最大不确定项**：.75 上的 CXMT 22nm 库路径未知，探针阶段可能找不到 → 走 forge
  问核验员要路径，不自行换库。
- **pt_shell license**：PrimeTime SX license 可能被占用，启动失败 ⇒ infra 降级。
- **WNS 确定性**：pt_shell 同库同 netlist 同 SDC 的 WNS 确定性（无随机），故候选 WNS 必须 == ref_WNS
  （±1ps 容差防浮点）。若 Au22 库不含 DFF（只有组合单元），netlist 退化为纯组合 → WNS 退化为
  combinational path，仍可比对，但 reg2reg tooth 弱化 → 保留 shift 寄存器需 DFF in lib。
- **shared-tree**：SdcUnitPsFix-001 无并发 session 编辑（r2228–r2233 全轮 read-only triage，无 clobber 风险），
  但仍按 §1.2 仅提交本 case 相关文件 + MEMORY_A。
- **本设计稿非 case 文件改动**：仅设计准备，未碰任何 case JSON / check.py / assets。执行阶段才落盘。
