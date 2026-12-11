# daily_A_2026-12-11_r2213_uvmfifo.md

## r2213 — 造题 1 case EDA-Eval-DesignFlow-UvmFifoScoreboardRefactor-001

- **P0 forge-fix**: GET /api/fixing → 仅 1 条 shard C (AetherCellInstPatternBuild), shard A=0 ✅ 清空 → 回原工作流
- **DEBT 消化**: r2209 deepread eru40 (caimingb@hfeg0plg74, verification, mc166) 本轮合成
- **trace gold**: 用户「将 agent rm scoreboard 使用 fifo 方式优化并链接, 生成代码到 hone 目录」+「fuse_ip_env 需要实现」。3 agent 平台, scoreboard 全空, RM 占位, monitor port 注释 → 重构为 uvm_tlm_analysis_fifo 双进程比对架构
- **reframe**: 生产 VCS/UVM 不可沙箱复现 → deliver-script: SUT 写参数化生成器 gen_scoreboard.py <meta.json> <out_dir>, 给定平台元数据生成 scoreboard.sv/rm.sv/env.sv
- **A/B 设计**: A=fuse_ip 2ch(cmd/bc); hidden B=cm_set 3ch(cfg/sts/err), 全异 → fifo 4→6, 反硬编码
- **check.py**: k=14 (文件齐/fifo数/txn类/队列/fork进程/compare函数/check_phase守卫/env实例化/monitor→obs connect/rm→exp connect/rm imp+port/反硬编码无A字面量/3次md5一致)
- **验证**: REF 14/14 PASS ✓ + 4neg 全 FAIL ✓ + test_md5=636ff264 三方一致 ✓ + SKIP_RUN leak 自检通过 ✓
- **台账**: eru40 claimed→case (covered 749→752)
- **0 碰** jsonl/别 shard/降断言/删条件
- 📊 752/35345≈2.1% (+1 verification) · 🎯 观察值(本轮1新case)
