# 1jbll deepread — alieenwu ZQ PVT corner split + mt0 trim-decode

- trace_source: user=alieenwu, host=hfeg0pkn002, session_file=1796174402880_1jbll.messages.json, match_count=154, domain=spice_sim
- session: 1.9MB / 322 msgs / 166 user (1 real UI + tool_results); LIVE session (file grows, JSON truncates at char 1808767 line 14807 → standard json.load fails; lenient regex parse on `<user_input` works, 42 parts)
- keywords (summary): netlist-heavy spice_sim (FineSim tran, ZQ calibration, .alter PVT, .mt0)
- retrieved r1699 via eda_flow open_session(shardB-r1699-peek) + scp hfeg0pkn002

## 4 user tasks (real user_inputs)

- **UI#0** (gen_ttt_parallel.py): `/proj/drvqa/V0/workdir/alieenwu/simulation/A_TestBench/3_ZQ/01_ZQTOP/ZLTest` — stimulus_ttt.sp 用 .alter 串 9 corner 串行跑, 要求改成 9 个并行独立 job。agent 产 gen_ttt_parallel.py: 读 stimulus_ttt.sp → 按 .alter 拆 9 个独立 corner netlist + bsub 提交脚本。
- **UI#1** (mt0_to_digital.py): .meas tran 量出来的电压不是严格 VVDD 而是近似值(0.935 vs VVDD=0.94), 0.935/VVDD≈1, 问如何转成数字数值。→ thresholding: bit = 1 if meas/vdd > thresh_frac else 0。
- **UI#2-5** (mt0_summary.py): 读 corner 目录下 .mt0, 用 python 脚本看, 输出汇总表; 用户反馈把 binary code 和 decimal code 分开列; 最终要求"一键脚本"自动扫目录+识别 corner 名+输出汇总表。产 mt0_summary.py: 扫 01_Result/<corner>/input.mt0 → parse meas → bits_from(meas,vdd,thresh) → PD/PU bin+dec → console table (corner/vdd/pd_bin/pd_dec/pu_bin/pu_dec)。
- **UI#6** (gen_pvt45.py) ★PRIMARY: `ZLTest 这个是我的激励, 我用的 corner 文件是 .inc 'model_pvt45.sp', 这个里面有 45 个 corner, 能帮我拆解开来吗, 形成 45 个激励文件, 注意每个激励文件不要带文件夹, 我到时候把你生成好的, 一把子 copy 到我的文件里面去 run, 再帮我写 run 文件, 我要用 fqueue3_dll 队列去跑`

## stimulus + corner structure (from raw)

stimulus_ttt.sp 用 .alter 串 45 corner, 每块:
```
.lib '/proj/drvqa/V0/workdir/alieenwu/model_file/01_Corner/model_corners.sp' <corner>
```
corner 命名 = `<proc>_<temp>_<vdd>`: proc∈{ttt,fff,sss}, temp∈{25,110,m40}, vdd∈{1.1,1.3,0.94,...} → 3×3×5=45。每 proc 段以注释分隔行 `***** <proc> *****`。第一块无 .alter (默认), 其余每块前 `.alter`。

## reframe plan (便携 produce GOLD, L1 纯 stdlib 文本处理, 无 EDA binary)

### 候选 A (PRIMARY): gen_pvt45 — 45-corner standalone deck split + fqueue3_dll run
**内核**: 读 stimulus.sp (45 .alter 块, 每块 `.lib '<model_path>' <corner>`) + corner 解析 → 为每 corner 产 1 个 standalone stimulus .sp (去掉 .alter / 去掉文件夹路径依赖 "不要带文件夹" — 把 .lib corner 引用 inline 成自包含或相对引用, 使文件可"一把子 copy 到我的文件里面去 run") + 产 run.sh 用 fqueue3_dll 队列每 corner 一 job。

**与已有 case 区分**:
- **AlterDeckSplit-001** (yueliu eFuse): 拆 .alter PVT deck → per-corner split_<corner>.sp, **保留** `.lib 'corner.sp' <corner>` 外部引用 + run.sh。本 case 用户**明确要求去掉文件夹依赖**("不要带文件夹")+ fqueue3_dll 队列(非 bsub) → standalone portable deck vs keep-external-ref, 队列类型不同。
- **SweepSplitProduce-001** (yfguo): 拆 .tran sweep 频点 → per-freq .sp (sweep 子句去掉), 非 .alter PVT corner。
- **PvtCornerDeckGen-001 / MultiPvtSpGenBuild-001**: 从 template+spec **生成** corner deck (corner→库映射), 非拆已有 .alter deck。
- **PvtCornerSubsetGen-001**: 选 10 corner 子集 → 新 alter+sp+runsim, 非 standalone 拆分。
- 区分点强: "inline/去文件夹 + fqueue3_dll run" 是本 case 独有 angle。

**附件 A**: stimulus_A.sp (45 .alter 块, .lib 'model_A.sp' <proc_temp_vdd>, 3 proc×3 temp×5 vdd; 含 .tran/.meas/.probe/.param/.option) + model_A.sp (corner 定义, 每个 .lib <corner> 段含 .param/.temp/model card) + format_spec.md (判分点: ①zip+py_compile ②A 产出 45 个 .sp ③每 .sp 无 .alter ④每 .sp 无绝对文件夹路径(去文件夹) ⑤每 .sp corner 名匹配对应 .alter 块 ⑥每 .sp .tran/.meas/.probe 逐字保留 ⑦每 .sp corner 内容 inline 自包含 ⑧run.sh 含 45 个 fqueue3_dll 提交行 ⑨run.sh 每 job 引用对应 .sp ⑩B 45 .sp 全异于 A ⑪B run.sh fqueue3_dll ⑫反硬编码 ⑬反空壳 ...)
**hidden B**: stimulus_B.sp (不同 proc 集 sss/fff/ttt + 不同 temp/vdd 组合, 不同 .tran/.meas) + model_B.sp + hidden_manifest.json (与 A 零 token 重叠)
**check.py**: ≥13 断言, 独立重算 expected corner 列表 (parse .alter+.lib → (corner, block_text)), 跑 SUT on B + round-trip A; 4 neg (empty/print_only/core_removed/hardcode_a) 全 FAIL。

### 候选 B (FALLBACK): mt0 ZQ trim decode + corner aggregate (UI#1-5)
**内核**: 读 <corner_dir>/input.mt0 → parse .meas tran 电压 → threshold against VVDD (bit = meas/vdd > thresh_frac) → decode PD/PU 5-bit trim code (bin+dec) → aggregate across corners → summary table (corner/vdd/pd_bin/pd_dec/pu_bin/pu_dec)。
**区分**: 已有 Mt0*case 多为 parse/统计/aggregate, 无 "analog meas → digital trim code thresholding" 内核; IbisZqCalibMerge-001 是 IBIS merge 非 mt0 decode; Dvohdv2ZqRefFix 是 deck fix 非 mt0 decode。需再核 IbisZqCalibMerge/Dvohdv2ZqRefFix 确认。ZQ PD/PU trim code decode 是 distinctive characterization kernel。
**风险**: mt0 parsing case 已多 (10+), 需确保 trim-decode angle 足够 distinct。

## 决策
- **PRIMARY 下轮合成 = 候选 A (gen_pvt45)**: 便携 produce 内核清晰, distinctiveness 强 (去文件夹 inline + fqueue3_dll), L1 纯 stdlib。
- task_id 候选: `EDA-Eval-DesignFlow-Pvt45StandaloneSplitProduce-001`
- DEBT=1, r1700 直接合成。

## 备注
- session LIVE (仍增长), 下轮合成时 re-scp 取最终版 (或用当前 lenient-parsed 版本, 4 sub-task 已完整捕获)
- .75 可达: eda_flow open_session/run_commands/ssh/scp 秒级 OK (hfhds201)
