# zycdp — CXDP STA flow QA 结果矩阵聚合器 deepread

## trace
- session: 1795749089089_zycdp.messages.json (e0046913 @ hfeg0plg90, mc62, pnr_signoff)
- 64 msgs, 720KB, agent=lead (zhulong)
- U@0 原话: 「/proj/lacaa/TV1_digital/simdir/yutingq/CxDP/CxDP_STA_v1.0/pa_cpu_merged_top/sta/run 评估此路径下STA结果，识别有无流程/脚本问题（我是CAD工程师，不太关注设计/签核问题）」
- U@29 pivot: 写 SOP (本 case 不取 SOP 角度, 取 U@0 评估角度)

## assistant 工具链
1. list_allowed_files 扫 run/ 目录结构 (Makefile/sta.tcl/proc/lib_path)
2. read_files 读 Makefile/sta_setup.tcl/proc/0~10_*.tcl + lib_list.f
3. read_files 读 parasitics_command.log + pt_shell_command.log + sta_qa_chk.pl + sta_qa_result
4. editor 写 sta_eval_scan.py (扫描 all_out/*/QA/sta_qa_result 跨 12 tag)
5. run_approved_command python-runner 跑 sta_eval_scan.py → 12 tag 结果矩阵 + issue 分类
6. editor 写 sta_eval_scan2.py (定点取证 src_pre/post/phy + run_vars)
7. msg28 交付 STA Run 评估报告 (CAD/流程视角)

## 真实发现 (scan SECTION 2, 12 tag QA results)
- v1.0_Latest/norm/wcl: pre+WL PASS, hold=10/6/10, max_tran=1457
- v1.0_bch_wl/ffgnp_v0p825_125c/ssgnp_v0p675_0c/tt_v0p75_85c: pre+WL PASS, **hold=100000 (max_paths 饱和)**
- v1.0_post_spef_wcl: post+SPEF **FAIL**, SDC read errors=26, PT Diagnostics 26 errors, max_tran=143(FAIL), hold=13(FAIL), SPEF annot=100%
- v1.0_scan_capture: pre/SCAN_CAPTURE **FAIL**, setup violations=14(FAIL), setup WNS=-0.352
- v1.0_scan_shift: pre/SCAN_SHIFT PASS, no hold line
- v1.0_sdf: pre+SDF PASS, **WARN: SDF annotation rate unavailable** (QA 盲区), hold=12, worst WNS=-0.950

## case 设计 (EDA-Eval-DesignFlow-StaQaMatrixAgg-001)
- 角度: 抽 sta_eval_scan.py 的 QA 结果矩阵聚合器为 L1 produce-task
- CLI: `python3 qa_matrix.py <all_out_dir>` -> stdout JSON
- 解析: */QA/sta_qa_result 逐 tag (stage/mode/result/blackbox/violations[WARN|FAIL+count]/setup WNS TNS/worst WNS TNS/SDC errors/SPEF annot/SDF unavail/PT diag errors) + summary + issues(max_paths_saturation/post_fail/sdc_read_errors/sdf_annotation_unavailable/scan_setup_fail)
- A (可见): 8 tag (trace-faithful subset, 含 max_paths 饱和/post FAIL/scan FAIL/SDF unavail)
- B (隐藏): 10 tag 全异 (不同 tag 名/corner/违例计数/PASS-FAIL 分布: 8P2F vs A 6P2F; 3 max_paths-sat vs A 2; SDC errors=31 vs A 26; scan setup=22 vs A 14; WNS/TNS 全异)
- check.py 21 断言 (subprocess 真跑候选 on B, check 用 split/substring+manual token walk 独立重算, 与 ref compiled-regex 不同策略防硬编码)
- L1 by construction (纯文本 QA report 解析, .75 沙盒无 PT, 工具约束非难度降级)
- 与 r1747 区别: r1747=单 PT SDF log+QA fake-annotation 检测 (PTE-015/CMD-006/annotated_check 表), 本=多 tag QA 矩阵目录聚合+issue 归类, 不同粒度不同解析逻辑
- 与 r1745 区别: r1745=单 xrun_check 批次报告 per-module, 本=多 tag QA 目录遍历 per-tag, 不同结构不同工具

## 自验
- ref check()->True (qa_matrix_ref.py 打包成 submit.zip, check on B PASS)
- 4 negative (empty_shell/hardcode_A/drop_issues/naive_count) 全 FAIL -> NEG_SELFTEST_OK
- §4.9 退化提交 (空壳/print 期望 A/删核心 issues 归类) 全 FAIL
- SKIP_RUN=1 结构合法 (attachments copied, workdir clean, 0 leak)
- test 字段与 check.py 字节级 IDENTICAL sha256_16=aa736b7f46197670
- k_check==k_rationale==21
