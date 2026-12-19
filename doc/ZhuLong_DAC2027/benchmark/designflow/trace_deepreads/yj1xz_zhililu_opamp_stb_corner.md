# deepread: yj1xz — zhililu opamp STB 多 corner 增益诊断

- trace: `zhililu@hfeg0pkn035` (10.129.41.49), session `1796641897461_yj1xz.messages.json`
- mc=279, 348 msgs / 1.4MB, keywords: spectre:921;netlist:888;virtuoso:835;maestro:686
- domain: spice_sim (opamp stability / STB corner characterization)

## 用户真实意图（按 user msg 顺序）

- msg0 (plan): `/proj/lacaa/TV1_FS_Virtuoso/workdir/zhililu/L_LDO/op_sim` 是我的一个 opamp 仿真电路，在 stb 仿真下，其**高温低压的 corner 下增益太低，只有 34dB，tt 下有 74dB**，你仿真一下。会改变我的电路或仿真设置吗？
- msg29: 提交 bsub 是在服务器仿真的意思吗？我平时在 ADE 里 job setup 选 queue 仿真。
- msg36 (act): ok 仿真一下，然后给出修改意见。
- msg160: 为什么输出到 /home/zhililu/ 下，这个目录下有一个 work_zhulong 文件夹，以后都放这个文件夹里。
- msg181: 按照你的修改去仿真，**一直迭代直到 worst 这个 corner 下的增益大于 50dB（实在不行 40dB 以上也行）**。
- msg280: 继续。
- msg309: 你不能读取 .../op_sim/maestro 我这里的 corner 吗？里面有一个叫 **pvt 的 corner，就按这个+tt 跑就行**。
- msg318/319: 等等，你确定吗？这个 pvt 的 corner 有 **64 个点**呢？相当于 64 个 corner，你都跑完了？结果都符合要求？
- msg346/347: 那就继续调整吧，**全 pvt 下增益大于 40dB 才是合格**。

## arc（assistant 工具链）

1. Plan 阶段: list_allowed_files 探 op_sim/maestro 目录树，read master.tag/active.state/maestro.sdb，找到 corner 定义（pvt 64 点）+ netlist。
2. 路线选择: ask_question 让用户选仿真方式（复用 ADE Maestro / raw bsub / 用户自跑 / 只要脚本）。用户选「仿真一下给修改意见」→ Route B（raw bsub 独立 spectre 任务）。
3. 环境探测: discover.sh (env grep spectre/cadence/bsub) + explore.sh (find netlist/input.scs)。
4. 抓 netlist: dump_run1.sh 读 ExplorerRun.0/1/L_LDO_op_sim_1/netlist/input.scs + runSimulation。
5. 提交仿真: run_submit.sh bsub 两个 corner（nominal tt + worst 高温低压）的独立 spectre STB 任务到 scratch 目录 op_sim_zhulong_stb_20261207。
6. 轮询 + 读结果: find_psf.sh (bjobs) → read_margins.sh (strings stb.margin.stb grep gainMargin/phaseMargin)。
7. **ASCII PSF 重跑**（关键）: 二进制 PSF grep 不出来 → run_ascii.sh / run_ascii2.sh 用 `+fmt=psfxl` 重跑得到 ASCII psf（nom_txt/worst_txt）。
8. **解析 loopGain**（核心可复刻子技能）:
   - extract.sh awk 解析 stb.stb（有 bug）
   - **parse_all.py**（系统 Python）: `parse_loopgain(path)` 逐行扫 `"freq" <float>` + `"loopGain" (re im)` → `mag=hypot(re,im)` → `dB=20*log10(mag)`，取最低频点（≈DC gain）。
   - 结果: **nom loopGain f=1 mag=6217.3 dB=75.87**；**worst f=1 mag=53.446 dB=34.56**（与用户说的 34dB/74dB 一致）。
9. 设备 op 点诊断: parse_dcTarget 解析 dcOpInfo.info 的 `"bsimcmg" STRUCT(` 字段名（region=105/ids=1/gm=2/gds=3/rout=5/vgs=6/vds=8/vth=10/vgt=11/vdssat=14/vdst=97/vgst=93）→ value_records 按设备名（I_op_3_31.*）取 op 点 → 对比 nom vs worst，标 region≠3（triode）的管子。
10. 后续: nodes.py 解析 dcOp.dc 节点电压 → 定位 OUT headroom → 迭代改管子尺寸 → 重跑直到全 pvt >40dB。

## 关键数据格式（合成用）

### stb.stb (ASCII PSF, +fmt=psfxl)
- 头部有 `"sweep"` 声明行（parser 须 try/except 跳过非数据 `"freq"` 行）
- 数据对: `"freq" <float>` 紧跟 `"loopGain" (re im)`
- DC gain = 20*log10(hypot(re,im)) @ 最低频点（~1Hz）
- nom: mag=6217.3 (75.87dB) / worst: mag=53.446 (34.56dB)

### dcOpInfo.info (ASCII PSF)
- TYPE 块含 `"bsimcmg" STRUCT(` 后跟字段名 `"region" FLOAT` … `) PROP(`
- VALUE 块: `"name" "type" (` 换行后数字每行一个，`)` 结束
- region: 0=cutout 1=triode 2=subth 3=sat(饱和) ；worst 角多个管 region=1（triode）→ 增益垮

## reframe（便携子技能 · honest L1）

**核心**: STB loop-gain ASCII PSF 解析 + 多 corner 增益对比 + worst-corner 识别 + 阈值判合格。

- 不可便携部分（诚实披露）: /proj/lacaa 真实 opamp netlist = foundry IP；spectre/maestro/bsub 生产队列沙箱不可达；64-corner maestro 工程不可便携。
- 可便携核心: stb.stb 是 post-sim ASCII 文本输出，跑 spectre 不增覆盖（解析/诊断任务非仿真测量）。核心推理（复数 loopGain→幅值→dB→排序→阈值→报告）全保留。
- 同 r2232 LstbBodeExtractProduce / WvMeas .tr0 解析先例。

**合成计划**: StbLoopGainCornerDiagnoseProduce-001
- A: 8 corner stb.stb（synthetic Bode，DC gain 28-78dB 跨度，含 tt=74dB / worst=34dB）
- hidden B: 8 corner 不同 gain 分布 + 不同频点 + 不同阈值场景，anti-hardcode-A
- check ≥12 conds: zip/compile/B跑通/report schema/per-corner gain 正确(复数幅值)/worst corner/fail corners(below threshold)/pass+fail count/min+max gain/anti-hardcode A≠B/复数幅值非只用 re/3-seed 确定性
- 3 negative (empty/print-only/hardcode-A) + negative_selftest
- judge_layers=[L0,L1], domain=spice_sim

ETA: 本轮合成。
