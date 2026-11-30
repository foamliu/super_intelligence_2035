# Deep-read: 1787658006418_3so9b (wellesc / hfeg0pkn004, mc=329)

**trace_source**: user=wellesc, host=hfeg0pkn004, session_file=1787658006418_3so9b.messages.json, match_count=329, domain=schematic_netlist
**keywords**: netlist:1182; pyaether:83; hspice:68; aether:63; synopsys:19; cellview:18; waveview:10; drc:0
**size**: 1.1MB, 388 msgs
**deepread date**: 2026-11-30 r1795

## 用户真实意图（原话）
> 先ssh 到shds2 密码Cxy@8111226，然后将 /proj/decqa/V0/workdir/wellesc/AutoDebugWithPassRef_V0 此文件夹下所有文件，复制到当前文件夹下。然后根据 AutoDebug.md 内容开始探索开发项目的可行性。
>
> 项目是什么：DRAM fullchip FineSim 仿真后，pincheck 在 compare.rep 报出 read DQ fail。人工 debug 最耗人力的一环是 Fail Case Debug：把 pass/fail 波形在 WaveView 并开、联动 schematic cross-probe、沿 fan-in 找最早分歧点、分析根因（setup/hold、仿真器精度等），再联系电路设计工程师修复。
> Auto Debug 要做的：引入 LLM agent（GLM-5.2），自动化 Fail Case Debug 全流程——从 compare.rep 检出 FAIL → 两阶段回溯（层次下钻定位 + fan-in 找源头gate）→ LLM 根因分析 → 结构化报告（人工 review 门禁后转发设计工程师）。
> MVP 范围：仅 Part1 有Pass参考场景（同 pattern 有 pass PVT corner 可参考）。

## 任务类型
flow-driving / data-prep（为 AutoDebug LLM agent 准备 pass/fail 配对数据集）

## 实际发生的对话流（388 msgs）
1. **环境探测 + 文件复制**：ssh shds2 端口22不通 → 发现 /proj/decqa 是 NFS 但源在 shds2 本地 → 经 hfds2 跳板用 expect+rsync 复制（rsync -aL 解引用符号链接，2802→0 符号链接）
2. **pass/fail 分类 + 配对**：解析每个 finesim.* 目录的 compare.rep，用 `Total Error Count` 判定（0=PASS, >0=FAIL）；按 pattern（去 PVT 后缀）分组；每个 fail pattern 保留 1 fail + 1 pass 参考
   - 初始：311 目录 → PASS=249 / FAIL=56 / NOREP=6
   - 配对后保留 88 目录（58 FAIL + 26 PASS + 4 NOREP）→ 删 223
   - 再删 4 NOREP → 84 目录
3. **波形补拷**：之前 rsync 排除了 *.fsdb；经 hfds2 跳板用 rsync --files-from 精确补拷 84 目录的 fsdb（raw/finesim.fsdb ~1GB/个 + dq_check/finesim.fsdb + TOP.fsdb）
4. **精简到 5 对**：用户要求只保留 3-5 个不同 pattern；选 5 个（B0/B1/B4/B5/B6，覆盖不同 bank + tck 速率 + 不同 FAIL PVT corner），删 74 → 剩 10 目录
5. **netlist 修复**：发现源端 netlist 是 22B stub 占位符（`netlist - [270 bytes]`）；从另一批次 AutoDebugWithPassRef_V0（同 design decqa_top/LP6TOP）拷贝 99MB 真实 hspiceD netlist 到 10 个目录
6. **最终交付**：10 个目录（5 pattern × 1 fail + 1 pass），每个含 netlist(99MB) + raw/finesim.fsdb + dq_check/finesim.fsdb + TOP.fsdb + compare.rep + debugMode 脚本

## compare.rep 判定格式（关键）
- 主格式：`Total Error Count: <N>` → 0=PASS, >0=FAIL
- 备用格式（2 个目录）：`Error Count: <N>` + `Compare Result: Mismatched` → FAIL
- 目录命名：`finesim.<pattern>.x6|x12.<PVT_corner>.X6|X12.tmp.<suffix>`
  - pattern 例：`PerBnk_ActWrPreActRd_4b4g_B0_tck0.313nsRL68WL32TS_12800_RDQSENtENc`
  - PVT corner 例：`SS0.88v-40c` / `FF1.15v130c` / `TT0.88v25c`

## 可合成的 case 雏形（DEBT，下轮合成）
**case 概念**：给定一批 finesim 仿真目录（含 compare.rep），写脚本自动 pass/fail 分类 + pattern 配对 + 输出 curated manifest。
**deliverable**：`submit.zip` 含 `curate_pairs.py` + `manifest.json`
**check 要点（≥8 断言）**：
1. zip 结构齐全
2. compare.rep 解析正确（Total Error Count + 备用 Error Count/Mismatched 格式）
3. pass/fail 分类正确（hidden B 上独立复算）
4. pattern 分组正确（去 PVT 后缀）
5. 每个 fail pattern 最多 1 个 pass
6. 所有 fail 保留（无遗漏）
7. manifest 字段齐全（pattern / status / pvt / dir / error_count）
8. §4.9 三假 FAIL（空壳/print/删核心）
**domain**: schematic_netlist (D shard)
**hidden B**: 不同的 finesim 目录集合（不同 pattern/PVT 组合）

## 注意
- trace 含明文密码 `Cxy@8111226`（shds2/hfds2 wellesc 账号）→ case 里需 mask
- netlist 是真实 99MB hspiceD（decqa_top/LP6TOP design），不可全量进 assets，需截取/造小型样本
- waveform 是 fsdb 二进制，case 应聚焦 compare.rep 解析 + 配对逻辑，不依赖真实 fsdb 读取
