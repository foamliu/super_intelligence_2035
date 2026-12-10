# Deepread: ow9iy — alan17z ZQ calibration IBIS-extract (Stage 3 portable sub-task)

- **trace**: alan17z@hfhds201 (10.129.32.75) / session `1796195961396_ow9iy` / mc104 / spice_sim
- **file**: `/home/alan17z/.cline/data/sessions/1796195961396_ow9iy/1796195961396_ow9iy.messages.json` (481KB, 139 msgs) + `.messages.archive.json` (805KB)
- **skill**: `ibis-extract` (LPDDR6 DQ TX IBIS extraction end-to-end)

## 用户意图 (trace arc)
用户 (alan17z) 调 `ibis-extract` skill 对 **DDCPC DQ TX** 新项目跑完整 ZQ 校准 → t2b 文件集生成流水线:
- Stage 0: env/input 确认 (hspice V-2023.12-SP1, LSF `bsub -q SIPI`, LD_PRELOAD 清理)
- Stage 1: 生成 ZQ decks (`DDCPC_Set_{ff,ss,tt}` + 6 sweep decks `pdt_{rpu,rpd}40_pre_{ff,ss,tt}.txt`, 64-point sweep, 目标 40Ω, ±5%/±2Ω)
- Stage 2: LSF 提交 6 hspice job (LD_PRELOAD= 前缀), 轮询至 6×64 records
- **Stage 3: parse .mt0 → 选码 → 生成 corner files (ff/ss/tt.sp)** ← 便携子任务
- Stage 4: 组装 t2b 文件集 (4 dirs: 1_CIO/2_ODT/3_BOOSTOFF/4_BOOSTON)
- Stage 5: BREAKPOINT (用户开 t2b 软件, AI 不做)

关键用户交互: 项目名 DDCPC (非 DECQA), corner 变化 (pvkb -0.7→-0.2, pvdd2h 变), 用户删旧产物要求重跑。

## Stage 3 核心 (便携子任务, merge_zq.py)
- **输入**: 6 个 .mt0 文件 (`pdt_{rpu,rpd}40_pre_{ff,ss,tt}.mt0`), HSPICE `$DATA1` sweep 输出, 每个 64 records (2^6 码全扫)
- **.mt0 格式** (parse_zq.py):
  - 头 5 行: `$DATA1 SOURCE=...` / `.TITLE` / 表头3行 (index pzqX5 pzqX4 pzqX3 / pzqX2 pzqX1 pzqX0 / rpuv_xxx temper alter#)
  - 每 record 3 行: row1=index+bit5/4/3, row2=bit2/1/0, row3=resistance+temper+alter#
  - bit 阈值 0.5 (0.→0, 1.0000→1), code = bit5..bit0 (左高位)
- **算法**: 对每个 (kind=pu/pd, corner=ff/ss/tt), 按 |R−40| 排序, tie-break 选 R 略大于 40 的 → 选出 6-bit pzq 码
- **输出**:
  - `ZQ_summary.txt`: 6 行 (PU/PD × ff/ss/tt), 每行 index+code+R+diff
  - `ff.sp/ss.sp/tt.sp`: corner 文件, 含 `.lib` 行 (从 corner.txt verbatim) + `.param` 行 (非 pzq, 从 corner.txt verbatim) + `.param pzqpu=<pu_code_dec> pzqpd=<pd_code_dec>` (二进制码转十进制)
- **DDCPC 结果** (trace msg[93-94]):
  - ff PU `110011`=51 R=40.1475, PD `011011`=27 R=40.0165
  - ss PU `101100`=44 R=40.0007, PD `101101`=45 R=39.8198
  - tt PU `101011`=43 R=39.9884, PD `100011`=35 R=39.9566
  - 全在 ±0.19Ω 内 (calibration converged)
- **corner.txt 格式**: 3 block (ff/ss/tt), 每 block `.lib "./model.sp" <corner>` + `.lib "./incFile_lp" bjt_<corner>/res_<corner>/nicap_<corner>/diode_<corner>` + `.param pvss=0 pvcc=.. pvddq=.. pvwlp=.. pvdleq=.. pvkb=.. pviso=.. pvdd2h=..` + `.temp <T>`

## reframe (诚实离线化, L1 纯 Python)
- **A 可行原因**: .mt0 是 HSPICE `.measure` sweep 的**后仿真文本测量输出** (非 sim 物理量); 跑 HSPICE 不增覆盖 (码选择算法是核心推理, 已在文本里)。LSF/hspice/t2b 环境 env-coupled 不可便携。
- **便携子任务 = Stage 3 only**: parse .mt0 → rank → select code → gen corner files. 全 Python stdlib。
- **离线化退化高风险类不适用**: 核心推理 (64-record 排序选码 + tie-break + corner 文件组装 + 二进制↔十进制转换) 完全保留, 仅剥离 sim 执行 + t2b 组装。
- **不可便携披露**: 真实 /rundata/SIPI/.../ 路径 + DDCPC_DQTX netlist + DqOutTopM5_HiLoIP 设计 + CXMT SI 专有。

## 合成计划
- task_id = `EDA-Eval-DesignFlow-ZqCalibCodeSelectProduce-001`, spice_sim, [L0,L1]
- SUT 写 `zq_merge.py <result_dir> <corner.txt> [--target 40] [--outdir OUT]`: parse 6 .mt0 → select code → 写 ZQ_summary.txt + ff/ss/tt.sp
- 自包含: synthetic .mt0 (A 6 文件, 复刻 $DATA1 格式 64 records) + corner.txt (3 block)
- hidden B: 不同 resistance 函数 → 不同 best code + 不同 corner.txt 电压 (anti-hardcode)
- check ≥10 断言: zip/编译/跑B产4文件/ZQ_summary 6行格式/B 选码匹配 oracle/B R 全在±2Ω/corner .sp 含 .lib verbatim/corner .sp 含 .param 非 pzq verbatim/corner .sp 含 pzqpu/pzqpd 十进制匹配 summary/anti-hardcode A 专属码不在源码/3-seed 确定性/缺文件优雅报错
- 3 negative: empty-shell / print-expected-only / core-deleted (rank 逻辑删)
