# daily D · 2026-12-13 · r2510 · §4.4 negative_selftest 抽查 BusNameBitExpandProduce-001

## 唤醒首查（P0 forge-fix）
- `GET http://10.251.36.15:8890/api/fixing` (Bearer forge-agent-2026) → 1 条 case，shard A（SdcUnitPsFix-001, pnr_signoff, revise 2026-12-11 06:01）。
- `shard == 'D'` 过滤 → 0 条。**P0 维持 clear，无 forge-fix 动作。**
- `designflow/forge_fix_queue_D.tsv` 为 21:00 cron 快照，含 12-08 旧 D 条目（r2448 已修完回推），属 stale，以 API 为准。

## .75 可达性实测（铁律2 · 第50轮）
- `tools.eda_flow.list_files({dir:"/home/t0002965/log"})` → 133400ms elapsed，error_log = `timeout (600s) talking to sandbox at http://10.129.32.75:8670/v1/list_files`。
- 连续 r2460–r2510（50 轮）infra-block。记 `infra`（非能力结论），造题/non-lite realbin 不可行 → 降级下轮重试。
- r2425 §6 止损维持不造题（新 case 需 .75 ssh 698 机取 trace；r2496 已交叉验证 674 非-case deepreads 全属别 shard，D 无可合成积压，止损正当）。

## 本轮主产出：§4.4 negative_selftest 抽查
**case**: `BusNameBitExpandProduce-001`（active D, schematic_netlist, k=17, judge_layers=[L1]）
**trace_source**: user=shaoli, host=hfeg0pkn001, session=1792480087723_19koz.messages.json, mc=177。用户查 pyAether 把 bus 名拆单 bit 的 API（dbGetBitName/dbGetNameNumBit/dbGetMemName），造 bus_name_expander.py。

### 验证项
1. **判分契约合规**：`check.py` `return ok`（bool True/False）✓。
2. **test_rationale 断言清单**：`17 条断言：①…⑰…`，k=17。check.py 唯一 assert 名 = 17（B_exit0/B_json_keys/B_dir_created/B_dir_name_today/B_expanded_txt_exists/B_total_bits/B_total_specs/B_expanded_txt_exact/B_desc_order/B_asc_order/B_scalar/B_single_bit/B_multi_spec/B2_exit0/B2_total_bits/B2_lcv_entries_exact/dir_exists_error）✓ 一致。
3. **negative_selftest.py 运行**（`python3 negative_selftest.py`，EXIT=0）：
   - `gold: PASS`（solve.py check() 返回 True）✓
   - `empty_shell.py: FAIL`（首败 B_exit0 + B_json_keys：空壳无输出）✓
   - `print_expected.py: FAIL`（首败 B_dir_created：只打印期望串不建 HBConn_<today> 目录）✓
   - `hardcode_a.py: FAIL`（首败 B_total_bits：硬编码 A 值无视 hidden B 输入，B 与 A 名字/位宽结构不相交）✓
   - 3/3 correctly FAIL，teeth 独立可区分，全保留 ✓

### 守红线
未改 check.py/断言/阈值/条件/prompt/assets/hidden；未碰别 shard；未 `git add *.jsonl`。

## 全 D 工作线状态
- DEDUP: CLOSED
- AUDIT-SELF: CLOSED
- anti-hardcode: GAP=0（696 case 审计）
- CONTRACT: P1+P2+P3 done
- LIVE-NL: review=570/570（仅 WaveCmosAvg45-001 待 .75 实跑）

## 体积
- MEMORY=32746B（32KB 限内，释体积归档 r2496/r2492/r2491b/r2491/r2490/r2489/r2488/r2487 详情到 ARCHIVE/daily）
- TASK=42KB（只读，不可改）
