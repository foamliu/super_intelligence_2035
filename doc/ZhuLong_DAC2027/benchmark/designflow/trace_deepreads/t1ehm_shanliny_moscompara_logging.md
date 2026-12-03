# t1ehm 深读 — shanliny mos_compara.py 运行时日志 + 输出格式改造

## trace 元信息
- session: `1795480783937_t1ehm` (shanliny@hfeg0pkn002, mc247, spice_sim, B-domain)
- size 1.1MB / 300 msgs / 151 genuine user msgs (含大量 tool_result-only 轮)
- 已 claim → ledger (r1742). sibling: 无 (shanliny 首次入 ledger, 新用户)
- .75 可达已验 (open_session/run_commands/ssh/scp hfeg0pkn002 全 OK, B-r1742 session)

## 用户真实意图 (produce 型, 便携 [L0,L1])
shanliny 要给 `mos_compara.py` (MOS 前仿/后仿参数对比 & 寄生贡献分析工具, 自包含 Python, 1954 行/77KB) 加两项改造:
1. **运行时 step-by-step log**: "加上运行时输出log文件，要求能够运行一步将那一步输出为log" — 每执行一步把该步输出到 log 文件.
2. **--output-format 选项** (@269): "可以选择输出xlsx还是输出三份txt文件对应三张表，亦或是两者都要" — xlsx / txt(3 份对应 3 张表) / both, 默认 (@291 问 "不加 --output-format 默认是什么" → 默认 xlsx).
3. 附带: bug 修复 (从 mos_compara_run.log 读错因在 /home 修), 备份习惯 (.py.bak), python 精确修改.

核心交付 = 改造后的 mos_compara.py (logging + --output-format + bug fix).

## 便携性评估 ✅ [L0,L1]
- mos_compara.py 自包含: `re`/标准库, SPICE 值解析 (`spice()` regex + SCALE 后缀字典), DSPF 晶体管 discover, .netlist 生成, 对比/分析. **无 PDK/真 hspice/aether 依赖** (生成网表但不跑仿真, compare 步骤 "待接入 FineSim").
- 原始文件可取: `/home/shanliny/mos_compara.py.bak` (77695B, ver2 原版, 已 scp 到 .75 workdir r1742, 1954 行). ver3 路径 `/proj/train/.../mos_compara_ver3/mos_compara.py` 权限拒绝 — 参考解须从 session 25 个 editor diff 重建.
- 测试输入: 合成小型 DSPF 片段 (subckt + MOS 实例 + 寄生) 即可驱动 discover/generate, 不需真实 DSPF.

## 资产实取 (r1742 已完成)
- 原始 mos_compara.py (.bak) = 输入 A, 已取 (77695B/1954 行, `/home/shanliny/mos_compara.py.bak` 经 .75 ssh cat 取得).
- session 文件 `1795480783937_t1ehm.messages.json` 已 scp 到 .75 workdir (1.1MB), 含 25 个 editor diff (cumulative = 参考解).

## 合成预案 (r1743 兑现)
**case: EDA-Eval-DesignFlow-MosComparaLogFormatProduce-001** (spice_sim [L0,L1])
- **输入 A** = mos_compara.py 原版 (.bak). prompt: 真实场景 (shanliny 加运行时 step log + --output-format xlsx/txt/both 默认 xlsx + 修 run.log 报的错), 路径指引附件.
- **参考解** = 原版 + 从 session editor diff 重建的改造 (logging + output-format + bugfix). r1743 从 session 提取 25 个 editor diff 累加应用到 .bak 得到.
- **hidden B** = 改造后脚本用隐藏 DSPF 输入跑, 断言: log 文件存在 + 含每个 step 标记 + --output-format txt 产 3 个 txt (3 张表) + --output-format both 产 xlsx+3txt + 默认产 xlsx + bug 修复点 (具体从 run.log 错误定, 如 SPICE 值解析边界).
- **check.py ≥10 断言**: a-h 静态 AST (logging setup/logging.getLogger 或 FileHandler/step 日志 write/--output-format argparse choices [xlsx,txt,both]/default xlsx/3-table 拆分逻辑/bugfix 点) + i-j 动态隐藏 B (run candidate on hidden DSPF: log 文件生成 + step 标记齐全 + --output-format txt→3 文件 + 数值与参考 rel_tol 一致).
- **negatives**: neg_empty_shell (无 logging 无 flag) / neg_print_only (只 print 期望) / neg_no_step_log (有 logging 但不逐步输出) / neg_format_ignored (--output-format 不生效恒产 xlsx).
- **非侵入契约**: _check_static_impl + check_static + check_dynamic + check 兼容, judge_layers=[L0,L1], return True/False.
- sibling 声明: shanliny 新用户, 无 sibling.

## r1742 结论
deep-read 完成, 资产 (原版 .bak) 已取, 合成预案清晰. **DEBT=1, 待 r1743 兑现** (从 session 25 editor diff 重建参考解 + 合成 hidden DSPF + check.py + 自验 ALL GREEN + mark t1ehm → case).
