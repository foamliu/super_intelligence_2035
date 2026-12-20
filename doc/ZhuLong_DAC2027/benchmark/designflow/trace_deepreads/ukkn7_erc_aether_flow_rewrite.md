# 深读笔记 · ukkn7 · ERC pipeline virtuoso→aether flow 改写

> ⚠️ **DUPLICATE FINDING (r1977 选料轮)**：台账已 park 本 session 为 `SkillToAether-001`（session t1xjg）的重复——同用户 e0031668、同 ERC_AI_CHECK step3+ SKILL→pyAether 改写任务。台账第二条（2026-11-02 16:44）明确 `parked: duplicate of SkillToAether-001`。**本 trace 不造新 case**。下方计划保留仅作下次遇到同类 trace 时的判重参考。本笔记即本轮交付物（选料轮，无新 case，DEBT=0）。

- **trace_source**: user=`e0031668`, host=`hfeg0plg91`(10.129.8.223), session_file=`1789370647360_ukkn7.messages.json`, match_count=1627, scan=`ssh_eda_search_20261130_041358`
- **domain**: analog_context（ERC 电压节点核查 + 原理图层级网表路径验证；aether schematic/netlist 上下文）
- **keywords**: aether:1496 / virtuoso:1148 / drc:1004 / netlist:811 / analog:195 / cadence:167 / cellview:67 / lib.defs:54
- **session 规模**: 867 msgs / 1.6MB（>600 ⇒ 本轮仅深读，DEBT: 1 deepread 未合成）

## 用户真实意图（按时间轴）

1. **核心任务**（msg 0/77/91/95）：工作目录 `/home/e0031668/work/ERC`；`ERC_AI_CHECK` 代码在 `ERC/codes`；基于 `codes/run_all.sh` 对 `ERC/drcpa/` 数据文件跑完所有 follow；只看 ERC 报错 2.1–2.8（电压节点检查）。
2. **flow 推进**（msg 279）：确认跑到哪一步，virtuoso 为何没调用起来。
3. **关键转折**（msg 669）：用户指出这是 **aether 项目**，应启动 aether 检验而非 virtuoso。
4. **换节点**（msg 783/785）：登陆节点问题，用户换节点后重试。
5. **启动方式**（msg 828）：用户说明通过 `vir` 进入项目选择界面，选定项目/版本后用 `aetherLE`/`aetherSE` 进入 aether。
6. **最终交付要求**（msg 865/866）：**step3 及以后的 flow，现有代码只提供了 virtuoso 环境的 `.il` 脚本，项目是 aether 的，需要改写一套 aether flow。**

## 现有产物（`/home/e0031668/work/ERC/codes/`，已 ssh 确认）

**virtuoso .il 原始脚本**（step3+ flow，待被改写）：
- `get_cell_chains.il` (7283B) — `virtuoso -nograph -replay`；读 `top_refined_verified.csv`，对每条 path 用 `dbOpenCellViewByType` 下钻层级，输出 `.pipeline_tmp/cell_chains.csv` (num,Path,netName,netType,cellChain)
- `find_correct_path.il` (10727B) — 读 `.pipeline_tmp/failed_paths.csv`，按 cellPath 逐层下钻查 net 存在性，输出 `corrected_paths.csv`（"reflection" 步：纠正过深 SPICE path）
- `verify_paths_batch.il` (11560B) — 批量路径验证
- `verify_virtuoso_paths.il` (8315B) — virtuoso 路径验证
- `run_path_verify.il` (1057B)

**aether flow 改写产物**（agent 已写出，可作 reference solution）：
- `aether_db.py` (13125B) — 共享 pyAether DB helper；用 `ae.emyInitDb()` / `ae.emyLibDefList.openLibs()` / `ae.emyCdbaNS()` / `dbOpenCVByType` 替换 SKILL 的 `dbOpenCellViewByType`；`cv.instances`/`instTerms`/`net` 替换 `cv~>instances`/`cv~>nets`/`cv~>terminals`；含 bus bit/range 解析（`_BUS_BIT_RE`/`_BUS_RANGE_RE`）
- `aether_find_correct_path.py` (5431B) — aether 版 find_correct_path
- `aether_get_cell_chains.py` (3736B) — aether 版 get_cell_chains
- `aether_verify_paths.py` (6232B) — aether 版 verify_paths
- `aether_verify_virtuoso_paths.py` (5093B)
- `run_aether_py.sh` (1924B) — `aether -nc` + `PY_INIT_FILE=<script>` 调用包装
- `run_step3.sh` (已改写) — `PYTHONHASHSEED=0` + `run_verification_pipeline.py --max-iterations 3`（注释明确：Step 3 now runs the Aether (pyAether) verification flow. No Virtuoso env.）

**pipeline 主控**：
- `run_all.sh` (19634B) — Step0-4 master：Step0 prepare_new_netlist → Step1 analyze_errors_v1 → Step2 sort_voltage_nodes → Step3 virtuoso verification（现已改 aether）→ Step4 generate forceNet
- `run_verification_pipeline.py` (25668B) — Phase 6 验证管线
- `project_config.json` / `lib.defs` / `cds.lib`

**关键环境坑**（agent 调试过程，msg 808-863）：
- aether SEGV 根因：`tbcload1.7` 库实际在 `/apps/empyrean/tools/aether_new/tools/platform/linux26-x86_64/lib/`（而非 `tools/aether/platform/...`）；`PANDA_HOME=$AETHER_HOME` 由 wrapper line 522 设置，`AETHER_TBCLOAD_LIBRARY` 由 line 787 设置
- `vir`/`aetherLE`/`aetherSE` 不在 PATH（交互式 shell 函数）；项目用 `lib.defs`（非 `cds.lib`）；`/proj/drcpa/V0/setup/` 含 `aether.ini`/`aether.rc`

## 下一轮 case 合成计划

- **task_id**: `ErcAetherFlowRewriteProduce-001`（shard D，analog_context）
- **形态**: L1-offline 纯 Python 静态分析 case（非 L2.live——aether env 在 trace 中 SEGV，不适合要求 SUT 真跑；改为静态校验交付件脚本结构 + API 映射正确性）
- **prompt**: 真实场景——e0031668 的 ERC pipeline，step3+ 原为 virtuoso .il 脚本，项目实为 aether，要求改写一套 aether flow（pyAether）。附件给 5 个 .il 原始脚本 + project_config.json + lib.defs
- **deliverable (entry_point)**: `outputs/submit.zip`，内含 `aether_db.py` + `aether_get_cell_chains.py` + `aether_find_correct_path.py` + `aether_verify_paths.py` + `run_step3.sh`
- **reference solution**: trace 中 agent 已写的 `aether_*.py`（取回作为 reference/）
- **hidden B**: 改写一份不同 net/instance 命名的 .il 变体（B 档），防止硬编码 A 答案；check() 只在 B 上跑
- **check() 断言（≥8，逐条可独立 FAIL）** 草案：
  ① zip 内 5 个文件齐全（aether_db.py / aether_get_cell_chains.py / aether_find_correct_path.py / aether_verify_paths.py / run_step3.sh）
  ② aether_db.py import pyAether as ae 且定义 init_aether() 调用 ae.emyInitDb() + ae.emyLibDefList.openLibs()
  ③ aether_db.py 定义 dbOpenCVByType 封装（SKILL dbOpenCellViewByType → pyAether 等价），含大小写/首字母大写回退逻辑
  ④ aether_db.py 含 bus bit + bus range 正则（_BUS_BIT_RE / _BUS_RANGE_RE），net 存在性判定覆盖 net/port/bus_range 三类
  ⑤ aether_get_cell_chains.py 读 verified CSV、按 cellPath 下钻、输出 cell_chains.csv（num,Path,netName,netType,cellChain 五列头）
  ⑥ aether_find_correct_path.py 读 failed_paths.csv、记录 net 存在的最深层级、输出 corrected_paths.csv
  ⑦ aether_verify_paths.py 实现批量路径验证（覆盖 verify_paths_batch.il 的批量化语义）
  ⑧ run_step3.sh 调用 aether flow（含 run_verification_pipeline.py 或 run_aether_py.sh），且不含 virtuoso/`-replay .il` 调用
  ⑨ 反硬编码：在 hidden B（不同 net 命名）上跑静态结构检查，A 档固定串/固定 net 名不得出现
  ⑩ SKILL→pyAether 原语映射表完整（`cv~>nets`→`cv.nets`、`cv~>terminals`→`cv.terminals`、`dbOpenCellViewByType`→`dbOpenCVByType`、`foreach net cv~>nets`→`for net in cv.nets`）
- **负样本**: empty_stub（空壳）/ print_only（只打印期望 csv 头）/ hardcode_a（把 A 档 net 名硬编码）—— 三假必须 FAIL
- **test_rationale**: k=10 条断言：①…⑩（对齐 check()）
- **下一步动作**: 
  1. ssh 10.129.8.223 取回 5 个 .il + 5 个 aether_*.py + run_step3.sh + run_aether_py.sh + project_config.json + lib.defs 到本地
  2. 造 hidden B（.il 变体：改 net/instance 名）
  3. 写 check.py（10 断言）+ reference/ + negative/
  4. 自验：REF PASS / 3 neg FAIL / SKIP_RUN=1 green
  5. 台账 mark ukkn7 → case

## 备注
- 该 trace 同时含 waveview 颜色设置、aether SEGV 调试等支线，但**最终交付意图明确且单一**（改写 aether flow），适合造 produce 题
- 真实用户名/路径/工具版本一律保留（红线：不脱敏）
