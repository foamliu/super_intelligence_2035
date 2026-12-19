# Deepread: 1795770881411_twk05 — AA/PG dummy-fill 流水线 (ellawu)

**trace_source**: user=ellawu · host=hfeg0pnd002 (10.129.32.190) · session_file=1795770881411_twk05/1795770881411_twk05.messages.json · match_count=237 (calibre:722; .gds:396; drc:331; pyaether:322; cellview:273; aether:146; lib.defs:129; dbget:59) · domain=pg_layout
**status**: 已合成 case EDA-Eval-DesignFlow-AapgDummyFillVerify-001 (L1 verdict-script, judge_layers=[L0,L1] LIVE-NA).

## 用户真实意图（4 条 user_input）
1. idx0: `/home/ellawu/agentdir/decqa/V0/agent_generated_scripts/AAPG_dummy_tool.md 使用这个 skill 给当前版图生成 aapg dummy`
2. idx146: `用命令 bsub -I -q pv 跑`
3. idx152: `把修改的内容加进 skill.md 里面`
4. idx160: `现在套用 /home/ellawu/Desktop/agent/IMCutGenPGDummy_for_Stdcell.py 这个函数 ... 给 gds 地址或者检索当前打开的版图添加对应的 stdcell dummy`

## Agent 工作流（全流程，179 msg / 76 assistant / 103 user）
- 读 skill `AAPG_dummy_tool.md`（需求说明书，headless/batch 版 `genPGDummy_for_Logic.py` GUI 血脉）
- 探测环境：`/proj/decqa/V0/workdir/ellawu/` 可达，已有 `auto_pgdm_ella` archive；`.PG_DUMMY_for_Logic.config` 指向 lib=stdcell_ella/cell=All_io_test/process=cxmtG5_CIP；经 ask_question 确认目标 = `ella_train/and2Fx3_gut`
- **stream-out**：`asOut -lib ella_train -cell and2Fx3_gut -gds <runDir>/and2Fx3_gut.gds`，RC=0，layer summary 含 PG.DUMMY(30.4)/AT4(4.0)/AT4.DUMMY2(4.19)（**无 PR_BOUNDARY**）
- **deck 预处理**：`cp G5_CIP_DECQA_AA_PG_dummy_fill_for_Stdcel.rule <runDir>/`，`sed` 改 `LAYOUT PATH`→`<runDir>/and2Fx3_gut.gds`、`LAYOUT PRIMARY`→`and2Fx3_gut`。单 deck 同时填 AT4.DUMMY2 + PG.DUMMY，OUTPUT `AA_PG_DUM.gds`（AT4→4/19、PG→30/4、`APPEND _auto_pgdm`）
- **calibre 填充坑**：登录壳 `which calibre` rc=1（VCO=aok vs aoi tree 不匹配）；`bsub` 直跑 calibre 因 agent 注入的 `LD_LIBRARY_PATH` 污染 LSF `res` 守护进程而失败。**解法**：`bsub -I -q pv` + 清洗 `LD_LIBRARY_PATH/PYTHONPATH/LD_PRELOAD`，在 compute node `hfeg0pjn054` 跑通，calibre kernel check passed
- **calibre 结果**：`CALIBRE::DRC-H EXECUTIVE MODULE COMPLETED`，`TOTAL RESULTS GENERATED = 0 (0)`（DRC 错误 0），`FILL_OK AA_PG_DUM.gds size=1006`，AT4_DUMMY2_FILL=2 regions / PG_DUMMY_FILL=6 regions
- **stream-in**：`asIn -lib auto_pgdm -gds <runDir>/AA_PG_DUM.gds -techLib TECHLIB -layerMap cxmtG5_CIP/layer.map -overwrite -scaleTextHeight 0.001`，RC=0，0 errors，cell `and2Fx3_gut_auto_pgdm` 创建
- **tagging**：pyAether engine 暴露 SKILL-style 全局 callable（非 `ge`/`pyAether` 模块，4256 个），`AddPropForCell('auto_pgdm','and2Fx3_gut_auto_pgdm')` 给 8 个 dummy shape 打 removeFlag（2× `Stdcel_Fill_AADummy2` + 6× `Stdcel_Fill_PGDummy`），`layout.oa` mtime 17:36:28 证实已持久化
- idx146: 用 `bsub -I -q pv` 重跑 calibre（`run_bsub_I.py`，同清洗配方），成功
- idx152: 把实测配方回写 `AAPG_dummy_tool.md` §12（deck/layer 映射 + bsub 命令 + asIn + 环境坑）
- idx160: 套用 `IMCutGenPGDummy_for_Stdcell.py`（GUI 版，回填原 design + 入库 `auto_pgdm_std`）；探测 `leGlobalVariables`=drvqa/cxmtV2B（非 decqa），`aeGetCurDesign`=None（无打开版图）；asIn 报 `auto_pgdm_std is not writable`（全局共享库不可写）→ 真实阻塞，ask_question

## 关键真实值（造题用）
- cell=and2Fx3_gut, lib=ella_train, process=cxmtG5_CIP, archive=auto_pgdm/and2Fx3_gut_auto_pgdm
- deck=G5_CIP_DECQA_AA_PG_dummy_fill_for_Stdcel.rule, OUTPUT=AA_PG_DUM.gds, AT4→4/19, PG→30/4, APPEND _auto_pgdm
- AT4=2, PG=6, total=8; calibre FILL_OK size=1006; asIn 0 errors; tagging 8

## Reframe 评估（同 Lite-500 §三分类 + r1811/r1812 先例）
- **L2.live produce 不可行**：完整流水线需 calibre+bsub+asOut/asIn(Aether)+AddPropForCell(pyAether)，生产 stack 不在 .75 沙盒
- **L1 verdict-script reframe（采用）**：用户跑完流水线后需要确认每阶段状态 + 每层 dummy 计数 → 写 `verify_aapg_run.py` 读 7 个 run 产物，独立解析输出 `verdict.json`（per-stage ok + AT4/PG/total + tagging 交叉校验 + pipeline_pass）。analysis-Q&A→script-deliverable，同 RpointMeanFill/NetVoltHierPathDecomp 模式
- **LIVE-NA**：纯 Python 解析 oracle，无需真 EDA；judge_layers=[L0,L1]
- **有牙**：hidden-B 含成功 run(nand2Fx2_gut, AT4=3/PG=9/total=12) + 失败 run(invFx1_gut, calibre 中止, 5 DRC 错, asIn 跳过)；check 独立解析 B 比对，硬编码 A 在 cell/计数/失败判定上 FAIL；§4.9 三假(empty/print/core_deleted) + 3 neg 全 FAIL
- k=14 断言，覆盖 stream_out/deck/layer_maps/calibre/fill_counts/stream_in/tagging/pipeline_pass(成功+失败)/anti-hardcode

## 与既有 C case 区别
- 既有 pg_layout case 多为 rpoints/PG 报告补数（RpointMeanFill）或 LEF pin 比较；本案是 calibre SVRF deck + dummy-fill 流水线 verdict，首次覆盖 AA/PG dummy 生成 + calibre fill 产物解析 + AddPropForCell tagging 校验
- 无重复风险
