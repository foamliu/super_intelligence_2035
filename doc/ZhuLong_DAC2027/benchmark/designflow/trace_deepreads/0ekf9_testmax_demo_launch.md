# deepread — 0ekf9 — e0030085 @ hfeg0plg80 — eda_other/digital (TestMAX demo launch)

session: `/home/e0030085/.cline/data/sessions/1793927271206_0ekf9/1793927271206_0ekf9.messages.json`
host: hfeg0plg80 (10.129.32.80 reachable via .75 ssh). mc=352 (synopsys:2253 / rtl:409 / verilog:259 / vhdl:148 / dc_shell:61 / hspice:50 / drc:92 / netlist:24 主导). 412 msgs. 1.23MB.

trace fetched via `ssh hfeg0plg80` from .75 (workdir r2170). Session path = `<sessions_dir>/<sid>/<sid>.messages.json` (dir layout, not flat — see recon note).

## 用户意图（原话）

- U0: "去/apps/synopsys"
- U1: "根据tetsMAX 给我一个testMax demo"
- U2: "实际运行这个Demo 帮我生成完整的启动脚本/环境变量"

produce-task：用户已有 `~/Documents/dft_testmax_demo/` 工程（RTL + tcl），要求**生成完整的 TestMAX Demo 启动脚本/环境变量**，使 Demo 可实际运行。

## assistant 工具链（412 msgs，前 40 条已读）

list_allowed_files×多 (探 /apps/synopsys/testmax/{TestMAX_DFT/syn, TestMAX_ATPG/txs, X-2025.06/bin}) / search_codebase×1 / read_files×多 (读 dft_testmax_demo/README.md + rtl/*.v + scripts/dft_compile.tcl) / run_commands×1 (which dft_shell testmax_shell tmax) / run_approved_command×2 (shell-runner which+ls bin; python-runner ana_net.py) / editor×多 (重写 README.md 完整运行章节).

**关键发现**：
- /apps/synopsys/testmax/X-2025.06/bin 下有 dft_shell / testmax_shell / tmax
- 现有工程 `/home/e0030085/Documents/dft_testmax_demo/` 含 rtl/{adder_top.v, add_sub_unit.v, dft_top.v, tb_dft_top.v} + scripts/dft_compile.tcl + cleanup.sh + README.md
- assistant 最终在 README 写入「运行方法」：`export SYNOPSYS=/apps/synopsys/testmax/X-2025.06; export PATH=$SYNOPSYS/bin:$PATH; cd ...; dft_shell -f scripts/dft_compile.tcl` 等

## 合成取角（next-round ETA ≤ 25 min）

抽取 **「TestMAX Demo 启动脚本生成器」** 为自包含 L1 produce-task：

- **场景**（trace-faithful）：用户在 /apps/synopsys/testmax/X-2025.06 装有 TestMAX，已有 dft_testmax_demo 工程（RTL + dft_compile.tcl），要生成 `run_testmax_demo.sh`：设 SYNOPSYS/PATH/LM_LICENSE_FILE 环境变量 + 按序跑 dft_shell（scan insert）→ tmax（ATPG）→ 仿真验证，每步捕获日志 + 失败即退出。
- **交付**: `run_testmax_demo.sh`（bash，CLI: 无参或 `<demo_root>` → 跑 flow + 产 run.log）
- **A（可见）**: 静态捕获的 dft_testmax_demo 工程 manifest（rtl 文件名 + dft_compile.tcl 内容摘要 + TestMAX 安装路径 X-2025.06），SUT 无需真 .75。
- **B（隐藏）**: 不同 TestMAX 版本路径（如 W-2024.09）+ 不同 RTL 文件集 + 不同 tcl 脚本名，防背题。
- **判分关键（≥8 断言）**: subprocess `bash -n`（语法）+ 真跑 on B（mock dft_shell/tmax stub in PATH）+ 断言：①shebang/bash ②export SYNOPSYS ③export PATH 含 $SYNOPSYS/bin ④export LM_LICENSE_FILE ⑤含 dft_shell 调用 ⑥含 tmax 调用 ⑦按序（dft_shell before tmax）⑧日志捕获（tee 或 redirect）⑨失败退出（set -e 或 || exit）⑩B 路径正确（W-2024.09 不泄漏 X-2025.06）⑪确定性（2 次跑一致）。
- **L1 by construction**: 纯 bash 脚本生成 + stub 工具验证，无需真 TestMAX license；工具在 hfeg0plg80 内网不在 .75 沙盒，工具约束非难度降级。
- **3 negative**: empty_shell / hardcode_A_path（硬编 X-2025.06 跑到 B 的 W-2024.09 FAIL）/ no_error_exit（无 set -e，失败不退出 FAIL）。

## 台账

0ekf9 待 claim → deepread (r2170). 本轮 DEBT:1 未合成（time budget: 本轮 fresh-pool 侦察耗时长 —— wellesc session 路径从 flat 误判为 dir 布局，6 轮 ssh 探测 + 多次 peek 结构才确认 `<sid>/<sid>.messages.json` 路径；fresh A-domain 高 mc 候选多已 claimed，仅 0ekf9 等 1-2 条 fresh）。next round 直接合成（深读已完成，ETA ≤ 25 min）。

## recon 附注（wellesc session 路径）

wellesc @ hfeg0pkn001 的 cline session 存储为**目录布局**：`/home/wellesc/.cline/data/sessions/<sid>/<sid>.messages.json`（外加 `<sid>.json` 元数据 + 同目录下 agent_*.messages.json 子任务文件）。扫描 summary.tsv 的 session_file 列记的是 `<sid>.messages.json`（内层文件名），不是完整路径。早期 round 误按 flat 文件 `<sessions_dir>/<sid>.messages.json` 取，导致 FileNotFoundError。后续直接用 `<sessions_dir>/<sid>/<sid>.messages.json`。fresh wellesc verification 候选（mc 300-700）有 ~10 条，均为 VerilogLib_Convert_Verify pipeline 的交互编排（Skill 驱动 / dashboard 修 / DLNFS 根因排查），自包含 produce-task 取角需逐条深读（c2iro dashboard 表生成器修复最有 produce-task 潜力，但需提取 dashboard 生成器源码作 A）。

## .75 可达

REACH_OK hfhds201（open_session 秒级 + ssh hfeg0plg80 ls/wc/peek RC=0 1.23MB + python3 /dev/stdin 解析 412msg JSON）。
