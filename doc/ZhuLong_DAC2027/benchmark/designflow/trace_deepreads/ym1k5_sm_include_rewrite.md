# trace_deepread: ym1k5 — DRAM Sense Margin 全流程 Step2 include/lib 批量改写

- session: `1795487343827_ym1k5.messages.json` (32 msgs / 418KB)
- user: e0025730 @ hfeg0plg49 (B-spice fresh, 0 prior B cases; e0025730 全新用户)
- mc: 41, domain: spice_sim (netlist:454/hspice:12/schematic:21/drc:8)
- ledger: claimed → marked case `EDA-Eval-DesignFlow-SmIncludeRewriteProduce-001` (r1673)

## 用户意图（原话）
> 「执行 DRAM Sense Margin 全流程仿真任务（instance: v3）。工作目录 /home/e0025730/devops/sm-app/sm/default-workspace，SKILL.md 与全部脚本/模板文件已就位」

附带 `SM_PARAMS` JSON:
- spf_name=msax520_O_Edge_Top, temperature=85, corner=tt, library=dram_coa, cell=sensamp_top, mat=Mat7
- netlist_path=/home/e0025730/devops/sense_margin/netlist/netlist.sp
- spf_path=/home/e0025730/devops/sense_margin/stimulus
- model_sp=/home/e0025730/devops/sense_margin/stimulus/G5_CIP_Model_D5_v0d5_Rev02_t07.sp
- inc_file=.../incFile_G5_CIP, prefix=bla, LEFT_BASE=2/CENTER_BASE=254/RIGHT_BASE=506

## assistant 工具链（msg0-31）
1. msg0-16: 读 SKILL.md (sm-automation) + list_allowed_files 扫工作目录 (00_spf_gen.sh..07_clear.sh, run_step_*.sh) + 读 SM_PARAMS + list /home/e0025730/devops/sense_margin/{stimulus,netlist} 树
2. msg18-20: Step1 清理 — run_approved_command shell-runner 跑 run_step_01_cleanup.sh → 07_clear.sh `rm ./*.log` 无文件报错 exit=1 → ask_question 用户选「跳过该步继续」
3. msg24-25: Step8 testbench 生成 — run_step_08_testbench.sh → 02_test_bench_gen.sh bla: 把 blb2/blb3/.../blb509 (12 目录) 改名 bla*, 并逐文件改 D*.sp 的 offset/bl_num/region (LEFT/CENTER/RIGHT)。stdout 显示 12 目录改名 + 逐文件 modifying
4. msg27-28: find . -name '*.sp' → 984 个 .sp 文件 (bla*/toc_*/D*.sp + netlist.sp + stimulus 文件)
5. msg29-30: Step2 批量改写 — assistant 用 editor 写 run_step_2_replace_sm.sh, 对 984 个 .sp 各跑 4 条 sed -i -E:
   - `s|^\.inc "[^"]*netlist\.sp" |.inc "${NETLIST_PATH}" |`
   - `s|^\.inc "[^"]*mismatch\.param" |.inc "${SPF_PATH}/mismatch.param" |`
   - `s|^\.inc "[^"]*dspf_file_temp" |.inc "${SPF_PATH}/dspf_file_temp" |`
   - `s|^\.lib "[^"]*\.sp" |.lib "${MODEL_SP}" |`
6. msg31: run_approved_command 跑 run_step_2_replace_sm.sh → **FAILED**: `sed：-e 表达式 #1，字符 33："s"的未知选项` ×21+, signal=SIGKILL aborted=true。**session 终止于 Step2 失败** (msg31 是最后一条)。

## 失败根因
sed 用 `|` 作定界符, 但路径/转义在 shell 双引号 + run_approved_command 传递过程中被破坏, sed 解析 `s|...|...|` 时遇到非法字符报「未知选项 s」。即 trace 里的 produce (批量改写脚本) **失败**, 用户没拿到正确产物。

## reframe (便携 produce GOLD)
- 整体非便携: 活体工作目录 + LSF 队列 + hspice license + 984 个真实 .sp + /home/e0025730 项目树 (e0031982 无 e0025730 读权限)
- 便携内核 = 4 条单行 include/lib 路径改写规则 + 健壮性 (路径含 `/` 不能炸 + 幂等 + 不破坏非命中行)
- SUT 写 `rewrite_includes.py` (纯标准库 Python3), 读 sm_params.json + 遍历 .sp 树, 逐行按 4 规则改写, 就地覆盖, 写 summary.json
- 4 规则: ① .inc "...netlist.sp" → netlist_path ② .inc "...mismatch.param" → spf_path/mismatch.param ③ .inc "...dspf_file_temp" → spf_path/dspf_file_temp ④ .lib "...<model>.sp" <corner> → model_sp + 保留 corner token
- 关键判分点: 路径含 `/` 正确处理 (sed 定界符陷阱) + 幂等 (已正确路径不重复替换) + 非命中行原样保留 + 行数守恒 + 边缘文件 (无命中行不变 / 已正确幂等) + summary 计数 + A/B 非硬编码

## 与已有 case 区分
- SweepSplitProduce-001 (r1641): .tran sweep 拆单频点激励, 内核不同
- FineSimMeasureDeckGenProduce-001 (r1664): 生成 .measure deck, 内核不同
- NetlistStaticCheckProduce-001 (r1667): R1-R6 静态检查, 内核不同
- 本 case: include/lib 路径批量改写 (SM flow Step2 便携内核)

## 产物
- cases/B/EDA-Eval-DesignFlow-SmIncludeRewriteProduce-001.json (13 cond, [L0,L1])
- assets/<TID>/: sm_params_A.json + netlist_tree_A/ (6 .sp) + format_spec.md + hidden/ (sm_params_B.json + netlist_tree_B/ 6 .sp 含 2 边缘 + hidden_manifest.json)
- reference/<TID>/: solve.py (PASS) + check.py (13 断言) + negative/ (4 个全 FAIL) + negative_selftest.py (ALL GOOD) + hidden/ (B 副本)
- selftest: ref PASS ✓, 4 negatives (empty/print_hardcoded_B/hardcoded_A/delete_core) 全 FAIL ✓
- SKIP_RUN=1 框架自验: 3 附件部署 + workdir clean 无泄漏 ✓ (B shard 700→701)
