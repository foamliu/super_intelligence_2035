# Deepread — 1796458964939_ls2n2 (ziangw @ hfeg0pkn001, mc677)

**Session**: 711KB / 178 msgs (98 user / 80 assistant). hspice kw 675, netlist 77, calibre 8, spectre 2.
**Domain**: characterization (B shard). **Verdict**: genuine B-spice, rich multi-corner HSPICE char.

## User intent (single coherent task, 6 real user act-mode asks)

ziangw 有一个 PEX 抽取的 DSPF 后版图网表（`INVD1DBCP51H180L6W25T5LVT.dspf.CMAX_ccworst_0`，反相器单元，端口 `I VDD VSS ZN`），想直接用 HSPICE 跑电学仿真并扫 corner 看 transition。

完整流程（用户分步驱动）：
1. **Q「能否直接用 hspice 仿真」**（plan mode）→ agent 探目录找模型库/PVT/hspice 路径（env.sh + pvt_map.tab + klib/LVT/config/configure.tcl）。
2. **「在 try_1/ 准备文件」** → agent 写 `inv_tb.sp`（testbench: .lib + .include DSPF + VDD/VIN PULSE/Xdut/CL/.tran）+ `run.sh`。
3. **「在 try_2/ 用 ssgnp 仿真」** → 换 corner 分节名重跑。遇 glibc<2.17 报错 → 诊断登录节点 OS 太老 → 改走 `bsub -q fip_apr` LSF 提交计算节点跑（klib 同款做法）。
4. **「在 1205/ 下按 try_corner 格式创建 ssgnp/ffgnp/ss/ff/ssg/ffg/ttg 7 个目录分别运行，只改 corner」** → agent 用 sed 替换 `.lib` 分节名批量生成 7 份 deck，顺序跑 hspice，全 concluded。
5. **「抓 10%-90% 时间作 rise transition，90%-10% 作 fall transition，列出不同 corner 的两个参数值」** → agent 给 8 份 deck（7+tt）加 `.measure tran rise_10_90`/`fall_90_10`（val=0.075/0.675 = 10%/90% of 0.75V），重跑，从 `.mt0` 提取数值出对比表：ss 最慢(30.31/26.67ps) → tt(27.88/24.78) → ff 最快(25.30/23.01)，rise>fall(PMOS 弱)，tt==ttg（flag 全 0 同模型）。
6. **「改用 Rev06 model 同样仿真，Rev05 归档到 try_Rev05」** → try_Rev06/ 8 corner，Rev06 比 Rev05 快 ~1.6%（8 corner 方向一致）。
7. 收尾：try_1 改名 try_tt，删冗余 try_2，清 wv 崩溃日志。

## Agent 工具链

editor（写 inv_tb.sp / run.sh / 批量 setup 脚本）+ run_approved_command（hspice / bsub / sed 批量生成）+ read_files（读 DSPF / model.lib / lis / mt0）+ list_allowed_files。沙箱写 `/proj` 被 policy 限制 → 改写 setup 脚本到 `/home/ziangw/` 经 shell-runner 执行。pyAether/SandBox MCP 未启动。

## 关键产物

- `inv_tb.sp`：standalone testbench，结构 = `.option` + `.temp` + `.lib '<model_lib>' <corner_section>` + `.include '<dspf>'` + `.param vdd` + `VDD`/`VIN PULSE` + `Xdut i vdd 0 zn <cell>` + `CL` + `.tran` + `.measure rise_10_90`/`fall_90_10`。
- `run.sh`：`hspice inv_tb.sp -o inv_tb`。
- `inv_tb.mt0`：HSPICE 测量输出（header + data line）。
- corner 对比表（rise/fall per corner）。

## Benchmark 提取决策

- **忠实 L2.live**：agent 真跑 hspice（bsub LSF）+ 真 .measure + 真 .mt0 解析 → benchmark 也真跑 hspice on .75（V-2023.12-SP1-1，直接 PATH 可用，无需 bsub）。
- **deliverable** = `corner_char_sim.py`（config-driven gen/run/extract/all，把 trace 的 sed 批量 + awk 提取抽象成可复用 Python 工具）。
- **visible A** (tt/ss/ff @ 0.75V/25C/1f) / **hidden B** (ssgnp/ffgnp/ssg/ffg/ttg @ 0.675V/0C/1.5f) — 全维不同 anti-hardcode。
- **合成资产**：生产 DSPF/model.lib 在 /proj（沙箱不可达）→ 合成 `inv_cell.dspf`（同结构反相器，2 MOS + 寄生 RC）+ `model.lib`（8 corner 分节，level-1 MOS，per-corner vto/kp）。合成模型经 .75 HSPICE 验证：ss(79.89ps)>tt(32.62)>ff(26.72)，rise>fall，B-config(0.675V/0C)数值与 A 显著不同。
- **诚实离线化合规**：合成资产是「附件自包含」(§7 软约束)，prompt 明说生产路径不可达 + 靠附件作业，非通病A 降级（判分真跑 hspice）。

## 不合格意图（已排除）

- wv 启动失败 3 次（freetype/license/Qt 冲突）— 站点级环境问题，agent 如实汇报，非交付失败，不造题。
- XOR cell 逻辑 debug（另一 session 段）— agent 搜 29K 行 netlist 未找到 cell 定义 → ask_question 收尾，无交付，不造题。
