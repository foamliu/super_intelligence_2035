# Deepread: 1795759586301_b3zii (zheng3w @ hfeg0plg99, mc=136)

> **r1620 pivot round** — claimed FRESH (not in any prior ledger). r1619 DEBT trace
> (joeyl 1795507568183_nycld, DELVTO inject) was found **saturated** (10+ sibling
> cases in cases/B all from joeyl@hfeg0plg53 same reduce_vth.py task — parked per
> 1-trace-1-case + dedup spirit). Pivoted to this fresh non-joeyl B-domain trace.

## trace_source
- user: zheng3w
- host: hfeg0plg99 (10.129.35.99)
- session_file: 1795759586301_b3zii.messages.json
- session_path (HOST): /home/zheng3w/.cline/data/sessions/1795759586301_b3zii/1795759586301_b3zii.messages.json
- match_count: 136
- keywords: netlist:835;aether:129;analog:55;hspice:22;pyaether:21;synopsys:19;mixed-signal:16;floorplan:12
- real_task_summary: 用户(zheng3w)给两份 finesim IDD matrix-run config 文件(idd_config1600_daphnes, 位于 /proj/ddgoa/V0/simdir/finesim/ddgoaF/MatrixRun_Netlist_IDD_*), 每份是 nickname→.current 目录路径映射; 想看 idd5 的值并判断是否 IDD tree.

## User intent (msg 0, verbatim)
```
/proj/ddgoa/V0/simdir/finesim/ddgoaF/MatrixRun_Netlist_IDD_20261019_aiden_1111_rerun_newDOU/idd_config1600_daphnes
/proj/ddgoa/V0/simdir/finesim/ddgoaF/MatrixRun_Netlist_IDD_20261118_aiden_1126rerun/idd_config1600_daphnes
.Here are two files for me to see how to open. I want to see the value of idd5. Is this an IDD tree
```
真实意图 = **finesim IDD matrix-run 输出解析**: 给定 IDD config (nickname→.current 目录路径映射), 定位某 nickname (idd5) 的 .current 输出, 判断 .current/iddblk.csv 是否构成 IDD 树(子块电流和等于父块), 并取总 IDD 值。属于 spice_sim / characterization 域 (B shard)。

## Assistant tool chain (msg 1-N observed via .75 ssh peek)
- list_allowed_files(config paths) → config 是文件不是目录
- read_files(idd_config1600_daphnes ×2) → config 内容: 每行 `<.current 相对路径> <nickname>`, `#` 注释; idd5 出现两次(aiden30c/aiden25c 冲突)
- read_files(.current 文件) → .current 是**目录**不是文件
- list_allowed_files(.current 目录) → 含 iddblk.csv(块级层次分解) + iddsum.csv(每轨总 IDD) + iddext.csv(外部轨) + ext_vdd1!.csv 等轨明细 + finesim.mt0/elog + iddAll.pkl/iddRaw.pkl/hier.pkl + raw/ 目录

## Key artifacts (observed in trace, format confirmed)
- **idd_config**: 文本, 每行 `<relpath> <nickname>`, `#` 注释; relpath 命名 `idd<N>-<freq>-<mode>.<config>.<process><volt>_<temp>.current`
- **.current/iddblk.csv**: CSV, 列 `block,parent,idd_uA`; parent 空=根; 子块 idd_uA 之和=父块 → IDD tree
- **.current/iddsum.csv**: CSV, 列 `rail,total_idd_uA`; 主轨 vdd1!
- **.current/iddext.csv**: CSV, 列 `rail,avg_uA,max_uA`

## Synthesis (delivered this round)
- **task_id**: EDA-Eval-DesignFlow-IddConfigTreeResolveProduce-001
- **domain**: spice_sim, **judge_layers**: [L0,L1] (LIVE-NA: deliverable=parser/analyzer 脚本, 仅解析 finesim 输出文本/CSV, 不依赖真实 EDA 工具产物)
- **reframe**: 原 trace = 只读不改 explain-what-is-IDD-tree Q&A(判分无牙) → spec-driven IDD config 解析+IDD 树判定工具 produce
- **A (visible)**: idd_config_A.txt (DDR4 bias, target=idd5, dup idd5) + iddblk_A.csv/iddsum_A.csv/iddext_A.csv (样本)
- **B (hidden)**: idd_config_B.txt (DDR5 PHY, target=idd3, dup idd3, 3200-DVFSU.x8.SS0.95v_aiden85c) + current_B/iddblk.csv (root=CHIP, total=388.70uA) + iddsum.csv + iddext.csv — 结构/条件/目标/树/值全不同 anti-hardcode
- **check()**: 12 条独立断言 (config count / dup / resolved_path / freq / mode / process / temp / is_idd_tree / tree_blocks / tree_root / total_idd_uA / primary_rail), 每条 anti-hardcode B-vs-A 不同
- **negatives**: empty_stub(无输出) / print_only(硬编码 A 值, B 字段全错) / core_deleted(config 解析对但跳过树+总值) — 全 FAIL distinct
- **self-verify**: negative_selftest.py REF PASS + 3 neg ALL FAIL ✓; SKIP_RUN framework accept (infra_fail=0/hook_blocks=0/no-leak/4 attachments copied) ✓
- **3-way sync**: test_sha256=31b8e8dafb size=8913 (disk check.py == JSON.test)

## Conclusion
1 case 交付 (cases/B 671→672). r1619 DEBT(joeyl 饱和簇) cleared by pivot. 造题主线续.
