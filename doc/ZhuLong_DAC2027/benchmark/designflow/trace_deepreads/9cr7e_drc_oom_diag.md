# deepread: 9cr7e — Calibre DRC exit-137 OOM 诊断

- **trace**: `1795520783905_9cr7e.messages.json` (cuij@hfhds201, mc18, drc:79/aether:68/calibre:43/floorplan:10)
- **size**: 11 msgs, ~本机持久
- **领域**: physical_verify (C)

## 用户意图
用户 cuij 粘贴一段 Calibre DRC 运行失败日志（Array16G_PSD0/genPowerFill）问「这段 drc 报错是什么原因」。日志含：
- `Pseudo HDB execution failure` / `DRC_ABORT`
- `Drc_Pipe_stream::read_bytes() : Failed read() Connection reset by peer`
- `_cluster.master_: line 81: 61162 Killed`
- `calibre -drc -hier -turbo 32 -turbo_litho -hyper -nowait -E ...rule_.svrf ...rule_`
- `*** Calibre finished with Exit Code: 137 ***`

随后追加 LSF 作业结算单：Job 4373641, 32 task on 32*hfeg0pfn015, `select[ncpus>=32 && maxmem>=0]`, exit 137, MAX MEM 61.9 GB, MEM Efficiency 0.00%。

## agent 诊断
- exit 137 = 128+9 = SIGKILL
- `Killed` = Linux OOM Killer
- Connection reset / Pseudo HDB failure = 次生症状（计算进程被杀后流通道对端断开）
- 61.9 GB 峰值内存 + `-turbo 32 -turbo_litho -hyper -hier` 内存放大 + `maxmem>=0`（不预留内存）→ 节点 OOM
- MEM Efficiency 0.00% 因分配内存=0

## reframe
debug-Q&A → script-deliverable：`drc_fail_diag.py <drc_run_log> <lsf_acct> <out_json>` 解析日志+结算单输出结构化诊断 JSON。
- root_cause 分类：OOM_KILL（137+Killed+高内存）/ RULE_ERROR（SVRF 解析失败 exit 1）/ JOB_TERMINATED / CRASH / UNKNOWN
- hidden-B：不同失败模式（SVRF 规则解析错误 exit 1，低内存 4.7GB，有 maxmem>=16000 预留），防硬编码 OOM 答案
- LIVE-NA judge_layers=[L0,L1]：纯 Python 解析，无需真跑 Calibre

## 双查重
- git ls-files cases/ 无 9cr7e
- grep cases/ 无 9cr7e
- ledger 0 命中（claim 前）

## 牙口
- 16 断言：B(规则错误) 12 条 + A(OOM) 4 条
- §4.9 trio（empty/printonly/core_deleted）全 FAIL
- 3 neg（naive_stub/always_oom/printonly）全 FAIL
