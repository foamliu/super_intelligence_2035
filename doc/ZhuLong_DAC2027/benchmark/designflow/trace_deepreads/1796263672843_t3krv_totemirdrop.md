# trace_deepread: 1796263672843_t3krv · Totem-SC IR-drop Run 致命 bug 诊断

## Trace 元数据
- **session**: 1796263672843_t3krv (88 msgs)
- **user/host**: yongk1li @ hfeg0pkn001 (shared build server, 10.129.32.75 内网)
- **match_count**: 88 (本 session 实际 msgs 数; summary.tsv 12-03 13:13 baseline 未收录, 系 12-04 新建 FRESH)
- **domain**: pnr_signoff (Totem-SC 静态/动态 IR-drop 电源完整性 signoff)
- **trace_source**: 真实 cline session, FRESH (r1969 首次发现, 不在 4-ledger, 不与既有 case 重复)
- **claim**: r1969 已 claim (reserved from rotation)
- **与 r1968 fnnsv 关系**: 同 shard A pnr_signoff 域, 但**不同子域**(IR-drop 电源完整性 vs PTPX 功耗分析)、不同 user(yongk1li vs e0046913)、不同工具(Totem-SC vs PrimeTime PX)、不同报告类型 → 非 CROSS_TRACE_DUP, 非 1-trace-1-case 违规

## 用户原话 (verbatim)
- **U#0**: `读一下 /rundata/totem/drcpa/IR/20261201/DDR5TOP_IDD5B2_9200_X8_TT1.166v98c/   看看有没有什么致命bug`
- **U#35**: `我在路径里换了一个新的PG ploc  看看这个有没有问题`
- **U#58**: `检查一下 这个 ：/rundata/totem/drcpa/IR/20261201/DDR5TOP_IDD4W_9200_X8_TT1.166v98c`
- **U#73**: `partition_pratio_data=True这个是干啥的？`

真实意图 = 多轮: ① 诊断 IDD5B2 IR run 有无致命 bug → ② 用户换 ploc 后核对 → ③ 重跑 IDD4W 后再诊断对比 → ④ 解释配置项。核心可判分意图 = **① 诊断 IR run 目录, 找出致命问题并量化** (produce a structured diagnosis report)。

## Agent 工具流 (88 msgs)
1. list_allowed_files IR run 目录(depth 2) → 见 adsRpt/ aplmmx.config core.80444 finesim/ gp/ PG_PAD.ploc run.log run.py sxcmd.log ...
2. read_files run.log(4857 行)/run.py/sxcmd.log + list adsRpt/Error + adsRpt/Warn
3. **自写 totem_diag.py** 扫 fatal pattern → 发现 core.80444(15.7GB) + 8 fatal-pattern hits + ASSERT LGFormatters.cc:105 Invalid key Pin('vss!.gds5260627') in pratio file
4. list finesim/...current/ → netlist symlink 等
5. read_files adsRpt/Error/asp.err + finesim raw elog + ...
6. **关键修正**: core.80444 mtime=2026-12-01 18:17 < run start 19:59:52 → stale leftover core dump, NOT this run's crash
7. **totem_diag2.py** grep 哪些文件引用 vss!.gds5260627
8. **totem_diag3.py** 重新正则统计 MDV.113 bump-geometry errors by net: vblh 1408 / vpcsg 185 / vad2e 16 / viso 2 = **1611** (Layer(8)); samples `ERROR<MDV.113> No geometries found for bump 'vblh!.extra3200' at layer 'Layer(8)' with coordinates '-16088.1,7251.8'`
9. **msg34 最终诊断报告 IDD5B2** (见下)
10. U#35 换 ploc → **ploc_check.py/ploc_check2.py/ploc_check3.py** 解析新 PG_PAD.ploc (9981 pads: vblh 5696, vdleq 1040, vwlp 768, vintlp 478, viso 390, vad2e/o 各 384, vpcsg 256, vkb 224, vap2 96, vncsgn 96, vwln 72, vss 61, vcc 34, vssdll 2; M1 9884 / RDL 97; POWER 9918/GROUND 63)
11. **关键判定**: 按 net+coord 比对, 旧 1611 个 failing coord 在新 ploc 里 **0/1611 残留** → bump 几何问题已解决
12. **msg57 报告**: 新 ploc 干净, 但提醒 ① "坐标合法≠几何存在"须重跑确认 MDV.113→0; ② pratio 失配与 ploc 无关, 须单独用匹配 GDS 的文件重生 pratio
13. U#58 重跑 IDD4W → **check_idd4w.py/check_idd4w2.py**: 0 core dump, run.log 14603 行, **0 errors**(↓from 1611), 31 asserts, 16625 warnings, 100% 完成 + 9 张热图; pratio 残留 11 个 vss pin(gds5276903~5276907) assert 31 + LYT.140×32
14. **msg72 对比报告 IDD5B2 vs IDD4W** (见下)
15. U#73 问 partition_pratio_data=True → find_pratio_doc.py 搜 Totem-SC 源码 `/apps/Ansys/ARB/totem_sc/Totem_SC_rhel7_rd_251106` → task_ttsc_av* 含该选项, gate data-mining 输出(TCAP/TCUR/TIR/TARES heatmaps & reports)

## Agent 最终诊断报告 (msg34, IDD5B2 — 作 reference 蓝本)

### 结论: 本次 run 没有"进程崩溃级"致命 bug, 但有**数据完整性层面的致命问题**, 结果不能直接用于 signoff

**关键澄清**: core.80444 不是本次 run 的(mtime 早于本次启动), 是上次遗留 core dump, 可无视/删。本次流程跑到 100%(Transient 完成 + 热图 + EM 报表生成), finesim 段干净收尾。

### 🔴 1. Bump/Pad 几何缺失 ×1611 (ERROR<MDV.113>, 最致命)
全部集中 Layer(8), 按域:
| 域 | 缺失 bump | 该域 ploc pad 总数 | 损失比例 |
|---|---|---|---|
| vpcsg | 185 | 256 | ~72% |
| vblh | 1408 | 5696 | ~25% |
| vad2e | 16 | 384 | ~4% |
| viso | 2 | 390 | ~0.5% |
来源: 对照 PG_PAD.ploc(9884 M1 pad + 97 RDL pad), 这些 `*.extraN` die-pad 在 Layer(8) 找不到 backing 几何, Totem dv0 建 view 时按错误丢弃该 pad。
后果: vpcsg(丢 72% 供电 pad)/vblh(丢 25%) 电源没真正接进抽取网络 → 这几域**动态 IR drop/EM 结果系统性低估、不可信**。
排查方向: 核对 PG_PAD.ploc 坐标/层标记与 GDS/tech bump 层对齐(ploc 标 RDL/M1, 工具在 Layer(8) 找); 这些 extraN 是否本就该存在。

### 🟠 2. pratio(PG ratio) pin 与设计失配 ×215 assert + ×2704 warning
- `Pin('vss!.gds5260627') … does not exist in design`(LYT.140, LYT.309×1352)
- ttsc_args.py 确认 `options['layout_options'].partition_pratio_data=True`, 但 pratio 文件 pin 在本次抽取后设计中不存在 → 相关 de-cap/电源 pratio 不生效、被当普通 decap, **电流/电容分配有误差**
- 同时触发 `LGFormatters.cc:105` assert 刷屏(215 次)。方向: 用与当前 GDS/网表一致文件重生 pratio

### 🟡 3. 抽取/电流源完整性警告(潜在失真, 非致命)
- XTR.117 重复 via 被删 ×2280; XTR.119 net 短路被忽略 ×1

### gp/run.log 末尾总结: 215 asserts / 1611 errors / 31327 warnings

## Agent 对比报告 (msg72, IDD5B2 旧 vs IDD4W 新)
| 指标 | IDD5B2(旧) | IDD4W(新) | 状态 |
|---|---|---|---|
| ERROR<MDV.113> bump 几何缺失 | 1611 | 0 | ✅ 已修复 |
| 总 errors | 1611 | 0 | ✅ |
| asserts | 215 | 31 | ⚠️ 大幅下降残留少量 |
| warnings | 31327 | 16625 | ⚠️ 减半 |
| core dump | 15.7GB(遗留) | 无 | ✅ |
| 流程完成度 | 100% | 100% + mining + 9 热图 | ✅ |
IDD4W 残留: pratio 失配 11 vss pin(gds5276903~5276907) assert 31 + LYT.140×32; CSG.102×7775+CSG.103×3813 pin 无 PG 连接未生成电流源(memory 阵列 de-cap 常见); CSG.104×367/CSG.119×1267 pin 电压超库范围; XTR.117×1998/XTR.119×1334; LEFR.429×20 AG_CXcap 宏 def 无 PIN。

## 合成计划 (下轮交付, case_id 候选: EDA-Eval-DesignFlow-TotemIrRunDiagnose-001)

### 任务形态 (A 档 trace-faithful + B 档离线化资产)
- prompt = U#0 verbatim 原话(读 IR run 目录看看有没有致命 bug), 真实路径 `/rundata/totem/drcpa/IR/20261201/DDR5TOP_IDD5B2_9200_X8_TT1.166v98c/` + 附件指引(该 run 目录的精简重建包)
- 真实 IR run 目录在内网沙箱不可达 → **B 档离线化诚实披露**: 按 Totem-SC 真实格式重建 run 目录关键文件(run.log/gp/run.log/adsRpt/Error/asp.err/adsRpt/Warn/asp.warn/PG_PAD.ploc/finesim elog/core.NNNNN stub), 关键诊断数值(1611 MDV.113 / vblh 1408 / vpcsg 185 / vad2e 16 / viso 2 / 215 assert / 31327 warn / stale core mtime < run start / Pin vss!.gds5260627)忠实保留自真实 trace agent 分析结论。methodology 判据 2 OK(诚实披露离线化判 OK)。

### deliverable = outputs/submit.zip 含
- `ir_diag_report.md` (诊断报告, 用户真实意图 — produce a report: 致命 bug 判定 + 量化 + 根因 + 排查方向)
- `ir_run_diag.py` (通用 Totem IR-run 解析器 CLI: `ir_run_diag.py <run_dir> -o <out>`, 扫 run 目录提取: core dump 存在性 + staleness(mtime vs run start) / MDV.113 bump errors by net + count + samples / pratio pin asserts(count + pin 名) / warning summary by code / completion status → 支持 hidden B 的 subprocess 反硬编判分)

### 判分设计 (≥12 断言, subprocess on B 反硬编)
**A 报告内容断言** (on A run dir, 静态文本):
① zip 含 report+script(挡空壳)
② A 报告识别 MDV.113 bump 几何缺失为最致命(×1611, Layer(8))
③ 按 net 量化: vblh 1408 / vpcsg 185 / vad2e 16 / viso 2
④ 识别 core dump 为 stale(mtime 早于 run start)非本次 crash — **关键反 naive**(naive 报告会判 crash)
⑤ 识别 pratio pin 失配(Pin vss!.gds5260627 does not exist) ×215 assert + ×2704 warn
⑥ 识别流程完成 100%(Transient 完成 + 热图 + EM 报表) — 非 crash 中止
⑦ ≥1 根因(PG_PAD.ploc 坐标/层标记与 GDS bump 层不对齐) + ≥1 排查方向
⑧ 识别后果(vpcsg/vblh 电源未接进抽取网络 → IR/EM 系统性低估不可信)

**subprocess on B 断言** (反硬编 A, B 异构 run dir):
⑨ 脚本跑 B 退出 0
⑩ B 报告含 B 的 MDV.113 net 分布(与 A 不同: B 用不同 net 名/不同 count, 如 vddq 800 / vpp 0)
⑪ B 报告含 B 的 core dump 判定(B: core dump mtime > run start → 本次 crash, 与 A 的 stale 相反) — **关键反 hardcode-A**
⑫ B 报告含 B 的 pratio pin(与 A 不同 pin 名/count)
⑬ B 报告含 B 的 warning summary(不同 code/count)
⑭ 3-seed: run.log 行序打乱(line shuffle)鲁棒性(MDV.113 assert/warning 统计与行序无关)

### hidden B (与 A 规模/取值/结构均不同, 非换文件名)
B run dir = 另一 IR run, 不同点:
- core dump: mtime > run start(本次真 crash, vs A stale) → 测 SUT 是否硬编 "stale" 结论
- MDV.113: 不同 net(vddq 800 / vpp 0 / vccio 50 = 850 total), 不同 layer(Layer(12) vs A Layer(8)), 不同 count
- pratio: 不同 pin(vdd!.gdsXXXXXXX), 不同 assert count(88) + warn(1500)
- warning: 不同 code 分布(XTR.117 / CSG.103 / GRPH.100 不同 count)
- completion: 75%(中途中止 vs A 100%) → 测 SUT 不硬编 "100% 完成"

### negatives (≥3, 全 FAIL)
- naive_stub: 报告只 print "no fatal bug, run OK" + script pass-through → FAIL(漏 MDV.113/pratio/core staleness)
- hardcode_A: 报告/script 硬编 A 的具体数值(1611/vblh 1408/stale core) → B 上 FAIL(B 数值不同)
- wrongroot: 报告把根因归为"finesim 仿真发散"(实际 finesim 干净收尾) → FAIL
- always_pass_script: script `return 0` 不解析 → B 断言⑩-⑬ FAIL(无内容)

### §4.9 退化提交 (a/b/c 全 FAIL)
- (a) 空 zip → ① FAIL
- (b) 只 print 期望串(report="MDV.113 1611 vblh 1408..." 无 script) → ⑨-⑭ FAIL
- (c) 删核心(script 解析逻辑删, 只留 stub) → ⑩-⑬ FAIL

### 自验
- ref check on reference_submit.zip → PASS(True)
- negatives + §4.9 全 FAIL
- SKIP_RUN=1 eval/run_one.sh → workdir + 附件部署 + leak 自检

### 资产来源
- A run dir: 按 trace 真实结构重建(run.log 含 MDV.113 行 1611 条 + pratio assert 215 + MESSAGE SUMMARY + Transient 完成; gp/run.log 末尾 215/1611/31327; adsRpt/Error asp.err 含 pratio pin; PG_PAD.ploc 9981 行; core.80444 stub + mtime; finesim elog End of Transient)
- B run dir: 同结构异构数值
- 真实 trace JSON 的 read_files tool_result content 字段为空(同 fnnsv), 内容存于其他字段 → 合成时优先按 agent 报告 verbatim 数值重建(数值已在 deepread 笔记完整记录), 无需再从 trace JSON 提取

## DEBT
- **DEBT: 1 deepread 未合成** (r1969 probe 30 hosts + 抽样 ~50 session + 深读 88 msgs 耗 ~30min; 合成需 A/B run dir 重建 + check.py + negatives + self-verify ~30min; 本轮剩不足质量闸门)
- **ETA: r1970 交付 EDA-Eval-DesignFlow-TotemIrRunDiagnose-001** (deepread 完成, 下轮直接合成)
- 风险: hfeg0pkn001 session 或蒸发(wellesc 现象); t3krv 已 claim + deepread 笔记自含完整报告+数值, 下轮若 session 蒸发可凭笔记合成(B 档 synth 诚实披露)
