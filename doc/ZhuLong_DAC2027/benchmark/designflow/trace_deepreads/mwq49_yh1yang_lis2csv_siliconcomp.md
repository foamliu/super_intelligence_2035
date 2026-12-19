# 深读笔记 · mwq49 · yh1yang · lis2csv.py SiliconSmart characterization

**session**: `1796121243072_mwq49.messages.json` (yh1yang@hfeg0pkn002, mc=60, spice_sim/characterization)
**size**: 2.07 MB / 828 msgs / 437 user (19 genuine user text)
**claimed**: r1746 (2026-12-03). **DEBT=1, ETA r1747**.

## 真实任务（一句话）

用户给已有的 `lis2csv.py`（把 HSPICE/PrimeSim `.lis` 里 `.print` 结果块转 CSV），
让它处理 `siliconComp/nrvt` 与 `siliconComp/prvt` 两个 SiliconSmart characterization 输出目录，
期间发现并修复解析 bug + 按用户要求调整列结构。

## 数据源（.75 上持久，r1747 可重取）

- 脚本（最终版 365 行/14KB）：`hfeg0pkn002:/home/yh1yang/workspace/GL22_RO/siliconComp/lis2csv.py`
- nrvt 样本：`hfeg0pkn002:/home/yh1yang/workspace/GL22_RO/siliconComp/nrvt/a.lis` (7728 行) → `a.csv` (1309 行, 11 列)
- prvt 样本：`hfeg0pkn002:/home/yh1yang/workspace/GL22_RO/siliconComp/prvt/a.lis` (9753 行) → `a.csv` (1963 行)
- 取法：`ssh -o BatchMode=yes -o ConnectTimeout=8 hfeg0pkn002 'cat <path>' </dev/null > local`（注意 session 是目录格式时取 `<id>/<id>.messages.json`）

## .lis print 块版式（关键）

```
x

 vgs          current    current    current    current     <- 第1行: N 个变量名
              vvb        vvd        vvg        vvs         <- 第2行: N-1 个节点名（首列无节点名 = x 轴）
 -5.0000e-01  1.882e-09 -1.915e-09  5.617e-15  3.346e-11   <- 数据行: N 列空白分隔
 ...

y
```

- 一张子表 = 单独一行 `x` 开始、单独一行 `y` 结束。
- 一个 `.lis` 含多个 sweep（`*** parameter vbs = ... ***`）+ 多张子表（每次 `.print` 一张）+ `.alter` 块（`Opening plot unit=` / `file=output/a.paN` 标记）。
- 列名拼成 `var_node` 形式；但实际 nrvt/a.csv 表头是 `vgs,i(vvb),i(vvd),i(vvg),i(vvs),i(xnm.main),v(0),v(d),v(g),v(s),v(b)` —— 即 `current`→`i()`、`voltage`→`v()`、首列变量名原样（`vgs`）。r1747 须读 lis2csv.py 确认列名映射规则。

## 用户逐步要求（genuine user msgs 顺序）

- U0: 读 lis2csv.py，处理两个文件夹的结果
- U1: 用命令行工具看 `prvt/a.sw0` 数据
- U2: 找官方接口/命令行工具
- U3: 停下，总结工具访问方式（波形显示/导出）—— Q&A 部分
- U4: check 生成的 csv，似乎有问题，先检查别忙着改
- U5: 1.认可 2.确认 3.不加(多列) 4.去掉
- U6: **前面几列完全不需要，去掉 `file,run,analysis,parameter,tnom,temp,sweep,table`**
- U7: vg 每次扫描都一样，不需要占位空格，**一次扫描对应一个表**
- U8+: workspace/skill 相关（与核心交付无关）

## assistant 发现并修复的 bug（A50–A91）

1. **`.alter` 块未单独标识** → 曾加 `run` 列，但用户 U6 要求去掉 `run`；最终版 a.csv 表头**无 run/sweep/占位列**，只有数据列（`vgs,i(vvb),...,v(b)`）。
2. **`run` 编号跳号**：`Opening plot unit=` 行与 `file=...paN` 行都触发 `flush()` → run 计数被多加两次。修为只在真正进入新仿真块时加一。
3. **context 值（sweep/parameter）未正确绑定到 sweep 分组**：`convert()` 里 `ctx_values` 与实际 sweep 分组脱节。
4. **数值逐值校验**：assistant 写 `_verify_csv.py` 把 CSV 数值与 .lis 对应行逐一比对，全一致。

## 合成预案（r1747）· 便携 [L0,L1] produce 型

**case_id**: `EDA-Eval-DesignFlow-Lis2csvSweepMergeProduce-001`（spice_sim/characterization, judge_layers=[L0,L1]）

**输入 A**（SUT 可见）:
- `lis2csv_buggy.py` —— 在最终版基础上**回退三项修复**造 buggy：
  ① 重新引入 run-skip bug（`Opening plot unit=` 与 `file=...paN` 都 flush → run/sweep 计数跳号）
  ② 重新引入占位列（`file,run,analysis,parameter,tnom,temp,sweep,table` 全保留为空占位列）
  ③ context 值未绑定 sweep 分组（sweep 列值错位/全空）
- `sample_a.lis` —— nrvt/a.lis 的**裁剪版**（保留 2 个 sweep、含 `.alter` 块、3–4 张子表，~200 行），自包含纯文本
- `task_brief.md` —— 自然语言场景：yh1yang 的 SiliconSmart characterization 流程产出 .lis，需 lis2csv.py 正确转 CSV；明确列要求（去掉占位列、一次扫描一张表、数值与 .lis 一致）

**参考解** = 最终版 lis2csv.py（已取，14KB/365 行）裁剪到与 sample_a.lis 匹配的核心逻辑（parse_lis + convert + merge + 列名映射 + sweep/run 正确分组 + 无占位列）。

**隐藏 B**（不进 SUT 沙箱）: `sample_b.lis` —— 合成的不同 .lis（不同顶层 cell 名、不同 sweep 参数如 vbs=0/−0.9/−1.2、不同子表列数与节点名、不同数据值），防硬编码。B 与 A 在规模/取值/结构上均不同。

**check.py ≥10 断言**（a–f 静态 AST/正则 + g–l 动态隐藏 B）:
- a) `py_compile` buggy 改后脚本能编译
- b) 输出 CSV 表头**无** `file,run,analysis,parameter,tnom,temp,sweep,table` 任一占位列（正则否定）
- c) CSV 表头首列 = `vgs`（或 x 轴变量名）
- d) CSV 列名符合 `var_node` 或 `i()/v()` 映射规则（有 `i(` 或 `v(` 形式）
- e) 脚本含 `x`/`y` 块切分逻辑（`flush` 或等价）
- f) 脚本**无** run-skip bug 特征（不能在 `Opening plot unit=` 与 `file=...paN` 两处都 flush/计数）
- g) 隐藏 B 跑通退出 0 + 产 CSV
- h) CSV 行数 = B 中数据行总数（sweep×子表×点数），无丢行/重行
- i) CSV 数值与 sample_b.lis 逐值一致（解析 .lis 数据行，浮点比对容差 1e-9）
- j) 多 sweep 时 vgs 列在每个 sweep 内单调（扫描方向一致）
- k) 同一 sweep 的多张子表合并后列数 = 子表列名并集（缺失列留空）
- l) `.alter` 块边界正确（不同 .alter 的数据行不混入同一 sweep 组）

**4 neg** + `negative_selftest.py`:
- `empty_shell`（空脚本）→ FAIL
- `print_only`（只 echo 表头不解析）→ FAIL
- `keep_placeholder_cols`（保留占位列不删）→ FAIL（断言 b）
- `run_skip_unfixed`（run-skip bug 未修）→ FAIL（断言 f/h，行数错）

**自验**：`.75` 上 Python3 + 标准库（csv/re）即可跑，无第三方依赖。ref 跑 sample_b.lis → check_static + check_dynamic 双 PASS；4 neg 全 FAIL；negative_selftest exit 0。

**非侵入契约**：`check_static` + `check_dynamic` + `check` 兼容包装（return True/False）。`judge_layers=[L0,L1]`。

## 便携性结论

✅ 便携。纯 Python 解析 + 自包含 .lis 文本，无 PDK/真 hspice/生产路径依赖（sample .lis 作为附件提供）。trace 真实（yh1yang 真实 SiliconSmart characterization 流程），任务形态 = 用户真实意图（修脚本处理 characterization 输出）。

## 注意事项（r1747）

- 取 lis2csv.py 最终版后须**读懂列名映射**（current→i()、voltage→v()、首列原样）再回退 bug，避免造出的 buggy 版与参考解列名规则不一致。
- sample_a.lis 裁剪须保留 `.alter` 块与多 sweep 结构，否则断言 h/l 无牙。
- 隐藏 B 的 .lis 须手工合成（不能直接用 prvt/a.lis，因其可能与 A 同源被发现）；合成时确保数据行浮点格式与真实 .lis 一致（`-5.0000e-01` 风格）。
