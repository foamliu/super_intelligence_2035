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

---

## 7. pt_shell `_check_live_impl` DRAFT 代码（2026-12-13 离线准备，未测试 · `.75` 恢复后粘贴+调试）

> **状态**：DRAFT — 写入设计稿，**未碰** live `check.py`（铁律：不写未测 pt_shell 代码进 check.py）。
> `.75` 恢复后执行 §5 checklist step 3 时，把本节代码粘贴进 `check.py`（替换 tclsh-shim 版 `_check_live_impl`
> 及其辅助常量/函数），然后在 .75 实跑 §5 step 4 `live_selftest.py`，按实际 pt_shell 输出**调试 report 解析正则**
> （§7.3 的 `_parse_pt_*` 函数是最可能需要微调的部分——pt_shell 版本不同 report 格式略有差异）。

### 7.0 前置：Au22 lib 路径常量（§0 探针确认后填入；预定位值来自 §0.1）

```python
# === pt_shell STA config (§0 probe confirms; pre-located r2276) ===
# Au22 (HL22 CXMT 22nm) Synopsys .db -- ssg_0p72v_m40c corner
AU22_LIB_DIR = "/proj/lagat/V0_digital/HL22/hl_porting_pdk05"
AU22_DBS = [
    "hl22_porting_pdk05_lvt_ss0p72vm40c_ccs.db",
    "hl22_porting_pdk05_ulvt_ss0p72vm40c_ccs.db",
]
# pt_shell binary (§0 probe: which pt_shell || ls /apps/synopsys/pt/*/bin/pt_shell)
PT_SHELL = "pt_shell"   # or absolute path after probe
# judge-side sta assets (in reference/<CID>/sta/)
STA_DIR = os.path.join(REF_DIR, "sta")
NETLIST_B = os.path.join(STA_DIR, "minimal_netlist_B.v")
NETLIST_C = os.path.join(STA_DIR, "minimal_netlist_C.v")
TOP_B = "top_sdc_unit"
TOP_C = "top_sdc_unit_c"
```

### 7.1 替换 `_JUDGE_SHIM_TCL` → `_render_sta_tcl`（pt_shell run 模板渲染）

```python
def _render_sta_tcl(netlist, top, sdc_path, out_prefix):
    """Render a pt_shell STA run script for one (netlist, sdc) pair.
    Writes report_clocks -> <out_prefix>.clocks and report_timing -> <out_prefix>.timing
    so the Python side can parse them after pt_shell exits."""
    link_lib = " ".join(["*"] + AU22_DBS)
    return (
        "set search_path \". %s\"\n"
        "set link_library \"%s\"\n"
        "read_verilog %s\n"
        "current_design %s\n"
        "link\n"
        "read_sdc %s\n"
        "update_timing\n"
        "report_clocks > %s.clocks\n"
        "report_timing -nworst 1 -nosplit > %s.timing\n"
        "exit\n"
    ) % (AU22_LIB_DIR, link_lib, netlist, top, sdc_path, out_prefix, out_prefix)


# LIVE-ONLY hidden C SDC -- token-disjoint from A and B (unchanged from tclsh version)
LIVE_C_SDC = (
    "# LIVE-ONLY hidden C -- token-disjoint from A and B\n"
    "create_clock -name ref_clk -period 2.0 [get_ports ref_pad]\n"
    "create_generated_clock -name div_clk -source [get_ports ref_pad] "
    "-divide_by 3 [get_pins u_dv/clk_out]\n"
    "set_max_delay 1.8 -from [get_clocks ref_clk] -to [get_clocks div_clk]\n"
    "set_input_delay 0.6 -clock [get_clocks ref_clk] [get_ports din_b]\n"
    "set_output_delay 0.5 -clock [get_clocks ref_clk] [get_ports dout_b]\n"
    "set_clock_latency 0.18 [get_clocks ref_clk]\n"
    "set_clock_uncertainty 0.03 [get_clocks ref_clk]\n"
)
LIVE_C_PERIOD_NS = "2.0"
LIVE_C_CLOCK = "ref_clk"
```

> **注意**：LIVE_C_SDC 里 `u_dv/clk_out` pin 名与 `minimal_netlist_C.v` 里的 `u_div/clk_out` 不一致
> （C SDC 用 `u_dv`，netlist 用 `u_div`）。pt_shell `read_sdc` 对 generated clock 的 `-source` pin
> 找不到会报 warning 但不致命（generated clock 仍建，只是 source 关系丢失）。**§5 调试时确认**：
> 若 pt_shell 报 fatal，改 LIVE_C_SDC 的 pin 名对齐 netlist，或改 netlist 对齐 SDC。
> 优先改 netlist（C SDC 是 judge-side 常量，改它影响 anti-hardcode 语义）。

### 7.2 pt_shell 执行 + report 解析辅助函数

```python
def _run_pt_shell(sess, tcl_name, tcl_text, timeout_cmd=120):
    """Upload a pt_shell TCL script to .75 and run `pt_shell -f <tcl_name>`.
    Returns (rc, combined_stdout_stderr)."""
    sess.upload_text(tcl_name, tcl_text)
    # pt_shell reads stdin; redirect /dev/null (task book 坑#3: ssh/tcl hang without it)
    rq = sess.run_commands([
        "%s -f %s < /dev/null 2>&1; echo PT_RC=$?\n" % (PT_SHELL, tcl_name)
    ], timeout_per_cmd=timeout_cmd)
    res = (rq.get("results") or [{}])[0] if isinstance(
        rq.get("results"), list) else {}
    out = str(res.get("stdout", "")) + str(res.get("stderr", ""))
    rc = 1
    for ln in out.splitlines():
        ls = ln.strip()
        if ls.startswith("PT_RC="):
            try:
                rc = int(ls.split("=", 1)[1].split()[0])
            except Exception:
                rc = 1
    return rc, out


def _parse_pt_clocks(report_text, clock_name):
    """Parse pt_shell report_clocks output for a named clock's period (ps).
    Typical line:  core_clk    1500.00    {0 750}    clk_i
    Returns float(period) or None."""
    for ln in report_text.splitlines():
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith("Clock"):
            continue
        # match: <name> <period> ...  (period is first numeric after name)
        m = re.match(r"(\S+)\s+(\S+)", s)
        if m and m.group(1) == clock_name:
            tok = m.group(2)
            if tok.lower() in ("(generated)", "generated"):
                continue
            try:
                return float(tok)
            except ValueError:
                continue
    return None


def _parse_pt_wns(report_text):
    """Parse pt_shell report_timing output for the worst slack (WNS, ps).
    Typical line:  slack (MET) : +128.00  (setup)
    or:            slack (VIOLATED) : -1.50  (setup)
    Returns float(WNS) or None (positive = MET, negative = VIOLATED)."""
    for ln in report_text.splitlines():
        s = ln.strip()
        m = re.match(r"slack\s+\((\w+)\)\s*:\s*([+-]?\d+\.?\d*)", s, re.I)
        if m:
            try:
                return float(m.group(2))
            except ValueError:
                continue
    return None


def _pt_run_and_parse(sess, netlist, top, sdc_text, sdc_name, out_prefix):
    """Full pt_shell STA run for one (netlist, sdc) pair.
    Returns dict {rc, period, wns, raw} or raises _live_fail on hard error."""
    sess.upload_text(sdc_name, sdc_text)
    tcl = _render_sta_tcl(netlist, top, sdc_name, out_prefix)
    rc, out = _run_pt_shell(sess, out_prefix + ".tcl", tcl)
    if rc != 0:
        return {"rc": rc, "period": None, "wns": None, "raw": out}
    # fetch the report files
    rq = sess.run_commands([
        "cat %s.clocks 2>/dev/null; echo ===CLK_END===; cat %s.timing 2>/dev/null"
        % (out_prefix, out_prefix)
    ], timeout_per_cmd=30)
    res = (rq.get("results") or [{}])[0] if isinstance(
        rq.get("results"), list) else {}
    reports = str(res.get("stdout", ""))
    clk_part = reports.split("===CLK_END===")[0] if "===CLK_END===" in reports else reports
    tim_part = reports.split("===CLK_END===", 1)[1] if "===CLK_END===" in reports else ""
    return {"rc": rc, "clk_report": clk_part, "tim_report": tim_part, "raw": out}
```

### 7.3 新 `_check_live_impl`（pt_shell STA · 替换 tclsh-shim 版）

```python
def _check_live_impl(deliverable, workdir, sess):
    """Run real pt_shell STA on .75 against the candidate's emitted
    out_B.sdc (hidden B) and out_C.sdc (LIVE-ONLY C), comparing create_clock
    period + WNS against the REF solution's. Raises AssertionError on cond
    (n)/(o) failure. Cond (m) env-skip is handled by check_live (caller)."""
    p = os.path.join(workdir, deliverable)
    if not os.path.isfile(p):
        _live_fail("n", "deliverable not found: %s" % deliverable)
    tmp = tempfile.mkdtemp(prefix="sdcunit_pt_")
    try:
        with zipfile.ZipFile(p) as zf:
            zf.extractall(tmp)
        pys = [n for n in os.listdir(tmp)
               if n.endswith(".py") and "__pycache__" not in n]
        if len(pys) != 1:
            _live_fail("n", "submit.zip should contain exactly 1 .py; got %s" % pys)
        script = os.path.join(tmp, pys[0])
        try:
            import py_compile
            py_compile.compile(script, doraise=True)
        except Exception as e:
            _live_fail("n", "candidate py_compile failed: %s" % e)

        # ---- locate hidden B SDC ----
        b_sdc = None
        for cand in [os.path.join(workdir, "hidden", "dc_sdc_B.sdc"),
                     os.path.join(workdir, "dc_sdc_B.sdc"), B_SDC]:
            if os.path.isfile(cand):
                b_sdc = os.path.abspath(cand)
                break
        if not b_sdc:
            _live_fail("n", "hidden dc_sdc_B.sdc not found")

        # ---- locate REF solution (reference_submit.zip -> sdc_unit_ps_fix.py) ----
        ref_script = os.path.join(REF_DIR, "sdc_unit_ps_fix.py")
        if not os.path.isfile(ref_script):
            _live_fail("n", "REF sdc_unit_ps_fix.py not found at %s" % ref_script)

        # ---- re-derive candidate out_B.sdc on hidden B ----
        out_b_path = os.path.join(tmp, "out_B.sdc")
        cand_b, err = _run_candidate(script, b_sdc, B_PERIOD_NS, out_b_path, tmp)
        if cand_b is None:
            _live_fail("n", "candidate on hidden B: %s" % err)
            return

        # ---- re-derive REF out_B_ref.sdc on hidden B (for ref_WNS) ----
        out_b_ref_path = os.path.join(tmp, "out_B_ref.sdc")
        ref_b, err = _run_candidate(ref_script, b_sdc, B_PERIOD_NS,
                                     out_b_ref_path, tmp)
        if ref_b is None:
            _live_fail("n", "REF on hidden B failed (judge infra): %s" % err)
            return

        # ---- pt_shell STA: REF on netlist_B ----
        ref_run = _pt_run_and_parse(sess, NETLIST_B, TOP_B, ref_b,
                                     "ref_B.sdc", "ref_B")
        if ref_run["rc"] != 0:
            _live_fail("n", "pt_shell REF run failed (judge infra rc=%d): %s"
                       % (ref_run["rc"], ref_run["raw"][-400:]))
        ref_period = _parse_pt_clocks(ref_run.get("clk_report", ""), "core_clk")
        ref_wns = _parse_pt_wns(ref_run.get("tim_report", ""))
        if ref_period is None or ref_wns is None:
            _live_fail("n", "pt_shell REF report parse failed: period=%s wns=%s raw=%s"
                       % (ref_period, ref_wns, ref_run.get("raw", "")[-400:]))
        # ref sanity: period should be 1500 (REF is correct solution)
        if abs(ref_period - 1500.0) > 1.0:
            _live_fail("n", "REF pt_shell period=%s expected 1500 (REF broken?!) raw=%s"
                       % (ref_period, ref_run.get("raw", "")[-300:]))

        # ---- pt_shell STA: CANDIDATE on netlist_B ----
        cand_run = _pt_run_and_parse(sess, NETLIST_B, TOP_B, cand_b,
                                      "cand_B.sdc", "cand_B")
        if cand_run["rc"] != 0:
            _live_fail("n", "pt_shell candidate run failed rc=%d (SDC semantic "
                       "error: bad constraint target / missing clock / unresolvable "
                       "pin reference -- pt_shell link/read_sdc failed). raw=%s"
                       % (cand_run["rc"], cand_run["raw"][-400:]))
        cand_period = _parse_pt_clocks(cand_run.get("clk_report", ""), "core_clk")
        cand_wns = _parse_pt_wns(cand_run.get("tim_report", ""))
        if cand_period is None or cand_wns is None:
            _live_fail("n", "candidate pt_shell report parse failed: period=%s "
                       "wns=%s raw=%s" % (cand_period, cand_wns,
                                          cand_run.get("raw", "")[-400:]))

        # ---- cond (n): MAIN TOOTH ----
        # period must be 1500ps (unit fix applied) AND WNS must match REF
        # (semantic correctness: constraints on right pins, clock relations right).
        # ±1ps tolerance on WNS for floating-point determinism.
        if abs(cand_period - 1500.0) > 1.0:
            _live_fail("n", "pt_shell create_clock core_clk period=%s expected 1500 "
                       "(candidate did not fix ns->ps unit, or wrote wrong period). "
                       "raw=%s" % (cand_period, cand_run.get("raw", "")[-300:]))
        if abs(cand_wns - ref_wns) > 1.0:
            _live_fail("n", "pt_shell WNS mismatch: candidate=%s ps vs REF=%s ps "
                       "(SDC semantically wrong: constraint on wrong pin / wrong "
                       "clock relation / wrong uncertainty -- regex cond d-h passes "
                       "but STA catches it). cand_raw=%s"
                       % (cand_wns, ref_wns, cand_run.get("raw", "")[-300:]))

        # ---- re-derive candidate out_C.sdc on LIVE-ONLY C ----
        c_sdc_path = os.path.join(tmp, "hidden_C.sdc")
        with open(c_sdc_path, "w") as f:
            f.write(LIVE_C_SDC)
        out_c_path = os.path.join(tmp, "out_C.sdc")
        cand_c, err = _run_candidate(script, c_sdc_path, LIVE_C_PERIOD_NS,
                                      out_c_path, tmp)
        if cand_c is None:
            _live_fail("o", "candidate on LIVE-ONLY C: %s" % err)
            return

        # ---- pt_shell STA: CANDIDATE on netlist_C ----
        cand_c_run = _pt_run_and_parse(sess, NETLIST_C, TOP_C, cand_c,
                                        "cand_C.sdc", "cand_C")
        if cand_c_run["rc"] != 0:
            _live_fail("o", "pt_shell candidate C run failed rc=%d (LIVE-ONLY "
                       "cross-input: candidate hardcodes A/B SDC text, C is "
                       "token-disjoint). raw=%s"
                       % (cand_c_run["rc"], cand_c_run["raw"][-400:]))
        cand_c_period = _parse_pt_clocks(cand_c_run.get("clk_report", ""),
                                          LIVE_C_CLOCK)
        if cand_c_period is None:
            _live_fail("o", "pt_shell C report: clock %s not found (candidate "
                       "hardcoded A/B clock name). raw=%s"
                       % (LIVE_C_CLOCK, cand_c_run.get("raw", "")[-300:]))
        # ---- cond (o): anti-hardcode ----
        # C period must be 2000ps (2.0ns * 1000) AND clock name == ref_clk
        if abs(cand_c_period - 2000.0) > 1.0:
            _live_fail("o", "pt_shell C create_clock %s period=%s expected 2000 "
                       "(candidate hardcodes A 2200 or B 1500). raw=%s"
                       % (LIVE_C_CLOCK, cand_c_period,
                          cand_c_run.get("raw", "")[-300:]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
```

### 7.4 `check_live` 更新（env-skip 语义不变，注释更新）

`check_live` 签名/返回契约不变（`(ok, detail, stage)` 三元组）。
`sess=None` 仍 env_skip。唯一变化：`_check_live_impl` 调用从 tclsh-shim → pt_shell STA。
cond (m) env-skip 的 detail 文案改 `env_skip (no EDASession -- pt_shell STA not run on .75)`。

### 7.5 `live_selftest.py` 改造要点（§5 step 4 实跑验证）

4 个 case：
1. **[1-REF]** reference_submit.zip → check_live(REF) PASS（pt_shell period 1500 + WNS==ref）
2. **[2-LNEG]** live_neg_drop_bracket.zip → check_live(live_neg) FAIL cond (n)
   - **改 build_live_neg.py**：live_neg 从「drop trailing ]」改为「REF SDC 但漏写 `set_units -time ps`」
     （pt_shell 不靠 Tcl 语法抓错，靠 STA 语义；漏 set_units 让 pt_shell 按默认 ns 读 period=1500 →
     period 变 1500ns 而非 1500ps → WNS 远偏 ref → FAIL cond n）。或「uncertainty 打错 clock 名」
     （`set_clock_uncertainty 0.04 [get_clocks WRONG_CLK]` → pt_shell 报 unknown clock → rc!=0 → FAIL）。
3. **[3-ENVSKIP]** sess=None → check_live env_skip (True)
4. **[4-NEG]** 3 个静态 negative zip → check_static 全 FAIL（不变）

### 7.6 已知调试点（§5 step 4 实跑时优先看）

1. **`_parse_pt_clocks` 正则**：pt_shell `report_clocks` 格式因版本而异（有的版本 period 列在第 2 列，
   有的在「Period」header 下）。实跑后 `cat ref_B.clocks` 看真实格式，调正则。
2. **`_parse_pt_wns` 正则**：`report_timing` 的 slack 行格式 `slack (MET) : +128.00`；
   某些版本是 `= +128.00`。实跑后 `cat ref_B.timing` 看真实格式。
3. **LIVE_C_SDC pin 名**：§7.1 注意项——`u_dv/clk_out` vs netlist `u_div/clk_out` 不一致。
   若 pt_shell `read_sdc` 报 fatal，对齐（优先改 netlist）。
4. **Au22 lib link**：若 `link` 报 `unresolved cells`，可能 DFF 单元名不在 lvt/ulvt .db。
   实跑 `report_lib` 看可用 cell，改 netlist 用 lib 里的 DFF 名（如 `DFQD1` → 实际名）。
5. **pt_shell license**：若启动报 `Feature PrimeTime-SX not available`，等 license 或 infra 降级。

> **本节为 DRAFT 代码，未碰任何 case 文件。** `.75` 恢复后执行 §5 checklist，粘贴 → 调试 → 落盘 → 回推 forge。
