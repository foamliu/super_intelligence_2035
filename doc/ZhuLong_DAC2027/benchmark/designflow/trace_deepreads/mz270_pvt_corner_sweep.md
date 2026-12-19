# mz270 deepread — curryxu PVT corner-sweep stimulus generator

**trace**: curryxu@hfhds201, session 1796264843986_mz270, 118 msgs, 405KB, dict JSON
**scan**: 20261204_132326, mc164, netlist:278 hspice:107 cmos:321
**claim**: spice_sim, FRESH (hfhds201-local mc120-170 window, r1856 首扫)

## 用户意图（3 轮）
1. **U0**: 仿真 `/proj/degnt/V0_CMOS/workdir/curryxu/simulation/stdcell_test/stimulus_presim.sp` 和 `stimulus_post.sp`，变换 P(tt/ff/ss) 和 T(-40/25/125)。= 9 角 × 2 文件 = 18 次仿真。
2. **U53**: 把 netlist 和 spf 里管子的 length 改成 35n/30n，生成 stimulus_post_30n.sp / stimulus_post_35n.sp 并提交（不扫 pvt）。
3. **U56**: 对 30n/35n 也做同样的 P/T 扫描。+ U79/U80/U90: 统计 30n/35n/40n 各 measurement 对比折线图。

## agent 工具链
read_files(stimulus_presim/post.sp, run, option_finesim.sp) → skills(spice_tb_stimulus) → list_allowed_files → run_approved_command(check model corner names + finesim env) → editor(gen_corners.sh) → run_approved_command(gen+verify) → bsub submit 18 jobs → collect mt0.csv → editor(collect/plot scripts)。

## 核心 produce kernel（Phase 1, judgeable）
`gen_corners.sh` — config 驱动 PVT 一角一文件批量生成器：
- 母板 stimulus 含 `.lib 'model.sp' top_tt`（corner）+ `.temp 25`（temp）+ `.lib 'model.sp' pre_simu`/`post_simu`（前/后仿段，须保留）
- 对每个角 c∈{tt,ff,ss} × t∈{-40,25,125}：
  - `sed "s#model\.sp' top_tt#model.sp' top_${c}#"` 替换 corner 名
  - `sed "s/^\.temp 25/.temp ${T}/"` 替换温度
  - 输出 `${type}_${c}_${t}.sp` + mkdir `res_${type}_${c}_${t}` + append bsub 提交行到 run 脚本
- verify: 18 文件每个 .lib corner 行 + .temp 行正确，pre/post_simu 段保留

## reframe（合成 case）
**核心 judgeable kernel** = config 驱动 PVT corner-sweep stimulus 生成器（Python `gen_corners.py`）：
读 master_stimulus.sp + config.json{corner_token_master, temp_master, output_prefix, corners:[{corner_token, temp, suffix}], simulator, result_dir_template} → 每角做 corner token 字面替换 + .temp 行正则替换 → 写 N 个 stimulus 文件 + run 提交脚本。幂等，非目标行（option/netlist/measure/.lib 段）逐字保留。

**为何 L1 静态**：生产 /proj/degnt 路径沙箱 Permission denied，纯 Python 文本变换，诚实披露 L1。资产 master_stimulus_A 按 trace msg2/24 真实 13-section 骨架忠实重构（option/.temp/.lib top_tt/.lib pre_simu/supply/.inc netlist/.tran/.measure/.probe），corner token + .temp 替换逻辑与 trace gen_corners.sh 一致。

## 资产
- A: master_stimulus_A.sp(top_tt corner, .temp 25, pre_simu 段, ~30 行 13-section 骨架) + config_A.json(9 角 tt/ff/ss × -40/25/125, prefix=post) + prompt.txt + AI_USAGE.md
- hidden B(assets/hidden/): master_stimulus_B.sp(全异 token: models/main.sp' typ, .temp 85, corner_sim 段, 不同 netlist/measure) + config_B.json(5 角 typ/fast/slow/worst/best × 异温, prefix=char, 不同 result_dir_template)
- ref: gen_corners_ref.py

## check.py 断言（13+）
①zip 无泄漏+含 gen_corners.py ②py_compile ③B 跑 exit0+生成 N 文件非空 ④文件数==config 角数 ⑤每文件 .lib corner token==config 该角 corner_token ⑥每文件 .temp 行==config 该角 temp ⑦pre/post_simu 段(.lib corner_sim)逐字保留 ⑧非目标行(option/.inc/.tran/.measure/.probe)逐字未改 ⑨无 master corner_token 泄漏(除非该角==master) ⑩无 master temp 泄漏(除非该角 temp==master) ⑪run 脚本引用全部生成文件+result dir ⑫幂等(二次 sha256 全一致) ⑬防硬编码(无 A token: 无 top_tt/pre_simu/post/无 A 角名 tt_m40) ⑭3seed 随机抽 5 文件 oracle 独立复核 corner+temp

## 与既有 B case 区分
- 2hsb0(UhvtDelvtoSweepDeckGen): 单 deck 内 .alter delvto skew 扫描，非多文件 corner 批量
- DffTbStimulusGen(z2ajh): DFF testbench 激励单文件生成
- FineSimStimSweepFix(fejb2): 修复既有 sweep deck bug
- 本 case = 多文件 PVT 一角一文件批量生成（corner token + .temp 行替换 + run 提交脚本 + result dir），多文件批量+run-script 生成是独特 kernel

## park/弃用：无（强 produce，合成 GOLD）
