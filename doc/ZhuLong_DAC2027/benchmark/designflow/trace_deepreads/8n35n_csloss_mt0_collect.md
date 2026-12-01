# trace_deepread: 8n35n — zoeyr CS_loss 批量仿真 + .mt0 收集

## trace 概要
- **session**: `1795232431411_8n35n.messages.json` (222 msgs, 673KB)
- **user**: zoeyr @ hfeg0plg73 (10.129.8.111)
- **match_count**: 66 (netlist:123; pex:106; hspice:15; synopsys:12; verilog:5; waveview:2)
- **shard**: B (spice_sim)
- **tool**: cline (deepseek-v4-flash) + agent-policy-engine (python-runner / shell-runner profiles, readableRoots `/`)

## 用户意图（4 个子任务，按出现顺序）
1. **路径定位**：用户给 `rundata/sim_cloud/CRG/hyr/EDR_loss_flow`，agent 找不到；用户接着给完整路径 `/rundata/sim_cloud/CRG/hyr/EDR_Loss_1121/WR_DR_loss/run_sim_fqueueAry2_WR_DR.sh`。
2. **乱码解释**：问 `run_sim_fqueueAry2_WR_DR.sh` 为什么是乱码。agent 用 `file`/`locale`/字节级检测确认文件是 UTF-8 编码、用户查看端编码不匹配（GBK），改写一份纯 ASCII 可读版 `run_sim_fqueueAry2_WR_DR_readable.sh`，`bash -n` 通过。→ Q&A/解释类，非便携子任务（依赖原文件）。
3. **【GOLD/便携】写 CS_loss 批量仿真脚本**：用户原话「帮我写一个脚本，同时运行 /rundata/sim_cloud/CRG/hyr/EDR_Loss_1121/CS_loss 中的四个文件，并且将对应的结果保存在当前路径的 result 文件夹中，并且收集四个仿真的 tran CS_loss 的数据」。agent 读 4 个 `.sp`（CS_loss_D0_LT_5sigma/D0_LT_TG/D1_LT_5sigma/D1_LT_TG，每个含 `.meas tran WL_on/SDT_i/dVBL_CS/CS_loss`），研究 WR_DR_loss 现有 `extract_tg_WD.py` + 真实 `.mt0`（PrimeSim `$DATA1` 格式）+ `tg_summary_WD.csv` 约定，写出 `run_sim_fqueueAry2_CS_loss.sh`：bsub 并行提交 4 作业 → 轮询 bjobs → 内嵌 Python collector 解析 `result/*.mt0` → 写 `cs_loss_summary.csv` + 控制台汇总表。关键发现：`CS_loss_D1_LT_TG.sp` 没有 `.meas tran CS_loss`（它测 WT_Flip_Time/WR_Time/WR_TG），collector 必须把该网表 cs_loss 标 N/A。用合成 `.mt0` + 真实 WR_DR `.mt0` 交叉验证通过。
4. **批量改 .inc PEX 路径**：12 个 `.sp` 第 18 行旧 PEX 路径→新路径，sed 批改 + 备份 + 验证。→ 便携但平凡（sed 替换）。
5. **解释 WR_DR 脚本 + extract_wr_tg.py 用法**：Q&A。

## reframe（便携化）
子任务 3 是 GOLD。整体非便携（依赖 LSF 集群 + /rundata 项目树 + 真实 .sp），但**collector 内核**（解析 PrimeSim `.mt0` → CSV）+ **submit 模式骨架**（bsub 并行 + bjobs 轮询）完全便携：
- 附件 A = CS_loss 场景 spec（4 网表，primary_meas=cs_loss，3 文件有 + 1 文件 D1_LT_TG 没有）+ 4 份合成 `.mt0`（PrimeSim `$DATA1` 格式，与真实文件字节结构一致）+ format_spec.md（.mt0 格式 / CSV schema / 脚本三模式契约）。
- hidden B = WR_DR_loss 场景 spec（4 网表，primary_meas=dr_tg，2 DR 文件有 dr_tg + 2 WR 文件没有[测的是 wr_tg]）+ 4 份合成 `.mt0`，结构与 A 不同（不同测量名 / 不同缺失模式 2+2 vs A 的 3+1 / 不同数值），验真值与通用性。
- SUT 写 `run_sim_collect.sh`（submit/collect/all 三模式，collect 通用不硬编码）；判分只跑 collect 模式（沙箱无 LSF），submit 模式做语法 + grep 静态校验。

## 真实路径/场景（trace-faithful）
- /rundata/sim_cloud/CRG/hyr/EDR_Loss_1121/CS_loss/（4 个 .sp）
- /rundata/sim_cloud/CRG/hyr/EDR_Loss_1121/WR_DR_loss/（参考脚本 + extract_tg_WD.py + RESULT/*.mt0）
- 仿真器：PrimeSim SPICE（primesim -spice -i ... -o ... -np 16），LSF 队列 fqueueAry3
- .meas tran 语句：WL_on/SDT_i/dVBL_CS/CS_loss（CS 文件）；WT_Flip_Time/WR_Time/DR_TG|WR_TG（WR_DR 文件）
- .mt0 格式：`$DATA1 SOURCE='PrimeSim SPICE' VERSION='X-2025.06-SP2-2'` + `$OPTION MEASFORM=3` + `.TITLE` + 列头（小写）+ 数据行；自动追加 temper/alter#

## 判分要点
- 12 断言：bash 语法 / collect 模式存在 / submit+bsub+primesim 存在 / *.sp 并行循环 / B CSV condition 列顺序 / dr_tg 列(DR 有值 WR N/A) / wr_tg 列(WR 有值 DR N/A) / wt_flip_time+wr_time 并集列 / temper+alter# 值 / dr_tg 紧跟 condition(primary first) / A round-trip cs_loss 列(3 值+1 N/A) / 4 negatives 全 FAIL
