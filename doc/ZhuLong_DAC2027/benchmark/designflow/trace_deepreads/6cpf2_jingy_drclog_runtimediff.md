# Deepread — 1795761100629_6cpf2 (jingy @ hfeg0pkn001) — DRC log runtime diff

- **user**: jingy  **host**: hfeg0pkn001  **sid**: 1795761100629_6cpf2  **mc**: 60
- **keywords**: drc:292;calibre:84;.gds:57;lvs:30;aether:6;netlist:4;.cdl:4;pyaether:2
- **size**: 151230 B / 38 msgs / 4 real user msgs
- **domain**: physical_verify (纯 DRC runtime 分析)

## 用户意图（原话）
1. msg_1: "Help me analyze the two drc.log files. Why is there such a big difference in the running time?"
2. msg_42: "@/proj/dscqa/V0_20261123Fchip_Clean/ver/autovia/jingy_run_autovia/Channel/vad2e/drc.log and @（同路径）"  (用户两次粘贴同一路径，UI bug，实际意图是对比两个 drc.log)
3. msg_4q: "why?"
4. msg_5f: 同 msg_42

用户在 /proj/dscqa/V0_20261123Fchip_Clean/ver/autovia/jingy_run_autovia/Channel/vad2e/ 下跑了两轮 Argus DRC（autoVia flow），想理解为什么两轮运行时间差异巨大。

## agent 行为
- list_allowed_files / search_codebase 探索 /home/jingy 目录树
- 发现多个 drc.log: /home/jingy/Desktop/Auto_Via/argues_debug_log/drc.log, /home/jingy/LP5TOP/rundrc.log, /home/jingy/LP5TOP/checkShort/{vdd1,vfsrdb}/drc.log, /home/jingy/LP5TOP/pgnet/vad2e/drc.log
- read_files 读 rundrc.log + _calibreDRC.rule_
- editor 写 find_drc_logs.sh 跑 find（SIGKILL 超时，部分输出）
- list_allowed_files 探索 checkShort/{vdd1,vfsrdb}, pgnet/vad2e
- **session 在 msg 37 结束，agent 未产出 gold deliverable**（仍在探索阶段，未给出 runtime diff 分析结论）

## 真实 drc.log 格式（Empyrean Argus，从 /home/jingy/Desktop/Auto_Via/argues_debug_log/drc.log 实抓）
```
Job <153985> is submitted to queue <pv>.
<<Waiting for dispatch ...>>
<<Starting on hfeg0pgn009>>
CK: argus64 -drc -hier autoVia_Test_jingy_vss.drc
CK: Checking target: argus64
CK: Target appears to be a command
CK: Analyzing command line
CK: Found Perl backtick call with 'argus'
CK: passed.
linux26-x86_64
intel
execute cmd : /apps/empyrean/argus/Argus_2025.12.tmp4_linux-x86_64_rh6_20251214/tools/argus/platform/linux26-x86_64/bin/intel/argus64 -drc -hier autoVia_Test_jingy_vss.drc

                                Empyrean Argus
                         - Physical Verification Tool
  Version 2025.12.tmp4, intel, Build on 12/15/2025 00:02 (cfa1430) (a9ea64b)
                    For [linux-x86_64 64Bit Coordination]
                           Copyright (c) 2010-2025
                        Empyrean Technology Co., Ltd.
                             ALL RIGHTS RESERVED

Starting at Tue Jan 13 20:52:23 2026
Running on hfeg0pgn009 in hierarchical mode

---------------------- OS Info ---------------------
Linux 3.10.0-1127.el7.x86_64 #1 SMP Tue Mar 31 23:36:51 UTC 2020
Description:	CentOS Linux release 7.8.2009 (Core)
--------------------- CPU Info ---------------------
Model : INTEL(R) XEON(R) PLATINUM 8558P
Cores : 96 cores  in 2 physical nodes, support NUMA
MHZ   : (min: 2700.00, max: 2700.00, avg: 2700.00)
Cache : 266240 KB
```
（该 log 末尾撞 Compile-Error ARG1_1/MAKE9_7 多条 → "Compilation Error"，未到 Run Summary。其余 drc.log 多为空或 0 字节。）

## reframe（analysis-QA → script-deliverable）
- 交付 `drc_log_runtime_diff.py <log_a> <log_b> <out_json>`：离线解析两条 Empyrean Argus DRC log，输出结构化 JSON（per-log identity/runtime + comparison diff + root_cause_hints）
- 解析字段：job_id/queue/exec_host、argus_version/build_date、rule_file、mode(hierarchical/flat)、cpu_cores/cpu_model、start_time/end_time、compile_errors 计数、total_cpu_time/total_real_time、stage_times(layout/connectivity/drc_exec/write)、rulechecks_executed、drc_results_generated、original_layer_geometries、peak_memory_gb
- comparison：delta_cpu_time/delta_real_time/delta_rulechecks/delta_results/delta_peak_memory、slower_log、same_ruleset、mode_diff/cores_diff/version_diff/compile_error_diff、root_cause_hints[]
- LIVE-NA judge_layers=[L0,L1]（纯离线文本解析，无需真 EDA）
- k≈16 独立断言

## 双查重
- git ls-files cases/C/ + grep jingy/6cpf2/DrcLogRuntimeDiff → 无命中（jingy 新用户，无既有 case）
- 现有 DRC 相关 case: DrcOomDiag-001(cuij OOM 诊断, 单 log)、DrcRunStatusAnalyze-001、DrcSummaryCatDiff-001(gokuguo .drc.summary 类别差异)、DrcResultCountCompare-001、DrcDeckValueCompare-001 — 均非「两 drc.log runtime 差异分析」主题，不重复

## 选料
- summary.tsv awk 直筛 C-domain dominant（c_sum>nc_sum, c_sum>=15, mc 5-60），跨 4-shard ledger 去重得 527 fresh
- 选 6cpf2(jingy mc60 drc:292/calibre:84, 38msg/151KB 精简, 新用户, 双查重通过, .75 scp autofs: sessions/<sid>/ 子目录结构)
