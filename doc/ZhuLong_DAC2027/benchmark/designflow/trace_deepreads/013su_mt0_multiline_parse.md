# Deepread: 1795849961592_013su — haifengf IO_MuxStage1 HSPICE .mt0 parse

**User**: haifengf @ hfeg0plg100 (fresh user, mc=222)
**Domain**: spice_sim
**Agent**: lead (deepseek-v4-flash)
**Trace**: 185 msgs / 7 real user_inputs / 794KB

## User intent
haifengf 做 m2701 DDR4 IO_MuxStage1（6 pin / 8 MOS 2:1 mux）的 HSPICE 瞬态仿真：
1. 打开 schematic → 抽连接性（pins/instances/nets）
2. 写完整 .sp deck（.SUBCKT + testbench + 脉冲激励 + .TRAN + .MEASURE）
3. hspice -mt 4 跑仿真 → 读 .mt0 测量结果

## Circuit: IO_MuxStage1
- **Pins (6)**: INA (input), INB (input), OUT (output), vcc! (power), vss! (power), vssz! (power)
- **Instances (8)**: 3× PMOS pulvt_ckt (W=500n/600n), 5× NMOS nulvt_ckt (W=400n/600n), all L=30n
- **Nets (9)**: INA, INB, OUT, OUTB, vcc!, vss!, vssz!, net16, net18
- **Supply**: VDD=0.9V, VSS=0V, VSSZ=0V
- **Stimulus**: INA=1GHz, INB=500MHz, 20ps edges
- **Analysis**: .TRAN 6ns, 10ps step
- **Model**: HLMC 22nm ULL IO25, top_tt + pre_simu

## Key gotcha: .mt0 multi-line header/data alignment

HSPICE .mt0 文件结构（真实数据）：
```
$DATA1 SOURCE='HSPICE' VERSION='V-2023.12-SP1-1'
.TITLE 'IO_MuxStage1_sim_v3 transient analysis'
   t_plh_ina        t_phl_ina        t_plh_inb        t_phl_inb       <- header line 1 (4)
   t_r_20_80        t_f_80_20        vout_high        vout_low        <- header line 2 (4)
   avg_power        temper           alter#                           <- header line 3 (3)
    9.730e-12        8.176e-12        9.730e-12       -4.918e-10      <- data line 1 (4)
    2.884e-12        3.870e-12          0.9060        -1.438e-02      <- data line 2 (4)
    4.046e-06         25.0000            1                             <- data line 3 (3)
$ENDDATA
```

**核心 gotcha**: 所有 header token 先跨 N 行排完，然后所有 data token 再跨 N 行排完。
- ❌ 错误做法: 逐行 zip（header line 1 配 data line 1）→ 第一行 4 个可能对，但后面的全错
- ❌ assistant 实际 bug (msg 99): 把 header 和 header zip 了（t_plh_ina ↔ t_r_20_80）
- ✅ 正确做法: 收集所有 header token（跨多行），收集所有 data token（跨多行），positionally zip

**其他 gotcha**:
- `temper` 和 `alter#` 是仿真元数据，不是 measurement（必须分离）
- `t_phl_inb = -4.918e-10` 负值（trigger 没发生的失败测量），必须原样保留
- 列宽不固定，必须 whitespace split
- 科学计数法值（9.730e-12 格式）

## 可移植性判断
- 原 deliverable 依赖 pyAether/Virtuoso 抽 schematic + HSPICE + PDK model lib → 不可直接移植
- **可移植抽象** = 纯 Python .mt0 解析器: 输入 .mt0 文件 → measurements.json + summary.json
- 无 EDA 二进制依赖，L1 judge-run LIVE-NA

## Case: EDA-Eval-DesignFlow-Mt0MultilineMeasureParse-001
- **domain**: spice_sim
- **judge_layers**: [L0, L1] (LIVE-NA: deliverable 是文本解析，不需真跑 EDA)
- **candidate**: `mt0_parse.py <input.mt0> <out_dir>` → measurements.json + summary.json
- **A (visible)**: IO_MuxStage1_sim_v3.mt0 (11 headers / 9 measurements, 3-line wrap)
- **B (hidden)**: ClkBuf2x_char_SS.mt0 (14 headers / 12 measurements, 4-line wrap, 含零值 t_jitter=0 + 正 overshoot=0.0150)
- **15 断言**: a/b/sa 静态 + c..o L1 (d count, e/f/g/h 值, i categories, j flags, k metadata 排除, l numeric, m cross-A, n anti-leak, o determinism)
- **§4.9 4 neg 4-distinct**: empty→sa / print_gold→e / naive_per_line→d / no_metadata_split→i; trio{sa,e,d}
- **自验全绿**: ref 15/15 PASS + neg ALL_FAIL 4-distinct + SKIP_RUN B.jsonl 614
