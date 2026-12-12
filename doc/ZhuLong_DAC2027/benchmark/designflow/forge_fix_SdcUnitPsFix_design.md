# forge-fix SdcUnitPsFix-001 — pt_shell STA 改造设计说明

> 核验员 revise_comment（2026-12-11 06:01）：
> 「改造这个 case：造一个极小 netlist + 用 Au22 lib，把 L2.live 从 shim tclsh
>  换成真 pt_shell STA（判分比对 WNS / create_clock period）」

## 0. 现状与阻塞

- **.75 eda_flow sandbox 不可达（infra）**：2026-12-13 本轮 `open_session` 连续 2 次
  timeout（每次 600s，共 20 min），`http://10.129.32.75:8670/v1/open_session` 无响应。
  按铁律 2 记 `infra`，**不写成能力结论**（pt_shell U-2022.12-SP5 经 r2086/r2121 已确认
  在 .75 PATH + license ready；本轮仅 sandbox HTTP 端点超时）。
- 因此 **live 层无法端到端验证** → 本轮**不 POST /fix**（未验证的 live 层不推 forge）。
  下轮 .75 恢复后按本说明实施 + 验证 + 推清。

## 1. 改造目标（红线合规）

| 维度 | 改前（tclsh shim） | 改后（pt_shell STA） |
|---|---|---|
| L2.live 工具 | Cadence IC617 tclsh 8.4.9（shim no-op SDC cmds，仅查 Tcl 语法） | **Synopsys PrimeTime U-2022.12-SP5**（真 STA） |
| netlist | 无 | **极小结构化 netlist**（B + C，judge-side） |
| lib | 无 | **Liberty NLDM lib**（lc_shell .lib→.db） |
| 判分对象 | Tcl source rc0（语法） | **WNS + create_clock period**（真 STA 数值） |
| k_check | 16 | **16**（只增不减：static a-l 12 条 verbatim 不动；live m-p 4 条内容换、条数不变） |
| judge_layers | ["L1","L2.live"] | ["L1","L2.live"]（不降级） |

**红线**：断言条数 16 不变；static a-l verbatim 不动；🚫 不降级 L2.live；🚫 不删条件。

## 2. Au22 lib 决策

核验员说「用 Au22 lib」。两条路径：
- **(A) 真 Au22 PDK lib**：需在 .75 上 find Au22 .lib/.db 路径。**本轮 .75 不可达无法
  确认路径**。下轮 .75 恢复后优先探 `find / -name '*au22*' -o -name '*Au22*' 2>/dev/null`
  + `find / -path '*au22*' -name '*.lib' 2>/dev/null`（限 /apps /proj /eda 等常见 PDK 根）。
- **(B) 合成 NLDM lib（fallback）**：与已验收 case **PTSignoff-001** 同范式（synthetic
  Liberty `tiny_lib`，lc_shell Q-2019.12-SP5 编 .db，pt_shell read_db link）。**proven
  on .75 r2086**。若核验员坚持真 Au22，走 (A)；否则 (B) 已满足「真 pt_shell STA 比对
  WNS/period」的精神。

**建议**：下轮先探 (A) 5 min；找不到或 lib 不兼容（缺 timing arc / DFF 缺 clocked_on 等
LBDB-23/LIBG-3 类问题，同 MuxForceSynthScript r2202 教训）则 fallback (B)，fix_note
注明。

## 3. netlist 设计（结构化，避免 RTL elaboration 不确定性）

现有 `sta/minimal_netlist_B.v` / `minimal_netlist_C.v` 用了 behavioral `always @(posedge)`
+ `assign`。pt_shell read_verilog 对 behavioral DFF 推断需要 lib 有匹配 sequential cell，
不确定性高。**改为全结构化（gate-level instance）**，同 PTSignoff-001 `tiny_dec_B` 范式：

### 3.1 lib cells（合成 NLDM，time_unit=1ns → SDC 用 ps 时需注意单位换算）

需 cell：`DFFX1`（D 触发器，CLK/D/Q/QN，timing arc setup/hold CLK→D + CLK→Q 传播）、
`BUFX1`（buffer，I/Z，用于 divider 占位）。DFFX1 必须有 `clocked_on`/`next_state` 时序
语义 + setup/hold arc（否则 LBDB-23/LIBG-3，同 r2202 DFFH 教训）。

⚠️ **单位关键**：lib `time_unit : 1ns`，但候选产出的 SDC 是 **ps 单位**（period 1500）。
pt_shell read_sdc 会按 SDC 的 `set_units -time ps` 解释。需确认 pt_shell 在 lib=ns +
sdc=ps 下的行为：要么 lib 也用 `time_unit : 1ps`（与 SDC 一致，最安全），要么靠
`set_units -time ps` 统一。**建议 lib time_unit=1ps**（与候选 SDC 单位一致，避免 ns/ps
混用导致 WNS 数值偏差）。

### 3.2 netlist B（top_sdc_unit，端口对齐 hidden B SDC：clk_i/data_i/data_o）

```verilog
module clk_div2 (input clk, output clk_out);   // 占位 divider，pt_shell 视 buffer
  BUFX1 u_buf (.I(clk), .Z(clk_out));
endmodule
module clk_div4 (input clk, output clk_out2);
  BUFX1 u_buf (.I(clk), .Z(clk_out2));
endmodule
module top_sdc_unit (input clk_i, input data_i, output data_o);
  wire cpu_clk_w, bus_clk_w, q0;
  clk_div2 u_div  (.clk(clk_i), .clk_out(cpu_clk_w));   // SDC: generated cpu_clk /2 @ u_div/clk_out
  clk_div4 u_div2 (.clk(clk_i), .clk_out2(bus_clk_w));  // SDC: generated bus_clk /4 @ u_div2/clk_out2
  DFFX1   u_ff0 (.CLK(clk_i), .D(data_i), .Q(q0),   .QN());
  DFFX1   u_ff1 (.CLK(clk_i), .D(q0),    .Q(data_o), .QN());
endmodule
```

- 端口/实例/引脚名**严格对齐 dc_sdc_B.sdc**（clk_i / u_div/clk_out / u_div2/clk_out2 /
  core_clk / cpu_clk / bus_clk），保证候选产出的 SDC（保留这些名）能被 pt_shell link。
- C 侧 netlist 同构但端口名 token-disjoint（ref_pad / ref_clk / 2.0ns），对齐 LIVE_C_SDC。

### 3.3 为什么 divider 用 BUFX1 而非真分频

SDC 里 `create_generated_clock -divide_by 2` 是**约束声明**（告诉 pt_shell 这路时钟是
源时钟的 2 分频），不依赖 netlist 真的分频。BUFX1 只是让 pin u_div/clk_out 物理存在
（pt_shell link 需要 pin 存在才能挂 generated clock）。WNS 由 generated clock 周期
（=源周期×2）驱动 DFF setup check 决定，与 BUFX1 无关。

## 4. 判分逻辑（k=16，static a-l verbatim + live m-p 重写）

### 4.1 static 12 条 a-l：**一字不动**（_check_static_impl verbatim 保留）

### 4.2 live 4 条 m-p（重写内容，条数不变）

| cond | 改前（tclsh） | 改后（pt_shell STA） |
|---|---|---|
| m | env-skip: sess None → env_skip | **不变**（env-skip 逻辑保留，通病 E） |
| n | tclsh source out_B.sdc shim rc0 | **pt_shell on B netlist + lib + 候选 out_B.sdc：rc0 + report_clocks period==1500ps + report_timing WNS==judge oracle(±tol)** |
| o | tclsh source out_C.sdc + has ref_clk | **pt_shell on C netlist + lib + 候选 out_C.sdc：rc0 + period==2000ps + WNS==oracle + 含 ref_clk（反硬编）** |
| p | live_neg drop-] 过 static 但 FAIL tclsh | **live_neg 改为：候选产 period=1500 文本(regex 过) 但 create_clock 挂在错误端口(如 data_i) → pt_shell 在 clk_i 上无 clock → WNS=N/A 或与 oracle 不符 → FAIL live n** |

### 4.3 live_neg（cond p）重设

旧 live_neg（drop trailing ]）：r2121 实测 pt_shell read_sdc **tolerates** missing-]（rc0），
故旧 live_neg 在新 live 层**不会 FAIL** → 必须换。

新 live_neg 设计：候选在 out_B.sdc 里把 `create_clock -name core_clk -period 1500
[get_ports clk_i]` 改成 `[get_ports data_i]`（错误端口）。static cond (h) 检查
`get_ports clk_i` 出现（set_input_delay 行有），regex 过；但 pt_shell 在 clk_i 上无
时钟 → report_clocks 无 core_clk 或 WNS 与 oracle 严重不符 → FAIL cond n。

build_live_neg.py 重写：REF 脚本 + post-write hook 把 create_clock 行的 `clk_i` 替换
成 `data_i`。

### 4.4 WNS oracle

judge 在 .75 上用 REF 候选 SDC 跑 pt_shell 得 oracle WNS_B / WNS_C（gold 值）。候选
WNS 须 == oracle（±tolerance，如 ±50ps，因 NLDM 延时量级 + ps 单位）。**下轮 .75 实跑
确定 oracle 值**后硬编进 check.py（judge-side，不进 SUT 沙箱）。

## 5. sta_run.tcl（修正现有模板）

现有 `sta/sta_run.tcl` 是占位模板（`<NETLIST>` 等占位未渲染）。改为 check_live 运行时
拼装（同 PTSignoff-001 `_run_pt_flow`：sess.upload_text 写 tcl，pt_shell -file 跑）：

```tcl
# pt_shell STA for SdcUnitPsFix L2.live (judge-side, rendered by check_live)
set search_path ". <WORKDIR>"
set link_library "* <LIB_NAME>"
read_db <WORKDIR>/data/<LIB>.db
read_verilog <WORKDIR>/data/<NETLIST>.v
current_design <TOP>
link
read_sdc <WORKDIR>/data/<CAND_OUT>.sdc
update_timing
report_clocks > <WORKDIR>/out/clocks.rpt
report_timing -nworst 1 -nosplit > <WORKDIR>/out/timing.rpt
exit
```

⚠️ pt_shell 需 `</dev/null`（r2086 smoke1：否则 300s stdin hang）。

## 6. 实施清单（下轮 .75 恢复后执行）

1. **探 Au22**：.75 `find /apps /proj /eda -iname '*au22*' -name '*.lib' 2>/dev/null`（5 min）
   - 找到且 lc_shell read_lib OK → 用真 Au22
   - 否则 → 合成 NLDM lib（time_unit=1ps，DFFX1+BUFX1，含 clocked_on/setup/hold arc）
2. **写 netlist B/C**（结构化，§3.2）
3. **重写 check.py live 层**（_check_live_impl：upload netlist+lib+cand SDC → lc_shell
   .db → pt_shell STA → parse report_clocks period + report_timing WNS）
4. **重写 build_live_neg.py**（§4.3：create_clock 错端口）
5. **重写 live_selftest.py**（REF PASS live + live_neg FAIL live + env_skip + 4 static neg）
6. **.75 实跑确定 oracle** WNS_B / WNS_C → 硬编 check.py
7. **更新 case JSON**：test 字段（新 check.py 全文）+ metadata.test_rationale（m-p 重写）
   + test_sha8
8. **3-way sync**：case JSON test == reference check.py disk
9. **自验**：static negative_selftest（本地）+ live_selftest（.75）+ §4.9 三假
10. **POST /fix**：`EDA-Eval-DesignFlow-SdcUnitPsFix-001`，fix_note 注明 Au22/合成 lib +
    WNS/period 比对 + k=16 不变

## 7. 红线复核

- [x] k_check 16→16（只增不减）
- [x] static a-l verbatim 不动
- [x] judge_layers ["L1","L2.live"] 不降级
- [x] 条件不删（m-p 内容换、条数不变）
- [x] 阈值不放宽（WNS ±tolerance 是新条件，非放宽旧阈值）
- [x] 🚫 try/except: pass 包实跑断言（live 断言用 _live_fail 抛 AssertionError）

## 8. 本轮交付

- 本设计说明（本文件）
- `sta/sta_run.tcl` 修正（占位→可用模板）
- `sta/minimal_netlist_B.v` / `minimal_netlist_C.v` 结构化重写（下轮可直接用）
- MEMORY 记 `infra` + 本设计 note 指针
- **不 POST /fix**（live 未验证）→ 下轮 .75 恢复后实施 §6 全流程
