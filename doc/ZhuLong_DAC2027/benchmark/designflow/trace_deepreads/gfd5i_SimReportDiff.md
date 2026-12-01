# trace_deepread — gfd5i (SimReportDiff-001)

- **session**: `1795423707660_gfd5i.messages.json`
- **user/host**: max7c @ hfeg0pkn004
- **mc**: 10 (verilog:72)
- **agent**: lead (cline v3, policy-engine enforced)
- **nmsgs**: 10 (session cut short — agent still setting up, no deliverable produced)
- **scansync**: scan=041358 SAME_LATEST (sessions=11168 / mc10=5432 / mc30=4158 / users_mc10=637 / shard_A_pool_mc10=3206, summary_stats 未刷新)

## 用户意图（msg 0 原话）
> /rundata/ddjoc/V0/simdir/verilog/max7c/verilog.lpddr5.ddjoc.Nov17/report_1123/final_report.csv 和 /rundata/ddjoc/V0/simdir/verilog/max7c/verilog.lpddr5.ddjoc.20260410/report_0413_1/final_report.csv 的区别

max7c 想对比两次 LPDDR5 verilog 仿真跑分的 `final_report.csv` 之间的区别（Nov17 report_1123 vs 20260410 report_0413_1）。

## trace 流（关键 tool calls）
- msg1: agent get_agent_policy_status + list_allowed_files 两个 report 目录
- msg3/4: 两个目录的 listing 暴露了完整产物集（每个 report_<tag>/ 含 async_detail.txt / async_risk.txt / final_report.csv / final_report.csv.waive / no_async.txt / not_cover.txt / partial_cover(_detail).txt / summary.txt / timing_and_async_risk(_detail).txt；第二个目录多 filterResult.csv + Wesign_Async.csv）
- msg5: agent 尝试 run_approved_command(shell-runner) → 报错 "Dynamic profile requires filePath"
- msg7: agent read_files 两个 summary.txt + 尝试 run_approved_command(python-runner, /home/max7c/.cline/inspect_csv.py) → 文件不存在
- session 在 msg9 截断，agent 尚未产出对比结果

## final_report.csv 格式推断
（真实文件 /rundata 权限仅 max7c 可读，e0031982 scp/ssh 均 Permission denied；从目录 listing + 同族文件名推断格式）
- 列: case, category, async, timing_risk, coverage, waived, note
- case = test case 名（唯一键）；async=PASS/RISK/NA；timing_risk=NONE/LOW/MED/HIGH；coverage=FULL/PARTIAL/NOT_COVER；waived=Y/N；note 含逗号可能

## 子任务物化
取「可复用的结构化对比脚本」子任务造题：输入两份 final_report.csv，输出 JSON diff（common/added/removed/changed/unchanged + per-report stats）。B 档 synthesized（A 档 prompt trace-faithful 用 max7c 原话路径；数据 synthesized 因真实 /rundata 文件仅 max7c 可读）。

## 交付
- case_id: SimReportDiff-001, domain=verification, layer=L1, judge_layers=[L0,L1], grade=B
- 交付物: report_diff.py（纯 stdlib, csv.DictReader 解析, python3 report_diff.py <a.csv> <b.csv> <out.json>）
- A(可见)= report_old.csv(14) + report_new.csv(16); 隐藏 B= report_old_B.csv(13) + report_new_B.csv(15)，同格式不同 case/取值
- check 13 断言（见 case JSON test_rationale）
- 自验: ref PASS(13/13) + 3 negative(empty/print_only/hardcode_b)全FAIL + negative_selftest过 + SKIP_RUN框架部署干净无泄漏(611→612 A cases)

## 选料坎坷
- 池 `/tmp/a_truly_free_all.tsv` 20 候选（r1836 后余 19）。首取 vyspz(t0003060@hfeg0plg11 mc21 .def:21;pex:20;rtl:6) 深读发现是**计量经济学/社科研究设计**任务（多期 DID + fsQCA 分析政府公共数据开放与企业价值创造效率），非 EDA → scan 关键词 .def/pex/rtl 来自 agent 列桌面文件误命中 → PARKED(wrong-domain)。
- 改取 gfd5i(max7c@hfeg0pkn004 mc10 verilog:72)：msg0 即真实 EDA（对比两份 LPDDR5 sim final_report.csv），干净 produce-task。
- 5hfzg(二叉搜索树算法 python)、c8pj3(Patron_analysis)等亦疑似 false-positive，未深读。

## 纪律
0 改既有 check.py / 0 碰别 shard / 仅提交 A 侧文件 + 新 case。.75 REACH_OK (open_session 秒级 + ssh hfeg0pkn004 scp gfd5i 18KB RC0; /rundata 权限拒属预期)。
