# daily_D_2026-12-12_r2456_net2fsdb_na_reconfirm.md

**Round**: r2456 (shard D) · **Date**: 2026-12-12 ~14:16
**Mode**: non-Lite-485 桩体检 NA-reconfirm, stand-down (concurrency avoidance)
**Trigger**: 2026-11-27 用户令 non-Lite-485 实跑评估改造 (最高优先)

## 唤醒首查 P0 forge-fix
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) → 返 4 条 cases 全 shard A(1)/C(3), **shard=='D'=0** → P0 维持 clear, 无 forge-fix 动作。
- TSV forge_fix_queue_D.tsv 5 行(12-08 03:04 快照)滞后, 以 API 为准 (r2410-r2418b 已修完 pending→closed)。
- 复核与 r2455 header 一致 (D=0)。

## 并发态势 (避碰决策依据)
- 工作树: 仅 C shard 文件 M (C agent 处理 forge-fix C cases), cases/D 无 in-flight 修改。
- 共享 TSV mtime: live_eval_changes.tsv 14:14 (2 min 前), live_eval_review_nonlite_D.tsv 13:45 — **active concurrent D agent 写入中** (r2454/r2455 daily 已存在, GAP-FIX + cross-verify 活跃)。
- MEMORY_D.md = **148KB (4.6× 超 32KB 红线)** — 严重体积违规, 归档需整体重写, 与并发 appender 冲突 → 本轮不归档, 仅 flag。
- r2425 §6 止损: mc≥5 fresh 池饱和, 不造题。
- 决策: 按 r2447/r2453 stand-down 只读模式, 选 1 条 r1-stale-NA waveform 桩体检, **不写共享 TSV (tag 推迟), 不改 check.py/case JSON (NA-reconfirm no GAP), 不登记 live_eval_changes, 不提交 EDA-Flow-Bench 仓**。

## 选料
- 从 nonlite TSV (571 行) 筛 r1-2026-11-27 LIVE-NA waveform 域未 reconfirm:
  - 排除 r2453 已做 (WvDisplaySignalInWv-001, WvProbeReuseGuideQA-001, TSV 未更新但 MEMORY 已记)。
  - 选 **Net2FsdbPathMapProduce-001** (round=r1-2026-11-27 only, LIVE-NA, L0,L1 in TSV)。
- trace: harrywu@hfeg0plg72, sess 1794897186406_v53bg, mc=286 (高命中), real task=python 可视化工具根据 Netlist+FSDB 波形逆向追踪信号链, 导出 net2fsdb.py (Netlist↔FSDB 信号 path 映射)。

## 桩体检 (判分有牙验证)
**Case JSON metadata**: domain=waveform, judge_layers=[L1,L2.live], k_check=19, k_rationale=19, test_sha8=55a484d6, test_rationale="19 条断言：①…⑲…" (逐条清单完整)。

**check.py 结构** (730 行):
- `_check_static_impl` (L386): 15 static conds (a-o), return True / raise AssertionError per cond
  - a zip 含 net2fsdb.py / b py_compile / c hidden B 就位 / d run ok no traceback/ERROR / e 14 查询齐全无重 / f addr schema xi_+dotted / **g 14 查询地址与独立 oracle EXPECTED_B(_gt 重算自 B)逐条精确匹配 (核心正确性牙)** / h 透传剥离 4 例 / i 停驱动层 4 例 / j 总线角标<0>保留 / k anti-hardcode B 输出零 A-only token / l anti-hardcode 源码零 A/B 字面量 / m 3-seed md5 确定性 / n 空 queries 优雅 / o zip 无泄漏
  - finally shutil.rmtree(tmp) **无 tempfile 泄漏** ✓
- `_check_live_impl` (L528): 4 live conds (p-s), env_skip fallback (sess None/HSPICE 缺失→env_skip 不阻塞静态)
  - p env_skip guard / q HSPICE@.75 elaborates judge-built LIVE-ONLY C deck (rc=0 **error) / **r MAIN 候选在 C 上跑→14 查询 match _gt(C) + C-only token present + A/B-only token absent (击败 dual A+B memoriser: C unseen Z-names→memoriser 发 A/B 或空→mismatch)** / s control corrupt C → HSPICE 必拒
- `check_static`/`check_live`/`check` 三层包装 (非侵入契约), check() return True or raise → **JUDGE_CONTRACT 合规** ✓

**验证 (纯本地, realbin=0, 未触 .75)**:
1. **negative_selftest.py**: REF PASS (15/15 static) + 3 neg ALL FAIL distinct:
   - negative_empty_shell → FAIL cond d_run_ok (stdout 空)
   - negative_print_expected → FAIL cond l_no_hardcode_src (源码硬编 A/B 字面量 XI_C/xi_chip/xi_core/…)
   - negative_deleted_core → FAIL cond g_exact_match (5 mismatches)
   - SELFTEST OK ✓
2. **right-shape-wrong-value stub** (本轮构造, /tmp/stub_wrong_value.py): 产 14 个合法 xi_-prefixed dotted 地址 (满足 schema cond f), 无硬编 A/B 字面量 (过 cond l 源码扫描), 但值由 query 名 md5 派生 (非真实 path trace) → **check_static FAIL cond g_exact_match (14 mismatches)** ✓ 证核心牙独立可失败, 非仅形状校验 = **判分有牙** ✓

## §7.4 造题红线第 1 条 (看图降级) 检查
- deliverable = net2fsdb.py (Netlist .sp 文本 + queries .txt → tab 分隔 query→address 映射)
- check 跑候选 subprocess on hidden B (netlist_B.sp 文本 + queries_B.txt), 验文本输出, **无波形图/FSDB 二进制视觉读数**
- real_task_summary 确认: "解析>8000 subckts, reverse_trace + 多输入判决" — 纯 netlist 文本解析
- domain=waveform 源自 trace 上下文 (FSDB 波形信号追踪), 但交付/判分均文本路径解析
- **§7.4 PASS (非 vision, 文本解析, 无看图降级红线)** ✓

## 分类再确认 (口径观察, TSV 推迟)
- TSV r1 verdict: LIVE-NA / judge_layers_now=L0,L1
- Case JSON 实际: judge_layers=[L1,L2.live], check_live 真 HSPICE@.75 (cond r 击败 dual memoriser on unseen C)
- **r1 LIVE-NA 为 stale 误判** (case 已升 L2.live 或 r1 漏读 check_live) → 实际 **LIVE-REQ** (live cond r 实质依赖 .75 HSPICE 产物, 非纯可选增强: static 虽有牙 cond g, 但 cond r 在未见 C 上验泛化性, 是真判分需求)
- 本轮 TSV 不更新 (并发避碰), classification correction 推迟下轮并发清时补写。

## 桩体检结论
**NA-reconfirm → REQ-reconfirm (classification correction deferred), NO GAP**:
- 判分有牙 ✓ (REF PASS + 3 neg FAIL distinct + right-shape-wrong-value stub FAIL cond g)
- §7.4 PASS ✓ (文本解析非看图)
- 契约合规 ✓ (return True / raise)
- 无 tempfile 泄漏 ✓ (finally rmtree)
- k_check=19=k_rationale ✓
- case JSON/check.py **无需改动** (已 well-formed)

## 守红线
- 未改 check.py / 断言 / 阈值 / 条件 / 题面 / assets / hidden
- 未碰别 shard case
- 未写共享 TSV (live_eval_review_nonlite_D / live_eval_changes / case_dedup_verdict_D) — 并发避碰
- 未 git add *.jsonl
- 未提交 EDA-Flow-Bench 仓 (无 case 改动)
- .75 本轮未触 (纯本地 subprocess 桩体检)

## 治理 flag (下轮并发清时处理)
1. ⚠️ **MEMORY_D.md = 148KB (4.6× 超 32KB 红线)** — 严重体积违规, 多轮未归档。归档需整体重写搬 ARCHIVE_OPERATOR_DESIGNFLOW_D.md, 与并发 appender 冲突。建议: 并发清空窗口期 (无 D agent 活跃) 一次性归档 r2440 前流水。
2. ⚠️ Net2FsdbPathMapProduce-001 TSV classification (LIVE-NA→LIVE-REQ) 推迟补写。
3. non-Lite-485 review 进度: 57→58/485 (r2455 header 57, 本轮 +1 reconfirmed).

## 收尾
- WAITING: 0 · DEBT: 0
- 提交: super_intelligence_2035 main (daily + MEMORY 1 行), 不提交 EDA-Flow-Bench (无 case 改动)
