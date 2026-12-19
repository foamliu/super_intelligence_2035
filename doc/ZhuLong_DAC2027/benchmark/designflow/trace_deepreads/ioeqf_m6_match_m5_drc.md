# trace_deepread: ioeqf — M6 MATCH / M5 drawing Calibre SVRF DRC 覆盖检查

- **session**: `1795673693903_ioeqf` · user `ytian` · host `hfeg0pkn005` · mc=602
- **provider/model**: cxmt-deepseek-flash / deepseek-v4-flash
- **cwd**: `/ai_sandbox/ddgoa/V0/agentdir/ytian` · interactive · 360 msgs · 1.5MB
- **时间跨度**: 2026-11-26 ~ 2026-12-02 (completed)

## 用户真实意图（3 段递进）

1. **首问**：「帮我写一条DRC，检查M6 match layer下面存在M5 drawing layer」——即凡有 M6 MATCH 处，下方必须有 M5 drawing 覆盖。
2. **优化**：「优化DRC的写法，报错只highlight出交叠的部分，并用DDGOA_TEST/DDGOA_TEST这个layout run一下DRC」——要求违规 marker 精确到未覆盖区域，不要整块 M6 报错；并要求在测试 layout 上实跑验证。
3. **修错+对齐参考**：用户连续贴报错（INP7 `DRC CHECK` 关键字错、SYN1 `103:0` 冒号语法错），并提供参考规则文件 `/apps/imctf/cad/runset/ddgoa/v0/current/calibreDRC.rule` 要求按其 `LAYER MAP ... DATATYPE ...` 约定重写。

## 关键事实

- **层映射**（从项目 layer.map 确认）：M5 drawing=103:0, M5 MATCH=103:27, M6 drawing=551:0, M6 MATCH=551:27。
- **几何语义**：violation = M6_MATCH NOT M5_drawing（M6 MATCH 减去 M5 drawing，只保留未覆盖部分）。
- **SVRF 语法坑**：①不支持 `103:0` 冒号，须 `LAYER MAP 103 DATATYPE 0 <n>` + `LAYER <name> <n>`；②无 `DRC CHECK` 关键字，rule block 用 `{ @ 注释 ... COPY }`。
- **Calibre 不可跑**：沙盒 shell-runner 强制 `VCO=aok`，与 Calibre 需要的 `VCO=aoi` 冲突，无法覆盖；agent 最终改用 GDS+几何计算验证违规区域（生成测试 GDS，用 Python 算 M6 NOT M5）。
- **测试 layout**：DDGOA_TEST 库的 M6_TEST cell；agent 另用 Python 生成精简 GDS（1 PASS + 2 VIOLATION 场景）。

## 合成的 case

- **case_id**: EDA-Eval-DesignFlow-M6MatchM5CoverageDrc-001
- **domain**: physical_verify · **tier**: L1（离线 Python 复刻 GDS 几何 + SVRF 规则书写）
- **交付**: submit.zip = M6_drc.svrf + verify_violations.py（解析 GDS 计算 M6 NOT M5 违规区域）
- **A（可见）**: m6_test_a.gds（3 M6 矩形 over 1 M5 矩形，违规 2 区域/面积 37）
- **B（隐藏）**: m6_test_b.gds（4 M6 over 2 M5，违规 3/140）、m6_test_b2.gds（3 M6 over 1 M5，违规 2/235）
- **判分**: 10 条独立断言（SVRF 层定义×2、NOT 布尔方向、rule block、verify 编译+跑 B/B2 面积&计数，反硬编 A≠B≠B2）
- **三假 FAIL**: empty_shell/print_expected/core_deleted 全 FAIL distinct
