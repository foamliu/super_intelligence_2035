# 深读笔记 — vincentz 77snh — MOSFET HSPICE .noise characterization deck 生成

- session: 1795763989434_77snh.messages.json
- user/host: vincentz @ hfeg0plg08
- mc=215, 271 msgs, 21 real user text inputs, agent=lead
- keywords: hspice:1833 / virtuoso:1418 / pdk:180 / synopsys:46 / lvs:28 / .spi:4
- 主目录: /rundata/train/V0_NCG_HF_Virtuoso/simdir/hspice/vincentz/H-spice/noise_part/
  template 位于 noise_Sid_f 与 id 两个 folder（.sp 模板）

## 用户意图（trace-faithful）
vincentz 做 MOSFET 噪声表征：两组平台（GL22 / V2B，各有 model、delvto Vt 修正量、
shrink 缩放因子、最小实际宽 w0），在 ss/tt/ff 三 corner、若干器件尺寸下，跑 HSPICE
`.noise` 分析得到 drain-current 噪声谱密度 Sid 随频率变化，并同步出测 id 的 deck；
bsub 批跑后从 .lis 提取 id / onoise(Sid) 汇总。

## 核心 gotcha（均从用户亲抓的 bug 提取）

- **G1 (U18 原话)**：「所有 .sp 文件有问题，扫描 sweep poi 后面要加上点的个数」
  → HSPICE `.dc` sweep 行里 `poi` 关键字后面**必须跟整数点数 N**，
  N = round((stop-start)/step)+1。漏 N 或 N 算错 ⇒ deck 语法非法，全部要重生成。
- **G2a (U9 原话)**：「需要把 .op 换成 .dc」→ id deck 必须用 `.dc` sweep 测 id，
  不能留 `.op`。
- **G2b (U9 原话)**：「文件里没有定义 shrank 这个指标，帮我确认一下」→ shrink
  必须定义，物理宽度 = drawn × shrink（w0 = real min width 是最小实际宽）。
- **G3 (U2)**：Vt 调整用 `.param delvto=<v>`，每个平台 model 有自己的 delvto 量。
- **G4 (U6)**：corner 维度 ss/tt/ff 三档都要覆盖（用户原写 GL22，后纠正为 V2B，并
  主动加 corner 维度评估）。
- **G5 (U3)**：`.noise` 频率扫描 9e9~2e10 线性 step 1e8。
- **G6 (U8)**：除 noise deck 外还要 id deck（split 与 noise 相同，只测 id 不做
  `.noise`）；两类一一对应。G5_CIP ptn_lvio Lmin=45nm Lmax=101nm。
- **U11**：批跑 `bsub -q hqueue3 hspice -i xx.sp -o ./xx/`。
- **U19**：4 个 model × 4 个管子尺寸 210n/45n 的器件脚本。

## 判可移植性
原 deliverable 依赖 /rundata/.../vincentz/H-spice/noise_part/ 的 .sp 模板 +
GL22/V2B PDK model lib + .fsdb/.lis 真实产物 → 不可直接移植。

## 可移植抽象
纯 Python HSPICE .noise 表征 deck 生成器：输入 config.json（platforms×corners×
devices×sizes + freq/dc_sweep）→ 每个 (plat×corner×dev×size×kind) 一个 .sp deck
（noise + id 两类）+ runsim.sh（bsub 批提交）+ manifest.json（per-deck 元数据：
物理 W/L=drawn×shrink、sweep 点数 ndc/nfreq、delvto、corner、platform、kind）。
无 hspice 二进制依赖。G1–G6 全部显性化为 deck 文本结构 + manifest 数值，judge
subprocess 跑候选于隐藏 B 逐条件比对。

## 与既有 case 区分
既有 deck-gen case（PvtDeckGen / MosCharMultiCornerDeckGenProduce /
DlyCellParalMeasDeckGen / TrtfMeasDeckGen / CdlPvtDeckGen 等）全不同：无「HSPICE
`.noise` 频扫 + delvto Vt 修正 + shrink 物理宽 + noise/id 双 deck + `.dc poi <N>`
强制点数」组合类 case。.noise + Sid 噪声表征是 B 域 characterization 的新覆盖。

## case
EDA-Eval-DesignFlow-NoiseCharDeckGen-001（characterization, L1 judge-run,
LIVE-NA, judge_layers=[L0,L1]）。candidate `noise_deck_gen.py <config.json> <out_dir>`。
A/B 双输入 token-structurally 不相交：A=GL22A/V2BA(nma/nmb, delvto 0.02/0.03,
shrink 0.855/1.0, w0 85.5/90)/3 sizes(210/420/630)/freq 9e9~2e10 step 1e8/dc 0~1 step 0.05/vdd 1.0；
B=ProcX/ProcY(mx1/my2, delvto 0.015/0.025, shrink 0.78/0.9, w0 78/80)/2 sizes(280/560)/freq 8e9~1.8e10 step 2e8/dc 0~1.2 step 0.1/vdd 1.1。
B: nfreq=51, ndc=13, n_decks=48; A: nfreq=111, ndc=21, n_decks=72。

15 断言(a,b,sa 静态 + c..n L1)：a zip+noise_deck_gen.py / b py_compile /
sa 源码 poi+.dc+.noise+delvto+shrink+点数计算 / c B 跑出 decks+runsim+manifest /
**d B 每 .sp .dc 行 poi <N>==ndc 复算[G1,neg]** / **e B id deck .dc 非 .op[G2a]** /
**f B manifest wphy==w_nm×shrink[G2b,neg]** / **g B .param delvto=<v> 匹配平台[G3]** /
**h B noise deck .noise v(d) vgs nfreq fstart fstop[G5]** / **i B 三 corner ss/tt/ff[G4]** /
**j B noise==id==plat×corner×dev×size[G6]** / k runsim bsub -q+hspice -i+-o[U11] /
l cross-A A deck 数+A 平台名(反 hardcode)[neg] / m 确定性 md5 / n anti-hardcode 无 B-only 字面量。

§4.9 4 neg 4-distinct first-fail: empty→sa / no_poi→d[G1] / op_not_dc→e[G2a] /
hardcode_b→l(cross-input)。trio{sa,d,e} 3-distinct, 4th{l}。

自验全绿: (1)ref noise_deck_gen.py→check.py 15/15 PASS (2)negative_selftest ALL_FAIL
+4-distinct first-fail{sa,d,e,l} (3)SKIP_RUN=1 eval/run_one.sh framework accepts
(B.jsonl 617 case, infra_fail=0, hook_blocks=0, workdir clean no-leak, FAIL only
from no submit.zip)。
