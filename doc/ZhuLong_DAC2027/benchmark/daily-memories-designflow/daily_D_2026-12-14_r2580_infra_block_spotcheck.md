# daily_D r2580 · 2026-12-14 23:4x · infra-block 心跳轮 + §4.4 offline spot-check

## P0 forge-fix（最高优先，先做）
- `GET http://10.251.36.15:8890/api/fixing` → HTTP 200 返 `{"cases": []}`（空）
- D shard P0 维持 clear（自 r2449 起持续）
- `designflow/forge_fix_queue_D.tsv` 仅表头，无数据行（与 API 一致）

## .75 可达性（infra-block 判据）
- `eda_flow.open_session({task_id:"reach_r2580"})` → 134884ms 返回，但 `error_log` = "timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/open_session"
- 判定：.75 infra-block r119（自 r2462 起持续），EDA sandbox 后端 wedge
- 铁律 2 记 infra，非能力结论；本轮降级为 infra-block 心跳轮 + 离线 §4.4 spot-check

## §4.4 offline spot-check — CmdStrVcdAsciiDecodeProduce-001（waveform 域）
**case**：`benchmarks/EDA-Eval-DesignFlow/cases/D/EDA-Eval-DesignFlow-CmdStrVcdAsciiDecodeProduce-001.json`
**任务**：解析 VCD 里 128 位 `cmd_string[127:0]` 信号值变 → ASCII 命令时间线 CSV（start_ns,end_ns,dur_ns,ascii）。关键坑：simvisdbutil CSV 把 >64 位有效值渲染成 `*`，9-10 字符命令名（Des-Auto1/0_CAS_FAST）丢失，必须 VCD 逐位二进制解码还原。trace 真实（chuanqiz@hfeg0pnd001，LPDDR6 .trn 导出，mc=21）。

### check.py 14 断言（k=14，对齐 test_rationale ①-⑭）
1. submit.zip 含 .py 且 py_compile 通过
2. anti-hardcode：源码不含 B 硬编码字面量（B_NEEDLES = Des-Auto1/Des-Auto0/0_CAS_FAST/0_Act1/Act2/cmdstr_B/3001400000/...）
3. 候选在隐藏 B 上 exit0 + 产出 CSV
4. CSV 表头 == start_ns,end_ns,dur_ns,ascii
5. 行数 == B VCD 值变数（含初始 x）
6. 首行 ascii=="x" 且 start_ns==0.0
7. 末行 end_ns == B_END_PS/1000（3001400000/1000）
8. >64 位 gotcha：ascii 列至少含 {Des-Auto1, Des-Auto0, 0_CAS_FAST} 之一
9. 每行 dur_ns == end_ns-start_ns（tol 0.01）
10. 时间连续：start[i+1]==end[i]（tol 0.01）
11. 全列 ascii 与参考逐位解码逐行比对一致
12. 直方图：distinct 数 + Deselect 计数 + Des-Auto1 计数与参考一致
13. 跨输入 A 守卫：候选在可见 A 上 exit0+表头正确+行数==A 预期+首行 ascii=="x"
14. 退化提交由 negative_selftest 验证全 FAIL

### negative_selftest 结果（gold PASS + 4 neg 全 FAIL）
```
  ok:   reference_gold correctly PASSED
  ok:   print_only.py correctly FAILED (row count 1 != expected 38)        → 断言 ⑤
  ok:   empty_shell.py correctly FAILED (candidate did not produce output CSV on B)  → 断言 ③
  ok:   core_deleted.py correctly FAILED (>*64-bit gotcha: none of [...] present)    → 断言 ⑧
  ok:   hardcode_a.py correctly FAILED (row count 27 != expected 38)       → 断言 ⑤
ALL PASS: reference PASS + 4 negatives FAIL distinct
```
- §4.9 三假（empty_shell / print_only / core_deleted）全 FAIL ✓
- anti-hardcode：hardcode_a（硬编码 A 答案）FAIL @ 行数 27≠38 —— B 有 38 值变 vs A 27 值变，A/B 结构性不相交（非只换文件名），(m) A-run cross-input guard 有效
- (b) B-needle-literal 闸门：源码扫描 B 独有字面量（Des-Auto1/cmdstr_B/3001400000/...），B-only 硬编码会被断言 ② 击穿

### metadata-fix（只增不减，check.py 零改）
- `metadata.k_check` None → 14
- `metadata.k_rationale` None → 14
- 对齐 `test_rationale` 开头 "14 条断言" 与 check.py 实际 14 个独立条件
- check.py 未改：`test_sha256` 027f71a56e41d6092478c0d9afe3530af82cb292ff542d22962b44f4dd296853 == reference/check.py sha256（无 drift）
- judge_layers=[L1] 合规

### SKIP_RUN=1 deploy 自验
- workdir 建：attachments copied [cmdstr_A.vcd]
- workdir leak 自检通过（无 check.py/reference/hidden/hidden_manifest）
- verdict=FAIL 仅因 SKIP_RUN=1（cline 未产出），非判分问题；hook_blocks=0, infra_fail=0

## 收尾
- EDA-Flow-Bench commit 326fd1429（仅 D case 1 文件 +2 行，未碰其他 shard / jsonl / rnode 临时文件）
- MEMORY_DESIGNFLOW_D.md 顶部快照刷新 r2580 + 流水追加 1 行
- WAITING: 0

## 备注（DEBT，不在本轮处置）
- build_jsonl 报告若干 D case 缺 task_id（AsyncRiskResetWaiveGen-001 / DqBusStimulusGen-001 / FifoPvtCornerAudit-001 / PyDepGraphAudit-001 / SchemDesInvProduce-001 / SigHierTraceProduce-001 等）+ 2 处 D↔B cross-shard 碰撞（CompressNetlist / DumWLDeckExplainQA / MeasTranSamplerGen）+ A/ReleaseNoteEmptyFix-001 JSON parse error。这些是 pre-existing，不在本轮 spot-check 范围；未来轮次可单列处置（D 缺 task_id 是 D 责任，cross-shard 碰撞需协调对应 shard）。
