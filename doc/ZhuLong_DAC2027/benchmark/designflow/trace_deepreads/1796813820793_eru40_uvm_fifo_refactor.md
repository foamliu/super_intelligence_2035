# 深读笔记 — session 1796813820793_eru40 (caimingb @ hfeg0plg74)

- scan: ssh_eda_search_20261210_083538
- user: caimingb, host: hfeg0plg74, mc=166, domain: verification
- agent: cline lead, 325 msgs, 1.9MB
- claimed: r2207 shard A (verification), status: deepread-done / case-DEBT (下轮合成)
- trace_source: {user: caimingb, host: hfeg0plg74, session_file: 1796813820793_eru40, match_count: 166, real_task_summary: UVM 验证平台 agent/rm/scoreboard 用 fifo 方式优化并链接，生成代码到 hone 目录}

## 用户原话（trace-faithful A 档）

1. 「请分析/proj/ddgoa/V0/simdir/verilog/caimingb/lpve/lpbvp/bt/fuse_ip目录下的UVM验证平台，将agent rm scoreboard使用fifo方式优化并链接起来。生成的代码放在hone目录下。」
2. 「fuse_ip_env需要实现。」
3. (多次「继续」驱动长任务执行)

## 平台现状（assistant 分析结论 msg#24）

- **3 个 agent**: `fuse_cmd_agent`, `fuse_bc_agent`, `cm_set_agent`
- **每个 driver** 有 `item_drv_collected_port` (analysis_port)
- **每个 monitor** 有 `item_mon_collected_port` (analysis_port) — 原本被注释掉
- **RM** 有两个 analysis_imp 端口只接 `fuse_cmd_txn`，含占位逻辑
- **Scoreboard** 完全空 — 无 TLM 端口、无比对逻辑
- **当前连接**: 仅 driver→RM（不完整）

## 用户真实意图

把空的 scoreboard / 占位的 RM 用 **uvm_tlm_analysis_fifo** 串起来：
- monitor 的 item_mon_collected_port → scoreboard.obs_*_fifo.analysis_export（observed）
- RM 的 expected 端口 → scoreboard.exp_*_fifo.analysis_export（expected）
- scoreboard 内部双进程架构：get_exp 写队列 + do_compare 等 obs 到达后 pop_front 比对
- 同时实现 fuse_ip_env（把 agent/RM/scoreboard 在 env 里 connect 起来）

## 生成物（final writes，参考解素材）

生产路径 `/rundata/ddgoa/V0/simdir/verilog/caimingb/lpve/lpbvp/bt/fuse_ip/`（最终版）：
- `env/fuse_ip_scoreboard.sv` (13375 chars) — **核心**：4 个 uvm_tlm_analysis_fifo (exp_cmd/obs_cmd/exp_bc/obs_bc)，内部队列 exp_cmd_data[$]/exp_bc_data[$]，main_phase fork 4 进程 (get_exp_cmd_data/do_cmd_compare/get_exp_bc_data/do_bc_compare)，compare_cmd_txn/compare_bc_txn 函数，check_phase 校验计数，report_phase 打印 match/mismatch/noexp 计数
- `env/fuse_ip_env.sv` (1066 chars) — env：实例化 3 agent + RM + scoreboard，connect_phase 把 monitor.analysis_port→scoreboard.obs_fifo.analysis_export、RM.expected_port→scoreboard.exp_fifo.analysis_export
- `env/ref/fuse_ip_rm.sv` (1609 chars) — RM：analysis_imp 接 fuse_cmd_txn/fuse_bc_txn，write() 计算 expected 后经 expected_port 发出

hone 目录（工作副本，含 txn/drv/mon/cfg/test）：
- `subenv_vip/fuse_cmd_vip/common/fuse_cmd_txn.sv` (6063) — 事务类
- `subenv_vip/fuse_cmd_vip/fuse_cmd_mst/fuse_cmd_drv.sv` (9887) — driver
- `subenv_vip/fuse_cmd_vip/fuse_cmd_mst/fuse_cmd_mon.sv` (6296) — monitor，含 item_mon_collected_port
- `subenv_vip/fuse_bc_vip/fuse_bc_mst/fuse_bc_mon.sv` (2725) — bc monitor
- `env/fuse_ip_scoreboard_cfg.sv` (1106) — cfg 类
- `env/ref/fuse_ip_rm_cfg.sv` (678) — rm cfg
- `tc/fuse_ip_base_test.sv` (1871) — base test

## scoreboard 核心架构（已确认，参考解骨架）

```systemverilog
class fuse_ip_scoreboard extends uvm_scoreboard;
  uvm_tlm_analysis_fifo #(fuse_cmd_txn) exp_cmd_fifo;
  uvm_tlm_analysis_fifo #(fuse_cmd_txn) obs_cmd_fifo;
  uvm_tlm_analysis_fifo #(fuse_bc_txn)  exp_bc_fifo;
  uvm_tlm_analysis_fifo #(fuse_bc_txn)  obs_bc_fifo;
  fuse_cmd_txn exp_cmd_data[$];
  fuse_bc_txn  exp_bc_data[$];
  int cmd_match_cnt, cmd_mismatch_cnt, cmd_noexp_cnt;
  int bc_match_cnt, bc_mismatch_cnt, bc_noexp_cnt;
  // main_phase: fork get_exp_cmd_data / do_cmd_compare / get_exp_bc_data / do_bc_compare
  // check_phase: assert mismatch==0 && noexp==0
endclass
```

## case 合成规划（下轮，ETA r2208）

- **task_id**: EDA-Eval-DesignFlow-UvmFifoScoreboardRefactor-001
- **domain**: verification (shard A)
- **judge_layers**: [L1]（静态结构校验，不需 VCS）
- **档**: A 档 trace-faithful（用户原话作任务说明）
- **prompt**: 给 SUT 一份精简版 UVM 平台源（fuse_cmd_txn.sv / fuse_cmd_mon.sv / fuse_bc_mon.sv / 空 scoreboard / 占位 RM / 部分 env），要求产出 refactor 后的 scoreboard.sv + rm.sv + env.sv（zip 交付），用 uvm_tlm_analysis_fifo 把 monitor→scoreboard(obs) + RM→scoreboard(exp) 串起来，双进程比对，check_phase 校验计数
- **assets/<id>/**: A 输入（精简平台源，~5-6 个 SV 文件）
- **hidden/<id>/**: hidden B（同结构但 txn 字段/agent 名不同，反硬编码）— 例如改 fuse_cmd_txn 字段名 + 加 cm_set 通道
- **check.py k≥8 断言**（草案）：
  1. zip 合法 + 含 fuse_ip_scoreboard.sv / fuse_ip_rm.sv / fuse_ip_env.sv
  2. scoreboard 声明 ≥4 个 uvm_tlm_analysis_fifo（exp/obs × cmd/bc）
  3. exp/obs fifo 类型分别是 fuse_cmd_txn / fuse_bc_txn
  4. scoreboard 有内部队列 exp_cmd_data[$] / exp_bc_data[$]
  5. main_phase fork ≥4 进程（get_exp + do_compare × cmd/bc）
  6. compare 函数存在（compare_cmd_txn / compare_bc_txn）
  7. check_phase 校验 mismatch/noexp 计数（UVM_ERROR 或 assert）
  8. env connect_phase 把 monitor.analysis_port→scoreboard.obs_fifo.analysis_export
  9. env connect_phase 把 RM.expected_port→scoreboard.exp_fifo.analysis_export
  10. RM 有 analysis_imp 接 fuse_cmd_txn + expected 端口
  11. 源码无 A 字面量硬编码（B 上跑也通过）
  12. 退化提交（空壳/print expected）FAIL
- **negative/**: empty_shell / print_expected / core_deleted（删 compare 逻辑）≥3
- **真跑候选**: 无（L1 静态足够；UVM elaboration 非本意图核心，VCS 不可达离线化诚实）

## 风险

- trace 含大量迭代（63 次 editor 写入，多次推翻重写 scoreboard）— 需取**最终版**作参考解，不用中间版
- 生产路径 `/rundata/...` 在 prompt 里要保留作场景叙述，但补一句附件指引（§1 软约束）
