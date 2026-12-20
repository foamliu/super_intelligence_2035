# z0did — xrun build triage (env-build-debug skill)

**trace**: 1796034649695_z0did (sijialv@hfeg0pkn004, drvqa 组, 34msgs/19user/15assist/253KB, post-scan fresh from r1869 probe pool on pkn004). agent=lead. mc=100 (verdi/vcs/dc_shell/... keyword 命中).

## 用户意图（原话触发）

sijialv 调 `env-build-debug` skill，给定仿真环境目录 `/rundata/drvqa/V0/simdir/verilog/lhtian/verilog.ddr5.drvqa.1130`（含 `build_file/` + `libs/` + `netlist/`），要求：自动扫描 build_file 下所有子目录的 xrun.log，逐个分析报错根因（编译 xmvlog / elaboration xmelab / 缺库 module / 未跑完等）；当根因是"缺少 libs 中的 module"（CUVMUR: design unit 未定义 unresolved）时，依据报错给出的 cell 名 + 网表中该实例的端口，在现有 libs 与 netlist 中查找"名字类似、端口一致"的候选 module 反馈给用户。

## agent 工具链

1. `get_agent_policy_status` + `list_allowed_files`(/rundata/.../1130) + `read_files`(skill 自带 analyze_xrun.py，被 policy 挡在 readable roots 外)
2. `list_allowed_files` build_file/ + libs/ + netlist/ → 6 build 子目录各含 xrun.log + 9 libs 文件 + netlist/V0_WOWTOP_1C2A_2026Nov30.161017/
3. `editor` 写 analyze_1130.py（先误写 /ai_sandbox/... 被 policy 拒，改 /home/sijialv/）→ `run_approved_command` python-runner 跑：扫 6 个 xrun.log，全 FAIL
4. analyze_1130b.py：dig CUVMUR 实例 + netlist 上下文 + libs 候选
5. analyze_1130c.py：extract 候选 module 完整定义 + cmcheck parse errors
6. analyze_1130d.py：candidate bodies + cmconnect_if.sv UNDIDN 上下文
7. analyze_1130e.py：确认 cm0_ts_IsmSel_* 声明/引用 off-by-one
8. 最终报告（msg 33，4766 字）

## 核心发现

**6 个 build 全 FAIL，两类根因**：

### A 类（5 个 build：noregression{,_cp,_ecs,_noarray,_odtmonen}.x8）
- 阶段 = xmelab（elaborate）
- 根因 = 缺库 module `nor3GSx2_CoM`（CUVMUR x1792，全库无定义）
- 网表唯一 1 处：netlist line 655813, inst `I144`, 端口 `.Y .vbn .vbp .vcc .vss .A .B .C` → 端口集 {Y,A,B,C,vcc,vss,vbn,vbp}（3 输入 NOR + 电源）
- 候选（name 相似 + port 一致）：
  - `nor3GSx2` (simlib_stdcells_ac.sv): 端口完全一致 + 尺寸 x2 一致 → **最强**（唯一差：缺 _CoM 后缀）
  - `nor3GSx1_CoM` (simlib_drvqa_stdcells.sv): 端口一致，尺寸 x1（小一档）
  - `nor3GS_CoM` (simlib_drvqa_stdcells.sv): 端口不符（vbulkn/vbulkp vs vbn/vbp）→ 不推荐
- 结论：库侧缺 x2 尺寸的 _CoM 变体（library gap），非网表误请求

### B 类（1 个 build：noregression_cmcheck.x8）
- 阶段 = xmvlog（编译），未进 xmelab
- 根因 = 源文件 `proj_monitor/cmconnect_if.sv` 引用未声明标识符（UNDIDN x7）
- 7 个未声明标识符：`cm0_ts_IsmSel_0_64` (line 126624), `_1_64` (126689), `_2_64` (126754), `_3_64` (126819), `_4_64` (126884), `_5_64` (126949), `_6_129` (127079)
- 根因定位：这些信号被 `CMCONNECT_GET(...)` 宏引用（126624~127079 未注释），但上方 `CMCONNECT_SIG(...)` 登记条目被 `//` 注释掉了 → undeclared identifier
- 9 条 LIBNOU 全是 WARNING（良性，非根因）

## 可复用意图（造题口径）

真实 `/rundata/drvqa` 生产路径不可达 + 真实 netlist（655813+ 行）+ 真实 libs（9 文件）无法沙箱逐字复现。但核心意图清晰可复用：**xrun build 失败 triage + 缺库 module 候选匹配**。

抽成可复用 CLI `xrun_build_triage.py <env_root>` → JSON：
- 扫 build_file/*/xrun.log，逐 build 分类（status/stage/error_codes/root_cause_class/missing_modules）
- 按 shared root cause 分组（class-A 缺库 / class-B 解析错误）
- 缺库（CUVMUR）：提取 missing module + netlist 实例（line/inst/ports）+ 扫 libs 找候选（base name 模糊 + port 集合一致 + size 一致 + 排序）
- 解析错误（UNDIDN）：提取未声明标识符 + file/lines

## 自包含 bundle 设计

- A 集（可见）：env_a/ — 5 xmelab build（缺 nor3GSx2_CoM）+ 1 xmvlog build（cmconnect_if.sv UNDIDN）+ libs(nor3GSx2/nor3GSx1_CoM/nor3GS_CoM) + netlist(I144 3-input NOR)
- B 集（隐藏）：env_b/ — 4 xmelab build（缺 nand2GSx2_CoM，2-input NAND）+ 1 xmvlog build（dpconnect_if.sv UNDIDN）+ libs(nand2GSx2/nand2GSx1_CoM/nand2GS_CoM) + netlist(I207 2-input NAND)
- 结构忠实复刻 trace 发现：xrun.log 错误码格式（CUVMUR/UNDIDN/LIBNOU/ELBERR/VLGERR）+ netlist 实例端口 + libs module 定义端口 + 候选 base-name/size/port 三维匹配

## sibling / dup 风险

- SimBundleComplexityAuditProduce-001 (rw3fz): sim 验证脚本 bundle 结构复杂度审计（入口/层/uvs/.vpc），不判 xrun.log 错误 triage
- NetlistExtractFlowAuditProduce-001 (nknc2): netlist 抽取流程审计（vsim_aether/emy2netlist/lib.defs），不判 build 失败
- XrunLogDiagAudit-001 / IrunFinishExitDiagnose-001 / SimFailDiagnoseProduce-001: 单 log 诊断，本 case 是多 build triage + 缺库候选匹配（多维），意图不同
- 低 dup 风险
