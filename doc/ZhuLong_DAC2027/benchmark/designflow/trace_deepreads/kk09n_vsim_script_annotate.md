# Deepread: kk09n — vsim 脚本逐行注释学习参考 (2026-12-06 r2279)

## Trace 锚点
- session: `1796353224093_kk09n` (e0039102@hfeg0pkn005, 116 msgs, 538KB)
- 来源: `eda_trace_20261206.log` pkn005 行, 447 netlist + 4 virtuoso
- 台账: claimed (r2279), domain=schematic_netlist
- 真实用户意图: 学习理解 DDR6 DSCQA VPS 测试项目的 `bin/vsim` 仿真驱动脚本（1924 行 Perl），产出一份逐行注释的学习参考 markdown

## 用户对话流（3 轮）
1. **msg0**: "帮我看一下这个项目里这个文件在做什么 /rundata/dscqa/V0/simdir/verilog/leo_yao/verilog.ddr6.dscqa.vps_test/setup_scripts.sh"
   - agent 读取 setup_scripts.sh (39 行 bash), 解释它是"从标准模板同步脚本+初始化环境+跑回归"的入口
2. **msg4**: "当前目录不就是这个吗，不知道copy了啥"
   - agent 列目录确认, 发现 setup_scripts.sh 的源和目标指向同一目录（模板/参考目录, 不是拿来在这里跑的）
3. **msg8**: "带我学一下vsim脚本结构"
   - agent 读取 `bin/vsim` (1924 行 Perl, 分两次读 L1-1240 + L1240-1924)
   - 讲解整体定位（仿真调度器, 给 xrun/uvs/ncverilog 搭台子）+ 骨架（主流程）+ 数据流 + 每个子函数
4. **msg14**: "你把这个vsim脚本每句都注释一下写一份帮助理解学习的参考资料md文件"
   - agent 产出 `/home/e0039102/Desktop/vsim脚本逐行注释学习参考.md` (3456 行, 18 大节)

## vsim 脚本技术要点（check 断言素材）
- **语言**: Perl 5, shebang `#!/usr/bin/perl`
- **模块**: Getopt::Long, Parallel::ForkManager, File::Basename, Cwd
- **命令行参数** (GetOptions): `-p`(product) `-s`(simulate) `-r`(runname) `-l`(liblist) `-b`(blockname) `-d`(description) `-g`(debug) `-q`(queue/LSF) `-u/-U`(update/force-update) `--tool`(simulator: xrun/uvs/ncverilog) `--psdr`(2PSD regression)
- **仿真器选定** (L78-103): 按 `$simulator` 决定 `$simlib`/`$probe_name`/`$lib_name`/`$tfile`
- **文件清单数组** (L239-311): `@lnfile`(TB/lib 文件) `@patterns`(test patterns) `@sdffile`(SDF) `@cpfile`(copy 文件) `@configfile`(配置)
- **netlist 模式** (L426-672): 链接 TB 文件/pattern/probe, SDF/PT 标注, 生成 verilogrun
- **仿真主线** (L674-806): `-s` 时执行的核心入口, 决定本地跑还是 bsub 提交 LSF
- **runsim sub** (L808-1045): 单个 regression 的完整执行（fork manager 并行跑 patterns）
- **genrunfile sub** (L1351-1658): 最核心——生成 `verilogrun` (csh 脚本, 真正调 xrun/uvsim 的命令)
- **辅助 subs**: gentblnfile/genpatternsfile/gensdffile/gentbcpfile/gentbprobefile (L1049-1230), gentbconfigfile/getinfortbconfig (L1231-1350), rmworklib/gensdfrunfile/netlistrunfile/genptverilognetlist/netlistwaitprogress/genptsdftcl/simrc_/gen_2psd_regression (L1659-1924)

## 参考解 (agent 产出)
- 文件: `/home/e0039102/Desktop/vsim脚本逐行注释学习参考.md` (3456 行, 18 大节)
- 结构: 一(模块加载) 二(GetOptions) 三(环境采集) 四(仿真器选定) 五(帮助文本) 六(2PSD+envconfig) 七(arch/proj解析) 八(文件清单数组) 九(目录准备) 十(更新模式) 十一(netlist模式上半) 十一补(SDF/PT) 十二(仿真主线) 十三(runsim) 十四(备料gen* subs) 十五(配置拷贝) 十六(genrunfile上半) 十六补(genrunfile下半) 十七(其他工具sub)
- 每节: 原文 Perl 代码块 + 逐行中文注释（`# [Lxxx] 解释`）+ 段落说明

## Case 计划 (DEBT → 下轮合成)
- **task_id**: `VsimScriptAnnotateProduce-001`
- **domain**: schematic_netlist
- **deliverable**: `outputs/submit.zip` 含 `vsim_annotate.md`（逐行注释参考文档）
- **attachments A** (SUT 可见): 精简版 vsim 脚本（~400 行 Perl, 保留骨架：GetOptions + 仿真器选定 + 文件清单 + netlist 模式 + 仿真主线 + runsim + genrunfile + 2-3 个 gen* subs）+ setup_scripts.sh（39 行）+ 项目目录结构说明
- **hidden B**: 不同产品线的 vsim 变体（如 DDR5 vs DDR6, 或 uvs vs xrun 主导, 端口/参数集不同, genrunfile 结构不同）
- **check** (≥10 断言):
  1. zip 内有 vsim_annotate.md
  2. md 覆盖 GetOptions 段（识别 -s/-r/-q/--tool 等参数）
  3. md 识别 vsim 是 Perl 脚本 + 用 Getopt::Long
  4. md 识别仿真器三选一（xrun/uvs/ncverilog）+ 按 --tool 决定目录名
  5. md 覆盖文件清单数组段（@lnfile/@patterns/@sdffile）
  6. md 识别 netlist 模式（链接 TB/pattern + SDF/PT 标注）
  7. md 识别仿真主线（-s 触发, 本地 vs bsub LSF 提交）
  8. md 覆盖 runsim sub（单 regression 执行 + Parallel::ForkManager 并行）
  9. md 覆盖 genrunfile sub（生成 verilogrun csh 脚本）— 最核心
  10. md 对 hidden B 的 vsim 变体同样覆盖上述结构（B 与 A 在参数集/genrunfile 结构上不同, 测泛化）
  11. 退化提交（空壳/只打印标题/删 genrunfile 段）FAIL
- **L 层**: L1（离线文本分析, Python/Perl 解析）; 可选 L2.live（真跑 vsim -s 验证注释准确性, 但 vsim 依赖完整 TB 环境, judge-side 构造成本高, 暂判 L1）
- **test_rationale**: 11 条断言：①zip 含 vsim_annotate.md ②md 识别 Perl+Getopt::Long ③md 覆盖 GetOptions 参数(-s/-r/-q/--tool) ④md 识别三仿真器(xrun/uvs/ncverilog)+--tool 决定目录 ⑤md 覆盖文件清单数组(@lnfile/@patterns/@sdffile) ⑥md 识别 netlist 模式(链接TB+SDF/PT标注) ⑦md 识别仿真主线(-s触发+本地/bsub LSF) ⑧md 覆盖 runsim(单regression+ForkManager并行) ⑨md 覆盖 genrunfile(生成verilogrun csh) ⑩md 对 hidden B 变体覆盖同结构(B参数集/genrunfile不同) ⑪退化提交(空壳/只打印/删genrunfile段)FAIL

## pkn 可达性突破（本轮关键发现）
- r2258 判 "pkn00x automount 失效, 113/120 fresh D session 不可达"
- **本轮 r2279 实测**: pkn001 (10.129.2.10) `ls` + `head` + `scp` 全部成功（adaml/e0039102/sijialv 等用户目录可读）
- pkn003/004/005 同样可达（wellesc/jiashengz/e0039102 等目录 ls OK）
- r2258 的 "head ENOENT" 问题已消失——automount 已修复
- **影响**: r2258 标记为不可达的 113 个 pkn fresh D session 现在全部可达, 是 fresh pool 的重大补充
- **后续**: 下轮可批量 claim pkn 上的 fresh D session（需先与 combined 4-shard ledger 去重, 本轮已确认 top 20 中 2 个 truly fresh）
