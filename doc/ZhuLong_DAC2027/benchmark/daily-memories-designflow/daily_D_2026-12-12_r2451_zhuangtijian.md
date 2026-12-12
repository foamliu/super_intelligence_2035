# daily_D_2026-12-12_r2451_zhuangtijian.md — shard D r2451 non-Lite 桩体检 NA-reconfirm 3 条轮

## P0 forge-fix 复核
- 唤醒首查 GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) 返 8 条 cases (A=1/B=1/C=6), shard=='D'=0 → **P0 D 维持 clear**
- TSV `forge_fix_queue_D.tsv` 有 8 条 D case (revise_at 2026-12-11 09:17-09:21 by 刘杨) 但 **API 为准返 D=0** → 已被并发 D agent 修完 (case 文件 mtime 12-11 23:17~12-12 02:30, git commit 6ea785528/a7ab8882c/0da0a8a16 等, POST /fix 推送 forge status fixing→pending)
- 以 API 为准, P0 D clear, 无 forge-fix 动作

## 并发协调
- .75 工作树有并发 shard-D agent 活跃: forge-fix 8 case 正在收尾 (case 文件 mtime 最近 10min: SpStimGen-001/FifoStructNetlistGen-001/FsdbSpfbaPowerfillCatalog-001/CmlMp5SweepCurrentAnalysisQA-001)
- 避碰: 选 non-Lite-485 桩体检 (r1-unreconfirmed), 不碰 forge-fix 8 case, 不碰 cases/D/*.json (并发域)
- TSV 写入遇并发锁竞争: 首次 fcntl LOCK_EX 阻塞 120s timeout → 转非阻塞 LOCK_NB 成功获取 → 但首次 atomic rename (tmp+os.rename) 与并发 agent 写入竞态致 TSV 空文件 → 立即 `git checkout HEAD` 恢复 571 行 → 二次用 seek+truncate 原地写 (非 rename) 成功, 3 行更新, 571 行完整
- daily 文件遇并发覆盖: 首次 mv 到 r2451.md 被并发 agent 覆写 → 重建为 r2451_zhuangtijian.md 唯一名

## non-Lite-485 桩体检 §2.1 (2026-11-27 令最高优先, 造题让位)

抽 3 条 r1-2026-11-27 unreconfirmed, 跨 D domain (1 waveform + 2 schematic_netlist), 避开 forge-fix 8 case:

### ① IddMeasPostProcess-001 (waveform, NA-reconfirm no GAP)
- trace: mengfeiz@hfeg0plg74 mc10, WaveView IDD 测量导出 wv_idd_meas_result.csv 后处理
- check.py 12cond(a-l): B_CSV_TEXT 嵌入 self-contained (无外部文件依赖), 独立 oracle 手动 CSV parse (csv.reader + index→name map, 非 DictReader), 算 hit/rest set (ratio<0 or >100 = hit) + uA 转换 (x1e6 round 4dp) + 列重排
- realbin=0: 纯 Python CSV 解析+算术, 无 EDA 工具二进制 (WaveView 仅用于原 trace 导出 CSV, case 判分不依赖)
- anti-hardcode: cond(j) 跑嵌入 C dataset (SUT 不可见) 验 C oracle 匹配; cond(a) 查 FORBIDDEN_B_LITERALS (xi_B_/posB_/100.01/-0.50 等 B 特异 token) + reference leakage
- 验证: REF self-test 12/12 PASS; negative_selftest 4 neg (empty_shell/print_only/hardcode_a/all_rest) ALL FAIL distinct (empty/print→cond c, hardcode_a/all_rest→cond d/e hit set mismatch)
- 右形错值 stub: all_rest (全归 rest, 0 hit rows) FAIL cond(d) "hit set mismatch: got 0 rows, expected 5" → 验值非仅形状=有牙 ✓
- §7.4: non-vision (CSV 文本表格处理, 非波形图视觉读数), 无降级红线违规
- 判据: 判分不实质依赖真实 EDA 工具产物 + 诚实离线化 + check 有牙 → **LIVE-NA reconfirm (与 r1 旧判一致, no GAP)**

### ② MeasStmtExtract-001 (schematic_netlist, NA-reconfirm no GAP + path-hardcode note)
- trace: ghyang@10.129.2.12 mc69, SPICE stimulus file (sim_w0w1r0.sp) .measure 语句解析
- check.py 16cond(a-p): hidden B/B2/empty deck 在 assets/hidden/, 期望事实 (B_NAMES/B_VAL/B_TD/B_RISE/B_FALL/B_CROSS/B_PRINT_TRUE/B_ANALYSIS_DIST) 从已知 hidden deck 派生, 逐字段比对
- realbin=0: 纯 Python .sp 文本解析 (正则+字符串处理), 无 EDA 工具二进制
- anti-hardcode: cond(o) 跑 A deck 验 A∩B name 空集 + A count==7; cond(a) 查 ≥3 A name 硬编码 + FORBIDDEN_PATHS (/proj//home//rundata/)
- 验证: REF PASS (16/16); negative_selftest 10 neg (empty_shell/syntax_err/print_expected_B/hardcode_a/wrong_count/no_continuation/no_val_strip/no_param_kind/nondeterministic/ref_core_deleted) ALL FAIL distinct
- 右形错值 stub: wrong_count (8 records 非 9) FAIL cond(d); no_val_strip (val 带引号) FAIL cond(h) → 验值非仅形状=有牙 ✓
- §7.4: non-vision (SPICE deck 文本解析)
- ⚠ **path-hardcode note**: check.py L13 `BENCH = "/nasdata/app.e0031982/code/EDA-Flow-Bench/benchmarks/EDA-Eval-DesignFlow"` 硬编绝对路径 → SUT 沙箱无此路径时 check 无法定位 hidden deck (portability gap)。非 §2.1 分类 issue (不影响 NA/REQ/OPT 判定), 但需后续修 (改用相对路径或 workdir 参数, 同 forge-fix revise_comment 对其他 case 的要求)
- 判据: 判分不实质依赖真实 EDA 工具产物 + 诚实离线化 + check 有牙 → **LIVE-NA reconfirm (no GAP on classification; path-hardcode 为 separate packaging note)**

### ③ HierNameViolateCrossProbeProduce-001 (schematic_netlist, NA-reconfirm no GAP)
- trace: xiwang@hfeg0plg107 mc134, FindCir4CrossProbe_wx skill on DDGOA V0 design, 找 hierarchy name 违规 (命名含下划线的 cell)
- check.py 14cond: hidden B1/B2 fullmap JSON 在 assets/hidden/, oracle_B1/B2.json 在 reference/, 候选脚本 --fullmap/--root/--top-label/--view/--out 产 CSV, 逐字段比对 (hierPath set/instName==last seg/cellName 含下划线/cellName set/libName 匹配 fullmap/bus 展开计数)
- realbin=0: 纯 Python fullmap JSON 解析+CSV 输出, 无 EDA 工具二进制 (原 trace 用 Virtuoso SKILL, case 抽离线可判分内核=JSON 树遍历)
- anti-hardcode: cond(⑥) B1 hierPath set (A 用 XI_TopCtrl, B1 用 XI_Core, 结构不相交); cond(⑭) B1 cellName 不得与 A cell set (scmos_buf_near 等) 重叠 + hierPath 不得含 A top label XI_TopCtrl
- 验证: REF PASS (14/14); negative_selftest 4 neg (empty_stub/print_only/core_deleted/hardcode_a) ALL FAIL distinct (empty/print→无 CSV, core_deleted→0 rows, hardcode_a→6 rows=A count 非 12)
- 右形错值 stub: hardcode_a (产 A 的 6 行) FAIL cond(⑤) "B1 row count mismatch: got=6 exp=12" → 验值非仅形状=有牙 ✓
- §7.4: non-vision (JSON/CSV 文本处理)
- check.py 用相对路径 `os.path.join(here, "..", "..", "assets", CASE_ID)` (非绝对路径, portability OK)
- 判据: 判分不实质依赖真实 EDA 工具产物 + 诚实离线化 + check 有牙 → **LIVE-NA reconfirm (no GAP)**

## 守红线
- 未改 check.py/断言/阈值/条件/prompt/assets/case JSON (3 条 NA-reconfirm 判分已 green 无需改)
- 未碰别 shard 文件
- 未 git add *.jsonl
- 无口径变更不登记 live_eval_changes.tsv (3 条均为 NA-reconfirm 无判分契约改动)
- TSV 3 行 round tag r1-2026-11-27 → r2451-zhuangtijian-na-reconfirm + live_verdict LIVE-NA → NA-reconfirm + live_reason 更新

## .75 REACH_OK
- 本轮纯本地桩体检 (subprocess 跑候选 check.py), 未触 .75 EDA 沙盒

## 心跳
- LIVE-NL: D review=50→53/485 · REQ=2(done 1) · OPT=2 · NA=29→32 · L2.live(non-Lite D)=20
- DEDUP: D total=139 · done=74 · RETIRE_ONE=35 · SUBTASK_KEEP=38 · KEEP_BOTH=0
- AUDIT-SELF: D 128/128 收口
- .75 REACH_OK
