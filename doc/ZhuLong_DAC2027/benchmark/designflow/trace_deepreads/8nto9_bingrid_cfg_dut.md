# trace 深读笔记 — 8nto9 (yansonw@hfeg0plg15, mc149, characterization)

## session
- session_file: `1796027712322_8nto9.messages.json` (245 msgs, 1.03MB)
- user: yansonw · host: hfeg0plg15 · agent: lead (zhulong) · updated 2026-12-01
- 工具沙盒: MQAP2 (`/home/yansonw/work/tools/MQAP2/MQAP2_20261127a`), src 加密不可改, skills/qa_run/SKILL.md 可改
- 模型卡: `/apps/imctf/extpdk/HL22/22HK_V0P5_0D10_for_vodka/model/0.0.6/hspice/model.sp` (HL22 22nm HK, shrink scale=0.855, .PROT 加密段)

## 用户意图时间线 (act mode)
1. (U#0/17) 读 mqap2 工具列表 → assistant 跑 info.collect() 枚举 MCP 工具
2. (U#~96) 配 nlvt_ckt 表征: corner top_tt, etest vt_gm/vt_lin/idlin/idsat, W/L=0.3u/0.1u, hspice+LSF hqueue3, vdd=0.8, scale=0.855, 25°C → list_devices/list_etests → generate_cfg → validate_cfg → build_plan(dry_run) → run_plan_async
3. (U#153) 纠正: "vdthx 是 vd_lin" + "没见调用 hspice 跑仿真，GUI 下能正常执行" → assistant 直接对 vt_gm.sp 跑 hspice 拿到 vt_gm11=0.27272V, 证实 GUI 那次(09:21)出了 .lis (vt_gm=0.273/idlin=97µA/idsat=541µA)
4. (U#173) "先分析为什么第一次仿真异常？" → 取证 run_20261201_091157/progress.jsonl: bsub Tcl init.tcl 失败 → 4 个 .lis not found → 0 blocks/0 values (空跑, 但 per_cfg ok:true)
5. (U#185) "固化成 skills/qa_run 一条已知告警/排查项 + 改进 run 失败判定(0 values/.lis 缺失→fail, src 不改)" → 编辑 SKILL.md: 步骤⑧加空结果二次判定 + 新增「已知告警 A/B/C」+ 错误处理分支表加行
6. (U#202) "获取 nlvt 的尺寸 bin 格点信息(0.0.6 版)" → device_dims MCP → 60 bins=6W×10L, W档[0.0855,...,2.566]µm, L档[0.02565,...,0.856]µm, 数值已含 scale=0.855
7. (U#214) "针对全 bin 生成 cfg, 注意 scale=0.855, cfg 的要除 0.855, 其余条件同 nlvt cfg, 然后运行仿真" → assistant: 每个 bin 取代表点(w_max,l_max), cfg 名义=代表点÷0.855, 生成 60 行 DUT cfg, validate ok(dut_rows:60). dummy 行 "3.00117u 1.00117u" = bin0=(2.566,0.856)/0.855. 仿真又撞空跑(bsub Tcl), 直接 hspice 跑 60 实例网表也 exit=1(多实例 data 扫描模板本机跑不通)
8. (U#242) "我已在 GUI 下运行仿真，分析我修改后的 cfg 以及输出结果" → 检查 config/output 最新文件

## 合成点 (U#214 全 bin cfg DUT 生成)
- **portable L1 kernel**: 给定 device bin 格点 JSON + shrink scale, 生成 cfg DUT 行 (名义尺寸 = bin 上界代表点 ÷ scale)
- 代表点规则: bin 上界角点 (w_max, l_max) — 由 trace dummy 行 "3.00117u 1.00117u" = (2.566,0.856)/0.855 反证
- bin 排序: bin id 升序; bin k: W_idx=5-k//10, L_idx=9-(k%10) (bin0=W5×L9, bin59=W0×L0)
- 输出格式: 每行 `<W_nominal_um> <L_nominal_um>`
- A: nlvt_ckt 60 bins scale 0.855 (忠实复刻); B: nrvt_ckt 48 bins scale 0.90 (防背题)

## 判分要点 (≥8 断言, 已落 check.py 12 断言)
解压/脚本找到/py_compile/exit0/输出存在/行数==B(48)/格式/ W_nominal 匹配/L_nominal 匹配/ bin 升序/ 非硬编码 A/ 确定性
