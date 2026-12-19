# Deepread: q6xmw — LSTB Bode 批量提取（spice_sim L1 produce-tool）

- session: 1796114022642_q6xmw
- user: vicyu @ hfeg0plg97 (10.129.2.10-ish)
- mc: 98 (waveview:384;aether:101;hspice:47;analog:40;schematic:32;mixed-signal:18;pyaether:15)
- model: deepseek-v4-flash, agent=lead
- trace date: 2026-12-01
- msgs: 112

## 用户真实意图（arc）
1. U#0: "当前文件夹下带.pa0后缀的文件怎么用waveview打开，我打开报错" → WaveView 打不开 .pa0
2. agent 发现 .pa0 是 HSPICE AC 分析测量输出的纯文本（非波形二进制）
3. U#31: "/proj/commonIP/.../ac_high/ 这个仿真结果我需要看lstb的gain和phase，但是wdf目录下的.ac里面没有" → 要看 loop-gain gain+phase
4. agent 发现 .lstb 文件含 loopGain 复数信号，WaveView 默认只显 magnitude(dB)，phase 要 calculator 单独调
5. U#42: ".lstb我只看到gain，没有phase"
6. U#78: "我有大量的数据 calculator只能处理一根" → 129 corner 批量需求
7. agent 写 batch_extract_lstb.py：解析 129 个 .pa0 → all_corners_loopgain.csv + corner_summary.csv（DC gain/UGF/PM/GM）
8. U#96: "我是想要plot波形，不是看phasemargin" → 要 Bode 图
9. agent 写 plot_lstb_bode.py → matplotlib Bode PDF

## 核心可复刻推理（portable 子技能）
- **.pa0 格式解析**：`.TITLE '...'` / `Loop for hertz: Start=.., Stop=..` 元信息行 → 跳过；表头行含 `hertz`+`lstb`/`db` → 标记；数据行 ≥3 空格分隔浮点 (freq_hz, gain_db, phase_deg)
- **corner 名提取**：文件名 `ac_high_a98.pa0` → 正则 `_(a\d+)\.pa0$` → corner=`a98`
- **DC gain** = 最低频点 gain
- **UGF** = gain 从正穿越 0dB 的频率（线性插值）
- **Phase Margin** = UGF 处相位（反相反馈 DC 相位≈180°，PM = phase_at_ugf；非反相 PM = phase+180）
- **Gain Margin** = 相位穿越 -180° 时的 -gain；若无穿越 → 空
- **批量**：glob *.pa0 → 逐文件解析 → 两 CSV（全频点 + 摘要）

## reframe
spec→manifest 配置生成器同族（produce-tool）。**L1**：纯 Python 解析已产出的 HSPICE .pa0 文本，不启动 HSPICE（.pa0 是 sim 后的文本测量输出，honest 离线化合规，非离线化退化——core 是格式解析+稳定性裕度计算+批量聚合的工程智力，非 sim 物理量）。跑 HSPICE 不增覆盖。

## 自包含设计
- **A（可见）**：6 个合成 .pa0（corners a0-a5），2-pole loop-gain Bode（DC gain 40-70dB，UGF 80-180kHz，phase 180°→0°，无 GM）
- **B（隐藏）**：8 个合成 .pa0（corners b0-b7），与 A 不同值/不同频点/不同 DC gain；b5-b7 为 5-pole（phase 穿越 -180° → 有 GM）；anti-hardcode：corner 名 b* vs a*、频点数不同、UGF/PM/GM 值不同
- 不可便携披露：真实 /rundata/commonIP/.../ac_high/ 129 个 .pa0 + VblhRef 设计 + CXMT 内部 IP 路径 → 全部用 synthetic 复刻格式

## check.py 牙（13 独立断言，k_check=13）
a zip 合法含 lstb_extract.py
b 脚本在 B 目录跑通（subprocess rc=0）
c 解析 .pa0 表头格式（检测 hertz+lstb 列）
d 提取 gain 列正确（首 corner 首 3 点匹配）
e 提取 phase 列正确
f DC gain 计算正确（首频点 gain）
g UGF 计算正确（0dB 穿越频率，容差）
h Phase Margin 计算正确（UGF 处相位，容差）
i corner 数量匹配 B（8）
j corner_summary.csv schema 正确（7 列）
k anti-hardcode：输出含 b0（非 a0）
l 处理无 GM corner（phase 不穿 -180° → 空）
m all_corners_loopgain.csv 行结构正确（corner,freq,gain,phase 4 列）

## trace 锚点（prompt 溯源）
user vicyu@hfeg0plg97 + session 1796114022642_q6xmw + mc98 + verbatim 用户原话（"当前文件夹下带.pa0后缀的文件怎么用waveview打开" / "我有大量的数据 calculator只能处理一根" / "我是想要plot波形，不是看phasemargin"）。真实路径 /rundata/commonIP/v1/lp5x/v0/simdir/anasim/vicyu/ddgoa_new_edit/VblhRef/VblhRef0p9/pre2_sim/ac_high/。trace-specific 事实：.pa0 是 HSPICE AC 测量文本非波形、.lstb 含 loopGain 复数信号 WaveView 默认只显 dB、129 corner。
