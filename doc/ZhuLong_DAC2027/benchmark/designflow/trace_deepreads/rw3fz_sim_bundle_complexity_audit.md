# trace deepread — 1796111265715_rw3fz (jason17w @ hfeg0plg54, agent=lead, 55 msgs / 32 user / 23 assist / 884KB)

> post-scan fresh session from r1862 probe pool (hfeg0plg54, mc=3140).
> domain = verification (UVS / VPS / xrun / vsim / DDR5 sim script complexity analysis).

## 用户意图演化（4 次纠偏，最终落到"两个项目 vsim 脚本差别多大"）

| # | 用户原话 | 真实意图 |
|---|---|---|
| U#0 | 为什么UVS和UVS+VPS适配一个DDR项目这么慢。DRVSA 路径 / leo_yao 命令... 先分析为什么慢 | 仿真性能诊断（先把时间账算清楚） |
| U#25 | 我问的是脚本复杂度，现在使用vsim+xrun跑仿真。为什么切换到VPS+uvs那么慢 | 纠偏：不是工具/硬件慢，是**脚本/流程层**复杂度 |
| U#29 (tool_result 复述) | 脚本复杂度本身：VPS 的 .vpc+run_regr+pre/post_cmd 层层包 + 25 个 case 硬编码... 想让我比较并简化 | 比较并简化 VPS+uvs 多层包 |
| U#36 | 你可以解释一下为什么XRUN+VSIM这套为什么复杂 | 反向问：现状 xrun+vsim 本身为什么也复杂 |
| U#45 | 这是另外一个项目(/rundata/drcpa/.../jkxu/verilog.ddr5.drcpa.post)的vsim脚本... 给我分析两个项目的脚本差别有多大 | **最终意图：两个项目 vsim 脚本的结构化对比** |

## assistant 关键产出（msg 24/28/35/44/54）

### msg 24 — 性能账（被 U#25 纠偏，但数据扎实）
单 case `checkin_0` 60min = 24 编译 + 21 SDF 注释 + 15 uvsim 仿真。证据：
- `uvs_cmp.log:16` 编译开始 15:16:34 → `sdf_uvs.log:13` SDF 开始 15:40:30
- `uvs_sim.log:12` sim 开始 16:01:43 → `uvs_sim.log:115` Simulation Elapsed 904.7s
- `uvs_sim.log` RSS≈69GB，FlyInit ~135s 分配 62GB，cpu=1 单线程，sys_mem_avail 跌到 0.55GB
- SDF: IOPATH 4,474,666 (99.17%)、Interconnect 3,357,216 (100%)、**TIMINGCHECK 2,503,026 条 0% 注释**（开了 -disable timingcheck 仍全解析，2,576,206 warning）
- debug 版工具 `UVS_2026.06.P4_*_DEBUG/_SOPT`，`-usdb=all,strength,force` + `usdbDumpvars(0,TOP)` 全层级 dump
- 25 case 串行 = 25×60min ≈ 25h；根因 = **每 case 全量编译无快照复用**（`verilogrun` 里 `rm -Rf uvsim*; rm -Rf *.usdb`）

### msg 28 — 脚本层差异（U#25 纠偏后的回答）
- vsim+xrun 浅：`./run → ./bin/run_vsim.pl → system()`，并行靠 `&sleep 1m` + `bsub -q`
- VPS+uvs 4-5 层包：`.vpc(25 task) → run_regr → task_pre/post_cmd → ./bin/vsim -tool=uvs --outsubmit → genrunfile→verilogrun → uvs(编译+SDF) → uvsim`
- `.vpc` 25 case 的 `run_cmd/pattern/pre_cmd/post_cmd/log_files/case_dir/[tasks.env]` **全硬编码**，改一处要同步 25×4 处
- xrun 路径有 `--msiebuild/--msierun` 复用 `noregression.x8/xcelium.d` 快照；uvs 路径无快照复用

### msg 35 — run_regr 是假/demo 层
- `run_regr/run_case.sh` = `if [ $(($RANDOM % 10)) -gt 5 ]; then echo ERROR; else echo PASS; fi` **假脚本**
- `caselist` 占位（`bsub ... run_case.sh test=test1`），`README` 说 `python run_regr.py -c ./caselist`
- 真 DDR case 跑在 `.vpc` 25 个硬编码 task，与 `run_regr/caselist` 是两套
- leo_yao 三个入口并存：`run_vsim_vps.pl` / `vps run -f .vpc` / `run_regr.py`

### msg 44 — xrun+vsim 复杂根源（U#36 反向问的回答，收回 msg 28 "浅"的错话）
`bin/vsim` leo_yao 版 **~1900 行单体 perl**，7 种职责全塞一个文件：
1. tool 分流（`--tool` xrun/ncverilog/uvs，90-112）
2. staging（`gentblnfile/genpatternsfile/gentbconfigfile/gensdffile` 软链 ~30 文件）
3. 回归调度（`Parallel::ForkManager`，764-796）
4. `genrunfile` 拼 csh `verilogrun`（1350-1666，xrun+uvs 两套命令同长在一个生成器）
5. 提交编排（`msiebuild × msierun × outsubmit × bsub` 六层嵌套，920-1029，`/tmp/$jobname` 临时目录搬回）
6. 快照复用（`noregression.x8/xcelium.d` + `partition.txt`，824-825/912-914/940-983）
7. 清理/上报（`rmworklib`/`rmsdflog`/`output_config_file`，1019-1048/1667-1685）

### msg 54 — 两个项目对比（U#45 最终意图，分层量化）
| 维度 | DRVSA (leo_yao, v1.6, 2026-01-29) | DRCPA (jkxu, v1.2, 2024-06-24) |
|---|---|---|
| bin/vsim 行数 | ~1913 | ~1899（同源同骨架） |
| 仿真器分流 | xrun/ncverilog/**uvs** 三套 | 只有 xrun/ncverilog |
| uvs 代码 | `$uvs_comp_str`/`$uvs_sim_str` 与 xrun RUNFILE 同放 genrunfile；`-disable timingcheck`(uvs) vs `+notimingchecks`(xrun)；`-usdb=all,strength,force` | **完全没有 uvs 分支** |
| 提交 | `--outsubmit`（942/949/958/976 各分支插入）+ `--vps` | 无 `--outsubmit`；仅老 5 分支 + `--vps` |
| uvs 入口 | 塞进 bin/vsim 单体 | **独立 `regrun_uvs`**（bin/vsim 保持干净） |
| 入口模型 | `./run → bin/run_vsim.pl → run/run_checkin_x4 → bin/vsim`（项目本地打补丁副本 + VPS .vpc 层层包 + 无快照复用） | `./regrun → run_script/run_normal_x4 → /proj/drcpa/.../sos_manage/ddr5/drcpa/ddr5_tb/bin/vsim`（**SOS 托管共享 ddr5_tb** + msie 复用） |
| 部署 | project-local 打补丁 | sos-shared 集中托管 |
| 差别量化 | bin/vsim 本体差别中等（全是"加料"uvs/outsubmit/vps），核心复杂度共享；**真正大差别在部署/入口模型** |

一句话：**两个 bin/vsim 同源 ~1900 行单体，drvsa 是加料版（uvs/outsubmit/vps 塞进单体 + .vpc 25 硬编码 + run_regr 假脚本 + 项目本地副本），drcpa 是干净 v1.2（uvs 拆成独立 regrun_uvs + SOS 托管共享 + msie 快照复用）**。

## produce-task 化决策

真实 trace 是**分析/对比**任务（无脚本交付件，只产出分析报告）。判分需要可机械比对的交付件
→ 把"手工读两个 bundle 做结构对比"的核心意图抽成 **`sim_bundle_complexity_audit.py <bundle_root>`**
CLI：输入一个 sim 验证脚本 bundle，产出 13 键 JSON 结构复杂度报告（入口/层/uvs 集成否/
独立 uvs 入口/vps/.vpc task 数/run_regr/假 $RANDOM 脚本/职责/部署模型）。

**为何 B 档 synthesized**：真实生产路径 `/proj/drvsa/...` `/rundata/drcpa/...` 在沙箱不可达，
~1900 行单体 perl 无法逐字复现。但结构特征（uvs 集成 vs 拆出、.vpc 25 硬编码 task、
run_regr 假 $RANDOM 脚本、入口层数、7 职责、部署模型）清晰可复用 → 抽成自包含 miniature
bundle（A 集 DRVSA v1.6 messy + B 集 DRCPA v1.2 clean，结构忠实复刻 trace 发现）。

**反硬编码随机化闸门**：判分把隐藏 B 复制并注入随机 K(3..7) 个 `[Task N]` 块的 `.vpc`，
候选必须报 `vpc_hardcoded_tasks==K` 且 `vps_present==true` → 击穿 hardcode-A / noop-print / delete-core。

## case 落地

- task_id: `EDA-Eval-DesignFlow-SimBundleComplexityAuditProduce-001`
- domain: verification, level: L1, case_class: B, task_form: produce
- k_check = k_rationale = 15 (≥8 ✓)
- A 集: `sample_bundle_a/` (DRVSA v1.6 messy: run→run_vsim_vps.pl→bin/vsim(--tool=uvs+--outsubmit+--vps) + vsim_zkx_add_uvs + bin/run/run_checkin_x4_uvs(25 case) + run_regr/(run_case.sh $RANDOM + caselist + README) + .vpc(25 [Task N] 块) + bin/vsim 7 职责)
- B 集(隐藏): `sim_bundle_b/` (DRCPA v1.2 clean: regrun→run_script/run_normal_x4→bin/vsim(无 uvs 分支) + regrun_uvs 独立 + 无 .vpc + 无 run_regr)
- 4 negative: empty / hardcode_a / noop_print / delete_core 全 FAIL
- 自验: negative_selftest REF PASS + 4 neg FAIL · SKIP_RUN 框架部署 OK(attachments copied, no leak)
