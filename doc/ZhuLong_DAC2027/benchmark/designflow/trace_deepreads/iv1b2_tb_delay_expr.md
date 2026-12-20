# iv1b2 deepread — TB 延时常量表达式化审计

## trace 源
- session: 1795052037676_iv1b2.messages.json (wellesc@hfeg0plg17, mc260, 218 msgs, 532KB)
- domain: verification (Verilog cell-lib verifier 框架)
- fetched via .75 scp hfeg0plg17 (子目录 sessions/1795052037676_iv1b2/)

## 用户意图（4 轮问答）
1. **comb_wait 问**（msg1）: 用户给 3 行时序表问 `comb_wait` 能否去掉、加它的逻辑是什么。agent 查 verify_cell.py:583-584 发现 `comb_wait = (N+500)` 来自 cell 名 `dly<N>ps` 的命名约定，只在 comb 分支算第 2 采样点前的等待。xrun 实测证明 DUT 是惯性延迟链，窄脉冲被吞 → comb_wait 不能删，但应 max() 合并入 T_SETTLE。
2. **sample(k,1)/sample(k,2) 问**（msg138）: agent 解释同一 task，stg 只是 $display 标签，不参与判定。
3. **向量保持 vs 采样点**（msg148）: 用户观察"向量保持=1.5×T_SETTLE"。agent 分 3 类 cell（comb/clock/dly）算真实时间轴：comb 向量保持 = T_SETTLE + T_SETTLE/2 = 1.5×T_SETTLE；dly = max(N+500, 1.5×T_SETTLE)。
4. **常量→表达式重构**（msg168）: 用户要求把 `#(300)` 这类 Python 提前算好的常量延时改成 T_SETTLE 表达式（因用户生成 TB 后还想改 T_SETTLE rerun）。agent 改 verify_cell.py:
   - 新增 `localparam SETTLE_GAP = T_SETTLE/2;`
   - 新增 `localparam VEC_HOLD = (T_SETTLE > 1500) ? T_SETTLE + SETTLE_GAP : 1500;`（dly cell）
   - comb 分支 `#(%d)%_extra` → `#(SETTLE_GAP)`
   - dly 分支 `#(%d)%comb_wait` → `#(VEC_HOLD - T_SETTLE)`
   - xrun 编译验证 + 新旧逐行比对行为一致 + T_SETTLE 调大后 PASS 证明表达式有效
5. **1.0 同步**（msg204）: 用户问 1.0 同步没。agent 逐文件哈希比对 13 文件全一致，顺带删 vim swap 残留。

## 可复用子任务（造题内核）
"TB 延时常量表达式化审计器"：扫描 TB generator 源码，定位所有 `b("#(...)")` 延时语句，分类（expression / hardcoded_numeric / hardcoded_format），按分支（comb/dly/clk）建议 T_SETTLE 表达式替换 + 报告需补的 localparam（SETTLE_GAP/VEC_HOLD）。B 档 synthesized。

## A/B 差异维度
- T_SETTLE: 600(A) vs 900(B)
- dly cell nominal: 1000(A, 1 cell) vs 750+500(B, 2 cells)
- 硬编码 site 数: 2(A) vs 3(B)
- _extra: 300 vs 450; comb_wait: 1500 vs 1250/1000
- 总 site: 6(A) vs 8(B)
