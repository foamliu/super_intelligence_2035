# deepread: 1796275598266_qwnph — StarRC SPF 2.5D vs R3D cap diff analysis

- **trace**: `1796275598266_qwnph` · user `xxchen` · host `hfeg0plg09` · mc=611 · 2296 msgs / 6.4MB
- **domain**: physical_verify (StarRC PEX / parasitic extraction analysis)
- **model**: deepseek-v41-flash-eda (cxmt-deepseek-flash-eda)
- **cwd**: `/home/xxchen/workspace/small_tool/spf_Analysis`
- **claimed**: r2061 C ledger (2026-12-04). session >2MB/>600msgs → **DEBT, deliver next round**.

## 用户原始意图（3 段递进任务，同 session）

1. **[msg 0–225] 主任务**：「帮我分析下SPF的几个结果，为什么R3D模式下BL_float 和 BL_toWL的total电容会不同」
   - 两个 StarRC runDir：`/home/pdk/xxchen/GDS/LPE/pin_diff_cap/V2_drvqa/test_pin_float_diff`（2.5D）与 `.../test_pin_float_diff_R3D`（R3D）
   - 两者的 GDS / LVS / QUERY 数据完全一样，只有 `star_cmd` 不同
   - 附带：分析 GDS 测试 pattern 能否证明「带 pin vs 不带 pin」line 电容不同；若不充分，建议 QA pattern 怎么画
2. **[msg 226–287]**：找 StarRC 安装目录 `/apps/synopsys/starrc/` 下的 PDF 手册 → 结论：安装目录无 PDF（只有 man 消息码页 catn，EX 335/GRD 409/RLC 1/SX 2282）
3. **[msg 288–345+]**：用 askEDA skill 查 StarRC 手册 → 知识库命中 `starRC_ug.pdf`（score 0.92~0.99），交叉印证 FS_EXTRACT_NETS 产生**混合网表**（场求解器 net + 模式匹配 net）

## 主任务关键技术事实（判分锚点候选）

### 输入 diff
- 两个 `star_cmd` 逐行 diff 只差 10 行：共同 `3D_IC: NO / EXTRACTION: RC / COUPLE_TO_GROUND: NO / REDUCTION: NO`
- R3D 唯一多了 `FS_EXTRACT_NETS: *` + `FSCOMPARE_*` + `FS_DP_STRING` 一组 Field Solver 选项
- 附带发现：`_R3D_3DIC`（`3D_IC: YES`）SPF 数值与时间戳与 R3D 完全一致 → 3DIC 开关本例没起作用
- R3D `star_cmd` 关键行：`REMOVE_FLOATING_NETS: YES`（第52行）+ `TRANSLATE_FLOATING_AS_FILL: NO`（第96行）

### SPF total 数据（3 net）
| net | 2.5D total | R3D total | 变化 |
|---|---|---|---|
| BL_float | 1.03453e-14 | 1.03193e-14 | −0.25% |
| BL_toWL | 1.03453e-14 | 1.05674e-14 | **+2.15%** |
| WL | 1.03453e-14 | 1.06487e-14 | +2.93% |

- 耦合 Cc(BL_toWL, WL)：7.002842e-15 → 7.798803e-15（+11.4%）
- cc.rep 列序：`pct, coupling, victim, aggressor`（无 total 列）；pct = 73.801% / 73.237%

### 根因（手册 + fs.log 印证）
- `fs.log` 显示 rapid3d 只解了 **3 个 net group**（`Will extract 3 net groups`），求解窗口是浮空边界（无地平面）
- **BL_float 没有 aggressor，不进 3D 求解组** → total 保持 pattern 值，只差 −0.25%（pattern 自电容 vs 3D 自电容）
- **BL_toWL / WL 有 aggressor，进求解组** → total 里的耦合项被 3D 值原地替换：
  - `3.342447e-15 − 7.798803e-15 + 2.768579e-15 = 1.056740e-14`（BL_toWL）
  - `3.342447e-15 − 7.798803e-15 + 2.849929e-15 = 1.064870e-14`（WL）
  - 等于 SPF 文件头 `*|NET` 值，也等于 cc.rep 的 coupling/pct
- **关键旁证**：3 条 net 每个 ground 电容 = 2.5D 值 × 同一常数（BL_toWL ×0.82831，WL ×0.85265，离散度 <1e-6；BL_float ×0.99749）→ ground 侧没逐点重解，常数只是让系数之和与文件头 total 自洽的副作用
- 结论：R3D "total" 不是 3D 结果，是 `pattern total − pattern Cc + 3D Cc` 拼接值，内部不自洽
- askEDA 手册原文确认：`FS_EXTRACT_NETS` 产生**混合网表**（field-solver net + pattern-matching net），印证上述

### GDS pattern 审计（msg 178–225）
- `LPE_test_pin.gds`（2KB）：4 个 `BOUNDARY 160/10`(M0A_CORE) + 3 个 `TEXT 160/251`(M0A_pin)，LVS 出 3 port / 3 net
- **结论：不能证明 pin vs no-pin 电容不同**，5 条理由：
  1. 没有对照组（3 条 net 每条都带 1 pin，没有「同线不画 pin」版本；pin 是 TEXT 不加面积）
  2. 三条线几何本来就不同（BL_float x 0~0.67，另两条 x 0~0.51；y 也不同）
  3. 耦合项淹没（BL_toWL 与 WL 只隔 0.30um，Cc 占 total 68%/74%，pin 效应通常 <1%）
  4. pin 位置无效（GDS anchor BL_toWL(0,5100)/WL(0,5100) 完全重合，且都不落在线上；Calibre 就近映射 ports_cells 6700/6700、5100/976100、5100/979100）
  5. GDS 与提取结果对不上（4 polygon 完全相同 bow-tie 点表，却提成 3 条不同 L 的线；LVS 不做 netlist 比较，source.spi 为空）

### 建议 QA pattern（msg 225）
- 一个 cell 内两列镜像复制：左列全带 pin、右列同几何不画 pin，逐对同尺寸
- 线宽用工艺最小线宽（不要 4nm 退化值），长度做 10/40/100um 三档外推端部 fringing
- 加隔离组（邻居 ≥20×spacing）让 total = 自电容
- 再加间距 1×/2×/4× 耦合组（必须在隔离组确认 pin 效应可忽略后再做）
- 同一条线测 0/1(端点)/2(两端)/1(中点) pin 四种（预期 0pin 与 1pin 的 C 相同）
- pin anchor 必须落在多边形内、距端点 ≥1×线宽；跑 `REMOVE_FLOATING_NETS` YES/NO 两版
- 汇总 CSV 必须分别记 Cg_sum 与 C_total，只比 `*|NET` total 会重复踩本次坑

## assistant 产物（msg 21–225）
- `temp_pinana/parse_spf.py` — SPF 解析器（正则提取 `*|NET` total / 耦合 / ground；曾踩 PF 前缀单位系数 bug，msg 343 修正）
- `temp_pinana/diff_cmd.py` — 两个 star_cmd 逐行 diff
- `temp_pinana/probe_gds.py` / `read_gds*.py` / `dump_gds.py` — GDS 解码（4 boundary + 3 text）
- `temp_pinana/verify_pattern*.py` — GDS/pattern 审计（polygon/pin/anchor/net 数）
- `temp_pinana/verify_manual_claim.py` — 手册结论交叉验证（cc.rep 列序修正后）
- `temp_pinana/selftest.py` — 0 FAIL（star_cmd diff / 四个 total / Cc / 逐节点比值 / 3DIC 同值 / fs.log 组数全重算）
- `temp_pinana/gen_report.py` + `check_report.py` — 交互式 HTML 报告 `pin_cap_r3d_report.html`（含真实几何图 + 勾选项），check_report 0 FAIL
- `Learn/starrc_fieldsolver_mixed_window.html` — 知识沉淀（手册原文依据 + 置信度升级）
- `tasks/todo.md` — 过程记录

## 造题方向（next round DEBT 清账）

**case 形态**：physical_verify L1（离线 Python 复刻）—— SPF 2.5D vs R3D 电容差异分析器 + pattern 审计报告。

**交付物**：`submit.zip` 含 `spf_diff.py` + `pattern_audit.py` + `report.md`（或 HTML）。

**附件 (A 公开 / B hidden)**：
- A: `star_cmd_25d.txt` + `star_cmd_r3d.txt` + `spf_25d.spf` + `spf_r3d.spf`（含 BL_float/BL_toWL/WL 三 net）+ `cc.rep` + `LPE_test_pin.gds` + `fs.log`（精简）
- B (hidden): 另一组同结构但不同数值的 SPF（不同 net 名 / 不同 Cc），验证 parser 泛化 + anti-hardcode

**check() ≥8 断言候选**（k 待定 ≥8）：
1. zip 内文件齐全
2. `spf_diff.py` 解析 2.5D SPF 三 net total = 1.03453e-14（容差）
3. 解析 R3D 三 net total = 1.03193e-14 / 1.05674e-14 / 1.06487e-14
4. star_cmd diff 正确识别 FS_EXTRACT_NETS/FSCOMPARE_*/FS_DP_STRING 为唯一差异组（10 行）
5. 耦合 Cc(BL_toWL,WL) 2.5D→R3D = 7.002842e-15→7.798803e-15（+11.4%）
6. ground 缩放常数识别（BL_toWL ×0.82831 / WL ×0.85265 / BL_float ×0.99749，离散度 <1e-6）
7. 根因结论含「FS_EXTRACT_NETS 混合网表 / BL_float 无 aggressor 不进 3D 组 / 耦合项被 3D 值原地替换」
8. GDS pattern 审计：4 boundary 160/10 + 3 text 160/251 → 3 port/3 net
9. pattern 审计结论「不能证明 pin vs no-pin」（含 5 条理由至少 3 条）
10. QA pattern 建议含「镜像对照 / 隔离组 / REMOVE_FLOATING_NETS YES/NO / Cg_sum 与 C_total 分记」
11. hidden-B 上重跑 parser，三 net total 与期望一致（anti-hardcode）
12. §4.9 三假提交（空壳 / print 期望 / 删核心）全 FAIL

**真跑候选**：本 case 是离线 SPF/GDS 文本解析，不需真 StarRC（沙盒无 starrc），属 L1。但 GDS 解码需 gdspy/gdstk 或手写 parser——r1292 先例：pyAether 沙盒缺某些 API；gdspy/gdstk 在沙盒可用性待验（LIVE-NL 已判 gdspy nonlite 47 条 NA）。若 GDS 解码太重，可只给已解码 polygon 点表作附件，把 GDS 解码移出判分范围。

**风险**：
- SPF 数值精度（PF 前缀单位系数，msg 343 踩过）→ check 容差用相对 1e-3
- fixture 需从生产 runDir 抽取精简版（SPF 文件头 + 3 net 段 + cc.rep），不能整包（涉 PDK）
- 1-trace-1-case：本 trace 仅此 1 case，无 sibling

## 备注
- xxchen 是高频用户（r1945 e7rah 也是 xxchen，但那是 DRC pattern web-dev 工具，off-domain parked；本 trace 是真 PEX 分析，C-domain 合格）
- 同 host hfeg0plg09 上 wellesc 的大量 agent_<uuid> session 待后续判断是否 C-domain（verilog/lvs/drc heavy，可能是 D-shard verification 误入 C-filter，需逐个 deepread 确认）
