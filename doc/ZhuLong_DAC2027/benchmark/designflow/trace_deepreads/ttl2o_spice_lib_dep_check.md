# Deepread: 1796284959340_ttl2o (yh1yang @ hfeg0pkn005, mc68, spice_sim)

- **session**: `1796284959340_ttl2o.messages.json` (subdir form: `sessions/<sid>/<sid>.messages.json`), 85 msgs / 403KB, 2026-12-03
- **user**: yh1yang (HSPICE 服务器 hfeg0pkn005, 22nm ull GL22_RO flow)
- **real task**: 检查 splitrun/test.sp 这个 HSPICE deck 的 `.lib` 依赖是否完整
- **deck** (splitter 生成, 10 行):
  ```
  .lib '~/lib/op.sp' basic
  .lib './corner.sp' top_ff
  .param sgm=3
  .temp 125
  .lib './dev.sp' d6
  .lib './tb.sp' ntn
  .print v(b) i(vv*) par(sgm)
  .end
  ```
- **agent 方法**: 逐层 read_files + list_allowed_files 核对
  - L1: `~/lib/op.sp` basic → op.sp 存在, `.lib basic...endl basic` 存在 ✓
  - L1: `./corner.sp` top_ff → corner.sp 存在, 但只有 `tt`/`ss`/`ff` 三段, **没有 top_ff** ❌(top_ff 是更深层 model.sp 的段名, 段名写错层)
  - L1: `./dev.sp` d6 → 存在, d6 块存在 (nlvt_ckt w=300n l=100n) ✓
  - L1: `./tb.sp` ntn → tb.sp 存在, 但只有 `tb_ptn`/`tb_ntn`/`tb_ptk`/`tb_ntk`, **没有 ntn** ❌
  - L2 递归: corner.sp 块内 `.lib '/apps/.../model.sp' top_tt/top_ss/top_ff` → model.sp symlink 可解析, `.lib top_ff...endl top_ff` 存在 ✓
  - L3: model.sp 内 `.lib 'topusage_...lib' ff_total_mos_moscap` → topusage lib 存在该段 ✓
  - L4: topusage 内 `.lib 'hlmc_...lib' ff_lvt` (d6 用 nlvt_ckt) → core lib 存在 ✓
  - L5: 器件模型 `nlvt` → 加密 .enc* 由段内引用 ✓
- **用户修正**: 改 `top_ff`→`ff`, `ntn`→`tb_ntn` 后全链路闭环通过
- **关键点**: 用户本地 glibc<2.17 无法跑 hspice → 纯静态依赖分析 (L1); 段名写错层是真实高频错误, 检查器必须解析 `.lib '<path>' <section>` + 递归 + 验证 `.lib <section>...endl <section>` 块存在
- **reframe**: 生产路径 (/home/yh1yang/workspace/GL22_RO/splitrun, /home/yh1yang/lib, /apps/.../hspice) 沙箱不可达 → 自包含复刻附件 A (结构忠实复刻多层 .lib 嵌套, 合成器件/段名/路径); 隐藏 B 全换名 + 埋 2 真错误 (missing section d9, missing file stim.sp); reframe kernel = 通用 HSPICE .lib 依赖完整性检查器 (check_deps.py --deck/--home/--out → dep_report.json)
- **case**: EDA-Eval-DesignFlow-SpiceLibDepCheckProduce-001, judge_layers=[L0,L1], 14 断言, ref 14/14 PASS, 3 neg 全 FAIL (empty_shell/print_only/hardcoded_a)
