# Daily D r2614 — IOSCSCellTypeAnalyzeProduce-001 synthesis (2026-12-15)

## 本轮交付
- **新 case 合成**: `EDA-Eval-DesignFlow-IOSCSCellTypeAnalyzeProduce-001` (schematic_netlist, L1)
- **DEBT 收口**: r2267 deepread y0ccg → r2614 合成交付
- **.75 infra-block 不阻碍**: L1 纯 stdlib Python 离线造题, 无需 .75 跳板

## trace source
- session: `1796203876166_y0ccg` (anquanz @ hfeg0pkn003, mc=357)
- 真实任务: 分析 DDR DRAM SPICE 网表 IOS/CS inv/nand/nor 计数 + L 值分布 + 复合单元硬编码
- deepread: `designflow/trace_deepreads/y0ccg_netlist_ios_cs_analyze.md`

## 交付件
- `cases/D/EDA-Eval-DesignFlow-IOSCSCellTypeAnalyzeProduce-001.json` (case JSON, 13 assertions)
- `assets/IOSCSCellTypeAnalyzeProduce-001/netlist_A.sp` (visible A: 9 defs/18 inst/36 MOS)
- `assets/IOSCSCellTypeAnalyzeProduce-001/hidden/netlist_B.sp` (hidden B: 11 defs/20 inst/42 MOS)
- `assets/IOSCSCellTypeAnalyzeProduce-001/hidden/hidden_manifest.json`
- `reference/EDA-Eval-DesignFlow-IOSCSCellTypeAnalyzeProduce-001/check.py` (13 conditions)
- `reference/EDA-Eval-DesignFlow-IOSCSCellTypeAnalyzeProduce-001/candidate_ref.py` (reference solution)
- `reference/EDA-Eval-DesignFlow-IOSCSCellTypeAnalyzeProduce-001/negative/{neg_print_only,neg_core_deleted,neg_hardcode_a}.py`
- `reference/EDA-Eval-DesignFlow-IOSCSCellTypeAnalyzeProduce-001/negative_selftest.py`

## 验证
- negative_selftest GREEN: ref PASS True + 3 neg 全 FAIL
- §4.9 三假: core_deleted→③, print_only→②, hardcode_a→②⑤ 全 FAIL
- anti-hardcode A∩B 结构性不相交 (A-only bufCSx32 instance / B-only bufCSx48+64 / bufCSx16 6vs4 MOS)
- SKIP_RUN=1 run_one.sh: workdir clean, leak 自检通过, attachments=netlist_A.sp
- sha consistency: check_sha256/test_sha256/k_check all match
- ledger DEBT cleared, live_eval_changes.tsv registered

## .75 状态
- infra-block r153 (open_session timeout 600s @:8670, 铁律2 记 infra, 非能力结论)
- P0 forge-fix shard D=0 (GET /api/fixing 返 2 cases 全 shard B)
