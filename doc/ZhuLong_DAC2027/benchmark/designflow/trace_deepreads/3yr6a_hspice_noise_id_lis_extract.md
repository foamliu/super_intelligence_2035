# Deepread: 3yr6a — hspice noise/id trend .lis extraction

- **session**: `1795673839594_3yr6a` (user: vincentz, host: hfeg0plg58, mc=211)
- **domain**: spice_sim / characterization (hspice noise + id trend sweep)
- **claimed round**: r1577 (shard B)

## 真实任务（用户意图）

vincentz 在 G5_CIP / V2B / GL22_0p12 / GL22_0p5 四个 MOSFET 工艺平台上做
**噪声 + 漏电流 (id) 趋势 characterization**：每个平台 × 7 个维度
(W / L / Temp / Vdd / Vgs / Vt-shift / corner) × 4 个器件 alter，共
4×14 = **56 份 hspice .sp deck**（noise 28 + id 28），用 LSF `bsub` 提交
hspice/primesim 跑完后，从输出 `.lis` 里提取两个指标：
- **onoise(f)**：输出噪声谱密度随频率变化（V²/Hz），每 (器件, 扫描点) 一条 f→onoise 曲线
- **id**：每个 (器件, 扫描点) 单值漏电流

## 关键参数（从 trace 对话确认）

- 频率扫描：`.ac lin 111 9e9 2e10`（9–20 GHz，步长 100 MHz，**111 点**）
- 平台/器件/W/L/Vt 关键字/corner 段名 见下表
- Vt-shift：G5/V2B 用 `delvtrand_<dev>`，GL22 用 `delvto=`；vtshift 7 点 [-0.15…0.15]
- corner：G5/V2B = ss/tt/ff，GL22 = top_ss/top_tt/top_ff

| 平台 | shrank | 器件(4 alter) | Vdd | minW0 | minL0 |
|---|---|---|---|---|---|
| G5_CIP | 0.256 | ntn_lv/ntn_lvio/ptn_lv/ptn_lvio | 1.1 | 210n | 41n |
| V2B | 1.0 | 同上 | 1.1 | 150n | 36n |
| GL22_0p12 | 0.855 | nlvt_ckt/nulvt_ckt/plvt_ckt/pulvt_ckt | 0.8 | 85.5n | 25.65n |
| GL22_0p5 | 0.855 | 同上 | 0.8 | 85.5n | 25.65n |

W 维 7 点: G5 [210n,300n,400n,500n,650n,855n,1u]；GL22 [85.5n,150n,210n,300n,500n,855n,1u]
L 维 7 点: G5 [41n,45n,50n,60n,70n,80n,100n]（ptn_lvio 用 [45,50,60,70,80,90,100n]）

## .lis 输出格式（关键！extractor 解析依据）

### noise .lis（每 .alter 段 = 1 个 (器件,扫描点)，跑 111 个频率点）
每频率点块结构（从 trace msg idx=205 实读）：
```
        frequency = 9.00000e+09     Hz
    Element Source Noise (V^2/Hz) Source Value (A^2/Hz) ... Percent of Total (%)
    ... (每噪声源一行) ...
    **** total output noise voltage         = 1.97707e-23     V^2/Hz
    **** the results of the sqrt of integral (V^2 / freq)
         from fstart upto  9.00000e+09     Hz. using more freq points
         results in more accurate total noise values.
    **** total output noise voltage   =  0.00000e+00    V
    **** total equivalent input noise =  0.00000e+00    V
```
- **onoise = `total output noise voltage = X V^2/Hz` 那行**（不是后面 `= Y V` 的积分值）
- 每段 111 个 (frequency, onoise) 对；段数 = total_freq_count / 111
- 段→(器件,点) 映射：seg // per_group = device_idx，seg % per_group = point_idx
  （per_group=7 对 w/l/temp/vdd/vgs/vt；=3 对 corner）

### id .lis（每 .alter 段 = 1 个 (器件,扫描点)，单点 `.dc vvgg vgg0 vgg0 1` + `.print dc i(vvcc)`）
每段一个 `****** dc transfer curves` 块，块内一行两列数值 `(vvgg, i(vvcc))`，
取第 2 列 = id；块在空行/'y' 处结束。每 .lis 共 4×7=28 段（corner=4×3=12）。

## assistant 工具链（126 次工具调用）
read_files(24) → editor(44, 写 gen_noise_trend4.py / extract_results.py / runsim.sh)
→ run_approved_command(30, 跑生成器+提取器+bash -n)
→ ask_question(10, 确认参数) → list_allowed_files(15, 策略引擎)

关键产物：
- `gen_noise_trend4.py`：56 份 .sp 生成器（含 shrank 定义、poi 点数、ptn_lvio L override、PMOS mos_type 取号、.op→.dc）
- `extract_results.py`：.lis → onoise_data.csv + id_data.csv（**本 case 的 reframe 锚点**）
- `runsim.sh` / `runsim`：bsub 提交脚本

## reframe 决策（produce 子技能）

原任务（生成 56 份 .sp + 提交 + 提取）依赖 hspice license + LSF + 14MB .lis，
不可移植进 SUT 沙箱静态判分。退一步取 trace 中 **extract_results.py** 子技能：

**spec-driven hspice .lis 噪声/id 提取器**：读 spec.json（平台/器件/扫描点列表/
freq_count/per_group + deck 清单）+ 对应 .lis，解析出 onoise(f) 与 id，输出
`onoise_data.csv` + `id_data.csv`。

- 判分独立重算（checker 自己解析 B 的 .lis，不读 reference/）
- L1 静态判分，无需 hspice
- visible A = 真实 G5_CIP trend_w/id_w（小规模：2 器件×3 点×5 频）
- hidden B = 合成 V2B + corner（不同平台/器件/点/freq_count/值 + 1 个 decoy .lis 测过滤）
  → anti-hardcode 有牙（B 平台/点/freq/值全 != A）

## 质量门槛对照
- ≥8 独立断言 ✓（CSV 存在/列名/行数/onoise 值/id 值/平台 label/点 label/freq_count/过滤 decoy/确定性）
- anti-hardcode B ✓（平台 V2B vs G5_CIP，点 [150n,...] vs [210n,...]，freq_count 8 vs 5，值不同）
- §4.9 (a)空桩 (b)hardcode-A (c)partial-列 → 全 FAIL
- negative_selftest ≥2 neg ✓
