# deepread — 1796023462098_wz383 (dsgao, hfeg0pkn005, mc164, eda_other)

## session 元信息
- session_file: `1796023462098_wz383`
- user: dsgao · host: hfeg0pkn005 · match_count: 164 · domain: eda_other
- 223 msgs · kw: drc:4093 netlist:1251 synopsys:57 lvs:16 waveview:4
- trace 路径: `/home/dsgao/.cline/data/sessions/1796023462098_wz383/`

## 用户意图（U#0 原话）
> 「/proj/drcpa/V0/workdir/dsgao/ra_latch_check/measure  分析这个测量脚本，只保留测量 SS_0.94_-40/110, FF_1.3_-40/110, TT_1.1_25 这些corner，并运行脚本，整理测量数据」

三件事：① 过滤 measure 脚本只保留指定 corner ② 运行脚本 ③ 整理测量数据。

## measure 脚本结构
- bash 脚本，内部 `fscript <<"EOF"` ... `EOF` heredoc
- 每行一条 `meas` 指令：
  `meas /proj/drcpa/V0/workdir/dsgao/ra_latch_check/meas_ra_latch_bN.sp -i <FSDB> -o ./meas_result1/<CORNER>_bN.mt0`
- FSDB 路径含 corner token：`...primesim.dsgao011_Multi8bank_BGAB_..._6400_SS.x8.SS0.94V-40C.X8/raw/finesim.fsdb`
- 输出路径含 corner + bank：`./meas_result1/<CORNER>_b<N>.mt0`
- corner 命名 canonical：`<PROC><VOLT>V<TEMP>C`，如 `SS0.94V-40C`（SS/0.94V/-40°C）、`FF1.3V110C`、`TT1.1V25C`

## 实测提取的 corner/bank 分布（measure_full.txt, .75 eda_flow session workdir）
- 5 corner 组（实测提取，非 summary 记的 7）：SS0.94V-40C, SS0.98V-40C, SS0.94V110C, SS0.98V110C, TT1.1V25C
- 4 组 × 32 bank（b0-b31）+ TT × 16 bank = 144 meas 行
- 注：summary 记 7 corner 含 FF1.3V-40C/FF1.3V110C；用户 keep-set 含 FF。实测提取脚本未见 FF（可能提取截断或 FF 在另一段）。case 资产按 7 corner 重建以保任务完整（FF 在 keep-set 内，过滤后保留）。

## fscript 端到端验证（trace agent 在生产机跑）
- primesim 2023.03-SP1，~30s/meas
- ra_*/tran_ra* 返回 `error`（net5<> 探针在 FSDB 缺失）
- pvcc / rast_1 正常提取
- 全量跑被 runner 4-min timeout SIGKILL

## .mt0 输出格式（PrimeSim/FineSim .measure）
```
* measure result : <CORNER> bank<N>
pvcc               =   <volt>e+/-XX     at   <time>e-08
rast_1             =   <val>e+00          at   <time>e-08
ra_bN              =   error                  (SS corner, 探针缺失)
tran_ra_bN         =   error
```
- `*` / `.` 开头 = 注释/标题，跳过
- `<signal> = <value> [at <time>]`；value = `=` 右侧第一 token（数值标量或字面量 `error`）

## keep-set（用户要求保留 5 corner）
SS0.94V-40C, SS0.94V110C, TT1.1V25C, FF1.3V-40C, FF1.3V110C
（drop: SS0.98V-40C, SS0.98V110C）

## B 档离线化理由
生产 `/proj/drcpa/V0/workdir/dsgao/ra_latch_check/` 路径 .75 ssh 权限拒绝 → 附件按真实脚本结构忠实重建（corner 命名 / `meas` 行格式 / `.mt0` 输出格式 / error 行均与 trace 一致），真实 FSDB/`.sp` 不进沙箱。prompt 明示 B 档离线化。

## distinctness（vs 9 存量 dsgao A-shard case）
存量 dsgao A-shard case 全是 CDL/verilog/netlist-analysis：
- CdlVerilogConv / CdlTbGen / CdlNetlistAnalyze×2 / NetlistDiffDelayAnalyze / MuxForceSynthScript / SaNPCtrlTruthTable / VerdiFsdbLoadDiagnose / DramActTwicePatternGen
本 case = fscript measure-script corner 过滤 + `.mt0` 测量数据整理，主题/技能正交，无 CROSS_TRACE_DUP。

## 合成 case
- id: EDA-Eval-DesignFlow-MeasureCornerFilterProduce-001
- shard: A · domain: eda_other · judge_layers: [L0, L1]
- 交付: `filter_measure.py` → `outputs/submit.zip`
- 用法: `python3 filter_measure.py <measure_script> <corners_file> <mt0_dir> <outdir>`
- 产出: `measure_filtered`（过滤后的 bash+fscript 脚本）+ `meas_summary.csv`（corner,bank,signal,value）
- 资产: measure(7corner×8bank=56行) + corners_A.txt(5) + meas_result1/(56 .mt0)
- 隐藏 B: measure_B(6corner×6bank=36行) + corners_B.txt(keep 3) + meas_result1_B/(36 .mt0)，不同 corner 子集 + 不同 bank 数（anti-hardcode）
- check.py: 15 断言 + 独立 oracle + 3 neg(empty/print_only/core_deleted)
- 自验: SELFTEST PASS + 3neg FAIL + 3-way sync(md5 e60c6471) + SKIP_RUN=1 workdir clean + build_jsonl A 718
