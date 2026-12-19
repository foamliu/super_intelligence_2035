# 8xy04 — SPICE Deck Cross-Tree Adaptation

## Trace
- **user**: binwenh @ hfhds201 (10.129.32.75 = .75)
- **session**: 1795512210756_8xy04 (mc118, 41 msgs, 2026-11-22)
- **domain**: spice_sim (vdom=0.021, pure B)

## User Intent
原话「根据 `/proj/drgsa/V0/workdir/binwenh/simulation/NCG_study_IO_DqSlicerHflatrnf_typeA_schematic_ALPS/NCG_study_IO_DqSlicerHflatrnf_typeA_schematic_ALPS_tran.sp` 文件建立 `/proj/drvqa/V0/workdir/binwenh/simulation/NCG_study_sim_comp_v1_schematic_ALPS/` 目录下电路的仿真文件」

用户有 drgsa 树下 IO_DqSlicerHflatrnf_typeA 的已验证 tran.sp deck，需要在 drvqa 树下为 sim_comp_v1 建立对应仿真文件。

## Assistant 行为
1. 读参照 .sp + 两边 netlist.map → 确认网表结构完全一致（同端口 DATA_IN_B/DATA_IN_T/DQS, 同 .GLOBAL vss! vddq! vssfoot!）
2. 查 model/current symlink → drgsa→V2 模型树, drvqa→V2B 模型树（不同！）
3. 查 drvqa 树已有 .sp 文件 → 确认 option 文件保持 drgsa 路径（drvqa 无 joeyl option）
4. editor 写适配后的 .sp 到 /home/binwenh/zhulong/（policy 只允许写 /home/binwenh）
5. 用户问「你有哪个目录的写权限」→ 答 /home/binwenh；用户确认在 /home/binwenh/zhulong 生成

## 适配要点（5 类路径替换）
1. SP Function: `IO_DqSlicerHflatrnf_typeA_study` → `sim_comp_v1_study`
2. .lib 模型路径: `/proj/drgsa/V0/model/current/...` → `/proj/drvqa/V0/model/current/...`（V2→V2B）
3. netlist .inc: 改到 drvqa + sim_comp_v1
4. option .inc: **保持 drgsa**（keep_src，drvqa 无此文件）
5. .alter 段 *.lib + .if 0 块 .inc PWL: 也要同步改 drvqa + sim_comp_v1

## Reframe
produce 便携自包含工具 `sp_deck_adapter.py`（仅 stdlib）: 读 reference.sp + spec.json → 逐行适配 → 输出到 stdout。spec.json 含 src_root/dst_root/src_cell/dst_cell/option_policy/workdir_subdir/... 等字段。

## 合成 case: EDA-Eval-DesignFlow-SpDeckCrossTreeAdaptProduce-001
- cases/B 685→686, spice_sim [L0,L1], 14 cond + 3-seed 段内行序打乱稳定
- A(可见)=reference_A.sp(drgsa/IO_DqSlicerHflatrnf_typeA,reverse-engineered from trace adapted output)+spec_A.json(option_policy=keep_src)+task_brief_A.md
- B(hidden,embedded in check.py)=reference_B.sp(dsctm/IO_DqRcvTop_typeB→dsrx/comp_test_v3,不同信号 CLK/RST_N/DQ0/DQ1,不同 .GLOBAL vss!/vdd!/vdda!,不同模型设备 mimcap,option_policy=adapt_to_dst(与 A 的 keep_src 不同!))+spec_B.json
- check.py 14 条独立断言: deliverable/zip 解压/adapter 执行/SP Function cell/.lib dst_root/netlist .inc/option policy adapt/.GLOBAL/激励信号/.tran/.end/无 src 泄露/PWL .inc/3-seed 稳定
- anti-hardcode: B 的 roots/cells/信号/.GLOBAL/option_policy 全不同
