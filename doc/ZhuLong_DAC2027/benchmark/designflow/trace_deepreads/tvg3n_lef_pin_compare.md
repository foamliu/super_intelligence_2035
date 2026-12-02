# trace_deepread: 1794885930705_tvg3n (hktklin@hfeg0plg87, layout_virtuoso, mc=59)

## trace 摘要
- **用户/主机**: hktklin @ hfeg0plg87
- **session**: 1794885930705_tvg3n.messages.json (97KB, 39 msgs)
- **关键词**: .lef:116 / virtuoso:77 (C-domain layout_virtuoso)
- **真实任务**: 比对 `/proj/lacaa/TV1_FS_Virtuoso/workdir/hktklin/data/lef/` 下 `20261117/`(新) 与 `20261029/`(旧) 两个日期目录的同名 `.lef` 文件，检查每个 MACRO 的 `PIN <name>` 块的 `DIRECTION` 与 `USE` 两个属性是否一致。

## agent 行为
1. ls 两目录 → 找出同名文件 `CHLDO35HFS_TC1.lef` / `CHLDO35HFS_TC2.lef`
2. 写 `compare_lef.py`：正则解析 `PIN <name>` / `DIRECTION` / `USE`，比对同名 PIN
3. 首跑有变量遮蔽 bug（`dirA/dirB` 被 diff 循环 unpack 覆盖 → "[ONLY in INOUT]" 标签错乱），定位后修正
4. 结果：`RSV[0..2]` DIRECTION `INPUT`(新) vs `INOUT`(旧) 不一致（USE 均 SIGNAL 不变）；`TEST_VREF` 仅旧版存在（PIN 增减，非属性不一致）
5. 用户续令：把新版 RSV[0..2] 改回 INOUT 覆盖原文件 → 执行 fix_rsv.py + 备份 + 复跑比对验证一致

## 合成决策
- **case**: EDA-Eval-DesignFlow-LefPinDirUseCompare-001 (layout_virtuoso, L1, k15)
- **A/B hidden 契约适配**: 脚本型交付（写通用 LEF PIN 比对脚本），check 在隐藏 B/C 上复跑 → 完美适配 §4.1
- **A** (visible, trace-faithful): TC1/TC2 × 新旧，RSV[0..2] INPUT vs INOUT + TEST_VREF 仅旧版
- **B** (hidden): CLKBUF_X4 (CLK DIRECTION INPUT vs INOUT + CIN 仅旧版) / DFFRN_X2 (RN USE SIGNAL vs RESET + VSUPPLY 仅旧版) — 含 DIRECTION + USE 双类不一致
- **C** (anti-hardcode 3rd): M.lef P1 DIRECTION mismatch + P3 仅旧版
- **check.py k15**(a-o): ①zip存在 ②有.py ③可编译 ④B上合法JSON ⑤2同名文件含CLKBUF/DFFRN ⑥CLK DIRECTION不一致 ⑦CLK非USE误判 ⑧CIN仅旧版 ⑨RN USE不一致 ⑩RN非DIRECTION误判 ⑪VSUPPLY仅旧版 ⑫consistent_count正 ⑬五字段齐全 ⑭确定性 ⑮C上P1/P3检出(anti-hardcode)
- **自验全 PASS**: negative_selftest REF PASS + 3 neg 全 FAIL(empty_stub→d / print_fixed→e / core_deleted→f)，§4.9 trio 全 FAIL
- **P3 contract**: judge_layers=[L0,L1](纯 Python LEF 解析无真 EDA, LIVE-NA); k_check/k_rationale=15/15; check_sha256=test_sha256=a69378ef...
- **SKIP_RUN 框架自验**: build_jsonl C 733→734 ✓, attachments 5 文件复制 ✓, workdir leak 自检通过 ✓, verdict=FAIL(SKIP_RUN 预期) infra_fail=0 hook_blocks=0 ✓
