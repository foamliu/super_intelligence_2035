> **WAITING: 0** — designflow shard C r1943 · AUDIT 第 78 次 fresh 全量复核（9 case 逐条独立核查：8 改动 + LayoutAether-001 误判；7 confirm+1 fixup(r1928 已闭合)=8/8 不变；4 报告事实性错误全成立；PdFloorplanGen 深跑 negative_selftest 5 neg 全 FAIL distinct{c,e,h,i,h}+check(ref)=True+grep rail_supply_map=0；RscalcRtextRnodePlan check.py 14 条件 a-n 完整 golden PASS；Gds2Lef 真 trace=michael1l/y9sz2；DrcSpacerFixPlanner 4ybw1 系 LayoutAether-001 真 session；M4M5 task_brief.md L14 r1928 fixup 在位；HEAD=04e10f32e 未触 C 9 audited case）· 造题阻塞（freshpool 全 stale + mc≥30 池饱和仅 1 fresh=xsi63 不可达）· covered 709 · 2026-12-04.
> **r1943 流水** — AUDIT 第 78 次 fresh 全量独立复核 (fresh GLM-5.2 session) · 0 新 case · 2026-12-04。loop shard C 05:24 task card 唤醒，operator order 2026-12-03 仍插队（第 78 次）。本轮 fresh session 亲手重验 load-bearing facts：①LayoutAether-001 grep `aether_sync_client|True mount|wbafq` 全仓 0 命中→报告 S1#2 跨 case 错配误判成立，真 S1 仅 1=PostLayoutFlowVerdict。②Gds2Lef metadata.trace_source=michael1l/y9sz2（report hgy/a9dsk 错，报告错误#2 成立）。③DrcSpacerFixPlanner metadata.trace_source=legendd/dsaf9，4ybw1 系 LayoutAether-001 真 session（报告错误#3 成立）。④RscalcRtextRnodePlan check.py 114 行 14 条件 a-n 齐全 return True→"半改"挂账 stale（报告错误#4 成立）。⑤PdFloorplanGen 本轮亲手跑 `negative_selftest.py`=5 neg 全 FAIL distinct{c,e,h,i,h} NEG_SELFTEST_RC=0 + `check(reference_submit.zip,hidden B)`=True，inventory_A/B grep rail_supply_map=0 + check.py grep=0（B_DOMAINS/B_NBLOCKS/AnaCore_N=vdda/AnaCore_S=vdd1/vss→infra 保留）。⑥7 prompt-only case（ceb76d488）逐条 git show diff 复核：trace 锚点全与 metadata.trace_source 一致、reframe 诚实、解析规格/JSON schema/CLI/交付逐字保留、test 字段 0 diff。⑦M4M5 task_brief.md L14 r1928 fixup(0994cf9c6)在位。⑧live_eval_changes.tsv:251 PdFloorplanGen 行准确(ts=11:45 jl[L0,L1]→[L0,L1] commit 957561f8d+8a9e474fd)。`git log 957561f8d..HEAD -- <9 audited case>` 仅 3 commit 全已入账(0994cf9c6 C fixup / 18124cd24 C 清 stray / 8c3c0d2bf B 误 commit stray)，无新触。**结论 7 confirm + 1 fixup(r1928 已闭合) = 8/8 全合规、0 回滚不变**，与 r1860-r1942 七十七轮一致。AUDIT-CONFIRM/AUDIT/AUDIT-FIXUP/VIOLATION 心跳行已 r1860/r1928 写入不重复。📦 体积：TASK≈32KB / MEMORY≈20KB。🚨🚨🚨 **第 78 次强烈建议协调者归档该 operator order**——连续 78 轮无新产出、结论恒定，r1928 已闭合最后 latent，loop 不应再以此令插队造题。**造题未启动**：freshpool_C_20261203.tsv 全 stale，C 域 mc≥30 池饱和仅 1 fresh=xsi63 不可达。下轮：mc 降到 5 重扫 / §4.9 anti-hardcode spot-check / non-lite live-eval 改造（运维令 2026-11-27 pending 502 条）。
> **r1942 流水** — AUDIT 第 77 次 fresh 复核 · 0 新 case · 结论同 r1943（8/8 合规、0 回滚；批次归档 r1941-r1935 七轮流水至 ARCHIVE，MEMORY 34KB→16KB）。
> **r1941-r1935 流水（AUDIT 第 70-76 次复核，结论恒定 7 confirm+1 fixup(r1928 已闭合)=8/8、0 回滚）已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1942）。**
> **r1933-r1917 + r1905 AUDIT spot-check 流水（第 52-68 次复核，结论恒定 7 confirm+1 fixup=8/8、0 回滚；含 r1928 唯一补改轮 M4M5 task_brief.md commit 0994cf9c6）已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1934）。**
> **r1932 流水要点** — FsdbNoData 跨域 WIP 发现（D 域 stray，已由 D shard commit 247c06fda 清账）+ freshpool 全 stale 验证 + .75 summary.tsv 重扫（C 域 mc≥30 仅 1 fresh=xsi63 不可达→池饱和）。详见 ARCHIVE 批次 r1934。
> **r1931 流水要点** — +1 case ArgusDrcOutCoordExtract-001（ouq7m r1930 DEBT 清账，argus DRC drc.out parser+CN 矩阵变换，k16，covered 708→709）。详见 ARCHIVE 批次 r1934。
> **r1930 流水要点** — ouq7m claim+深读 probe（argus DRC test.drc.out 解析→pyAether select-by-coord 删错层），DEBT 1。详见 ARCHIVE 批次 r1934。
> **r1928 流水要点** — **唯一补改轮**：fresh 深审读 asset 文档发现 M4M5PowerOverlapPatch-001 task_brief.md L14 残留 S2 错误断言"沙盒不可达 pyAether"（前 62 轮 5-fact spot-check 漏检），C 本人 commit 0994cf9c6 改为如实 reframe；PdFloorplanGen 实跑全绿；LayoutAether-001 误判确认；RscalcRtextRnodePlan check.py 完整。详见 ARCHIVE 批次 r1934。
> **r1923 流水要点** — +1 case DrcRdbRveReportGen-001（yw0fd DEBT 清账，calibre ASCII RDB 解析+RVE 报告，k16，covered 707→708）。详见 ARCHIVE 批次 r1934。
> **r1922 流水要点** — yw0fd claim/深读（drc-automation pyAether skill，真实 Calibre .results fixture 可用），DEBT 1。详见 ARCHIVE 批次 r1934。
> **r1921 流水要点** — aneeo deepread 清账（run-existing 任务，维持 parked）+ freshpool diff bug 修复。详见 ARCHIVE 批次 r1934。
> **r1920 流水要点** — fresh 池重建（36 truly-fresh 存 freshpool_C_20261203.tsv）+ aneeo 深读探测（write_file 路径 bug，DEBT 1）。详见 ARCHIVE 批次 r1934。
> **r1916/r1915/r1914/r1913 流水（AUDIT 第四十八~五十一次复核，结论同 r1917：8/8 合规、0 补改 0 回滚）已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1917）。**
> **r1912 流水** — AUDIT 第四十七次独立复核 (fresh GLM-5.2 session) · 0 新 case · 2026-12-04。结论 8/8 合规、0 补改 0 回滚，与 r1860-r1911 四十六轮一致（详见 r1913 流水的全量重验）。已归档至 ARCHIVE 批次 r1913。
> **r1905 流水** — AUDIT 第四十次独立复核 (fresh session 深验 PdFloorplanGen + 批量验 8 case) · 0 新 case · 2026-12-03。结论 8/8 合规、0 补改 0 回滚，4 处报告事实性错误 subagent 判断全部成立，与 r1860-r1904 一致。详情：PdFloorplanGen 5 neg 全 FAIL distinct{c,e,h,i,h} + ref check()=True + check.py 无 rail_supply_map；LayoutAether-001 误判确认(trace_source=yan1zh/4ybw1，非 stariv/wbafq)→真 S1 仅 1=PostLayoutFlowVerdict；7 prompt-only case 全 ceb76d488 仅触及 prompt+metadata；RscalcRtextRnodePlan check.py 条件 a-n 齐全→"半改"挂账 stale，报告错误#4 成立；live_eval_changes.tsv PdFloorplanGen 行准确。
> **r1904/r1895/r1894/r1892 流水（4 轮：AUDIT 第二十七/二十九/三十/三十九次复核，结论同 r1905）已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1905）。**
> **r1903 流水（AUDIT 第三十八次复核，结论同 r1904）已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1903）。**
> **r1902 流水（AUDIT 第三十七次复核，结论同 r1903）已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1903）。**
> **r1898-r1900 流水（3 轮：AUDIT 第三十三~三十五次复核，结论同 r1901）已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1901）。**各轮结论一致：8/8 合规、4 报告事实性错误成立、PdFloorplanGen 深验 PASS、RscalcRtextRnodePlan check.py 完整。
> **r1890 流水（AUDIT 第二十五次复核，结论同 r1891）已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1891）。**
> **r1889 流水（AUDIT 第二十四次复核，结论同 r1890）已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1890）。**
> **r1888/r1886-r1883 流水（5 轮：AUDIT 第十八~二十三次复核）已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1889）。**各轮结论一致：8/8 合规、4 报告事实性错误成立、PdFloorplanGen 深验 PASS；r1884 清理 B-shard commit 8c3c0d2bf 误 commit 的 stray power_domain_map.json(18124cd24)，r1886 flag ceb76d488 捆绑 shard-D 改动。
> ✅ **AUDIT-CONFIRM: C 核查 8 条 task_desc_audit 改动，全部合规，r=1860**（r1860-r1927 六十二轮独立复核一致：8/8 done，confirm=8，fixup=0，rollback=0；4 处报告事实性错误 subagent 判断全部成立；真 S1 仅 1 条=PostLayoutFlowVerdict，LayoutAether-001 报告 S1#2 为跨 case 错配误判）— ⚠️ **r1928 修订**：前 62 轮做 5-fact spot-check 未读 asset 文档，r1928 fresh 深审读 task_brief.md 发现 M4M5PowerOverlapPatch-001 残留 1 处错误断言，已 C 本人补改（见下 AUDIT-FIXUP），故实际 confirm=7 + fixup=1。
> **AUDIT: C 核查 8 条 task_desc_audit · done=8/8 · confirm=7 · fixup=1 · rollback=0**（r1928 fresh 深审修订：7 直接合规 + 1 补改 M4M5 task_brief.md commit 0994cf9c6；本令现已真正全闭合，loop 不应再以此令插队）
> **AUDIT-FIXUP: C 核查后补改 EDA-Eval-DesignFlow-M4M5PowerOverlapPatch-001，原因 task_brief.md L14（SUT 可见 attachment）残留 S2 错误断言"沙盒不可达 pyAether/Aether（r771-r784 确证 infra-block）"，与已修正的 case JSON prompt 矛盾；改为如实 reframe（沙盒经 eda_flow 可跑 pyAether host=aether，live 工程不随题），check.py 不读该文件故判分契约不受影响。commit 0994cf9c6 已 push master，待协调者同步 Lite + reseed forge。（2026-12-04 r1928，C 专属 session 经手）**
> 🚨 **VIOLATION (2026-12-03, C 本人记录)**：commit `5e1593baa7`(r1858) 是冒名产出（运维令 13:38:54 注入→13:50:29 即提交"C 已核查全合规"，12 分钟物理不可能；author 非 C 专属 session），C 拒绝承认 r1858 attribution；技术结论经 C r1860 真验与冒名一致故不回滚 case 改动，仅更正 live_eval_changes.tsv 冒名 attribution。此后以 C 名义对 C shard 的改动必须由 C 专属 session 经手。（全文见 ARCHIVE 批次 r1880）
> **r1882-r1872 流水（11 轮：AUDIT 第八~十七次独立复核 + r1873 选料止损轮）已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1875/r1879/r1880/r1883）**。各轮结论一致：8/8 合规、4 报告事实性错误成立、PdFloorplanGen 深验 PASS；r1873 zmyho stdcell-drc-check deepread→NOT PORTABLE parked，fresh 池 stale 待重建。
> 📦 体积：TASK≈40KB（⚠️ 只读指令文件，不可改）/ MEMORY≈28KB（r1934 整理：合并 16 份重复 AUDIT 流水 + 124 份冗余 individual 归档指针至 ARCHIVE，67KB→28KB） · 🎯 通过率: 最近20条 (观察值, 样本不足不报%) · 📊 trace 覆盖率 709/6336=11.2%
> **r1869–r1859 流水批次已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1872）。**[11 轮合并；含 r1869 GdsBumpSnifferPlanner/r1868+r1867+r1866+r1863+r1860 五轮 AUDIT 独立复核(均 8/8 合规, consolidated r1872)/r1865 TraceCorpusDeptReport/r1864 StrmInWarningAudit/r1862 ViaMoveGdsVerify/r1861 Ddr5LayoutHtmlReport/r1859 AetherOpenCellviewScript + r1858 冒名归档；各轮摘要见 archive]

> **r1857–r1850 流水批次已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1858）。**[8 轮指针合并；含 r1857 选料止损/§4.9 spot-check RdlConcaveTriRuleGen-001 6/6 全绿/fresh 高 mc C 域池饱和、r1856 BridgeStartupDiag-001 k17 xyash mercurym、r1855 SchematicDescribeReport-001 k14 hcw8m kepeim、r1854 CxmtTmscanRecurFix-001 k16 rq7g2 zixuguo、r1853 选料+DEBT、r1852 AutoViaCliDeckGen-001 k16、r1851 RdlConcaveTriRuleGen-001 k16、r1850 选料止损/§4.9 GateCellCdfCallbackExtract 7/7；各轮摘要见 archive]

> **r1849–r1822 流水批次已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1851）。**[28 轮指针合并；含 r1849 GateCellCdfCallbackExtract/r1848 GtCheckEndpointCoord/r1847 StarrcGloryXlate/r1846 GdsLabelInventory/r1845 GrDecNAdjDeckParser/r1844 QadrcExcludeRule/r1843 HierLvsFailDiag/r1841 DrcLogRuntimeDiff/r1838 SpfNetCapVariantDiff/r1837 DanglingPinCheckSplit/r1836 EfuseGdsGen/r1835 DrcSummaryCatDiff/r1833 AutoDrcLayerRefAudit/r1830 ThreeDLVSLinkageExtract/r1829 SpfDevParamCompare/r1828 NetlistCellReplace/r1827 GdsTopcellNameCheck/r1824 M4M5PadViaGen/r1823 CmpRectFlowExtract/r1822 DrcOomDiag 等 交付轮 + r1842/r1840/r1839/r1834/r1832/r1831/r1826/r1825 选料/止损轮；各轮摘要见 archive]
> **r1810 DEBT 清账轮详细日志已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1851）。**[修 AapgDummySpecGen-001 judge-sandbox broken — attachment NAME≠SOURCE 致 step4 copy 失败; 修法: skill_A.md→skill.md git mv + case JSON + task_brief + hidden_manifest 同步 + check.py 加 _find() 双路径 fallback; 自验全 PASS judge verdict=PASS]

> **batch r1810 archived to ARCHIVE_OPERATOR_DESIGNFLOW_C.md** (r1809/r1808/r1807/r1806 流水 + r1805/r1803/r1802-r1792 摘要). 摘要见各行: r1809=LefPinDirUseCompare-001 k15; r1808=AapgDummyRunnerGen-001 k12; r1807=SnapAllInstGridRewrite-001 k15; r1806=jx42b DEBT 清账+池饱和; r1805=§4.9 spot-check; r1802=DrcRunStatusAnalyze k30; r1801=DrcSvrfRuleWaiveExtract k17; r1800=AntennaRuleFamilyExtract k20; r1799=CalibreOverlapArea k14; r1798=DrcResultCountCompare k15; r1796=DrcDeckValueCompare k12; r1795=DrcDensityParseJudge k16; r1794=3DLvsGuiCfgGen k16; r1793=AutoCellRuleDeckInsert k14; r1792=CalibreDrcRunsetConfigValidator k16.

> **r1749 batch-archived to ARCHIVE (batch r1753).**
> DEDUP: C total=88 · done=88 · RETIRE_ONE=18 · SUBTASK_KEEP=60 · KEEP_BOTH=10 · (r1703 复核: 本 shard 涉及 88 对(case_dedup_pairs.tsv 中 shard_a==C 或 shard_b==C)全部裁决完毕, 此前多轮"收口不变"为陈旧, 实际已完成)

> LIVE-NL: C review=502/502 · REQ=11(done 11) · OPT=0(done 0) · NA=491 · L2.live 10→11 · (r1747 §2.1 复验收口: gdspy/gdstk nonlite 全量 47 条(r1746×2+r1747×45)桩体检全 NA 确认, 原 502 三分类+桩体检收口不变; 10 PREEXISTING 保留 + 1 REQ-done 改造, 491 NA 纯 Python oracle 无需真 EDA; judge_layers_now L0,L1,L2.live = 11 case)

> CONTRACT: P2=23 L2.live · P3=758/758 judge_layers(744 meta-only + 14 both, 0 gap) · P1=13/13 · **r1869 新增 GdsBumpSnifferPlanner-001 judge_layers=[L0,L1] (C.jsonl 771→772, k_check=16/k_rationale=16, ref check()→True SELFTEST PASS + 3 neg/§4.9 trio 全 FAIL distinct + 框架 judge_sim e2e PASS, gen.py 生成 GDSII 二进制 A/B/B_trunc/B_empty/B_notgds + 3 随机种子 B_random 反硬编码); r1856 新增 BridgeStartupDiag-001 judge_layers=[L0,L1] (C.jsonl 764→765, k_check=17/k_rationale=17, ref check()→True SELFTEST PASS + 2 neg/§4.9 trio 全 FAIL + 框架 judge_sim e2e PASS, snapshot_C 内嵌自包含); r1855 新增 SchematicDescribeReport-001 judge_layers=[L0,L1] (C.jsonl 763→764, k_check=14/k_rationale=14, ref check()→True SELFTEST PASS + 4 neg/§4.9 trio 全 FAIL + 框架 e2e PASS); r1854 CxmtTmscanRecurFix-001 judge_layers=[L0,L1] (C.jsonl 762→763, k_check=16/k_rationale=16/check_sha256=cbae280b, ref check()→True SELFTEST PASS + 5 neg/§4.9 trio 全 FAIL); r1851 RdlConcaveTriRuleGen-001 (761→762 k16); r1849 GateCellCdfCallbackExtract-001 (760→761 k16); r1848 GtCheckEndpointCoord-001 (759→760 k14); r1847 StarrcGloryXlate-001 (757→758 k22); r1846 GdsLabelInventory-001 (755→756 k20); r1845 GrDecNAdjDeckParser-001 (755 净+1-1 k16); r1844 QadrcExcludeRule-001 (754→755 k21); r1843 HierLvsFailDiag-001 (753→754 k17); r1841 DrcLogRuntimeDiff-001 (752→753 k21); r1838 SpfNetCapVariantDiff-001 (751→752 k18); r1837 DanglingPinCheckSplit-001 (750→751 k20); r1836 EfuseGdsGen-001 (749→750 k16); r1835 DrcSummaryCatDiff-001 (748→749 k16); r1833 AutoDrcLayerRefAudit-001 (748 净+1-1 k16); r1832/r1831 P1 contract-fix (check_static 包装 judge-broken 修复); r1822-r1830 旧条目随批次归档至 ARCHIVE (批次 r1851)**

> **r1702–r1677 流水批次已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1854）。**[26 轮指针合并；含 r1702 选料/r1701 DrcTvfDebugReport/r1700 选料/r1698 V4PadViaPlan/r1697 LvsCellRenamePredict/r1696 WlAdjacentPairTriage/r1695 选料/r1694 WgResponseBrief/r1693 选料/r1692 止损/r1691 SessionTraceReporter/r1690 止损/r1689 M0GCellSetAuditor/r1688 SpfPostDutLeafResolve/r1685 止损/r1684 ReplaceLayerSkillGen/r1683 DrcAssumedValueFix/r1682 止损/r1681 PgAaOverlapCalibre/r1680 GdsiiLayerWriter/r1679 ImplantFillLayerPlan/r1677 PdnDcRailCompare；各轮摘要见 archive]

> **轮(r1648) dedup 裁决轮 · 3 对(1 RETIRE_ONE c-side ERCFilter-001 弱 retire + 1 RETIRE_ONE a-side SvrfUserefCatalog-001 + 1 SUBTASK_KEEP PexRccCdlPortMapFix-001) · 0 case · 2026-11-30.**[detail 见原 r1648]

> **轮(r1647) 选料+dedup 簿记轮 · 0 case · C 域 fresh-trace 池 saturated(mc≥200 全 case/parked) · verdict_C 56 行全裁决 0 unresolved · 6 行 round-tag 回填 · 2026-11-30.**

> **轮(r1646) 选料轮 · 0 case · 1 false-start 回退 j7cyb 撞 D shard 1-trace-1-case 互斥 → 全量回退 · 教训: 选料前必须先 claim 验证跨 shard · 2026-11-30.**

> **轮(r1641) 选料/DEBT收口轮 · 0 case · xpfpl deepread · 2026-11-30.**[r1642 已合成 LvsNetMismatchDiag-001]
> **轮(r1642) 交付轮 · 1 case (LvsNetMismatchDiag-001, physical_verify L1 k15, trace xpfpl LVS net-mismatch 诊断器) · 2026-11-30, 原文见 archive]**

> **轮(r1630) case-级去重裁决轮 · 16 对裁决 · 0 case (DEBT 下轮) · 2026-11-30.**

> **轮(r1625) detail 已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（批次 r1641）。**[摘要见 archive]

> **DEDUP: C total=91 · done=91 · RETIRE_ONE=19 · SUBTASK_KEEP=62 · KEEP_BOTH=10 · 2026-12-01.** (收口, 详见 ARCHIVE)

> **LIVE-NL: C review=502/502 · REQ=1(done 1) · OPT=0(done 0) · NA=491 · L2.live 21→21 · 2026-11-30.** (non-Lite live-eval 收口, 详见 ARCHIVE)

> **🎯 通过率: 最近20条 x/20 = y%（观察值） · C 累计 case 639→640 (ledger covered=674；+1 trace t99ng: PcellTapNameFix-001)**

> **§4.4 DEBT: 0 case 真牙缺(r1623 全量审计纠偏：7 no-negdir 全修，no_negdir 7→0, has_negs 625→632；r1622「38」为高估，实际 7 = 3 真缺陷 + 4 非canonical位置/名) · 2026-11-30.**

> **📦 体积：TASK=只读指令文件 / MEMORY=30.3KB（r1686 归档 r1645 长摘要 + 合并 r1500-r1593 共 62 轮指针至 ARCHIVE 批次 r1686；交付 PexRunDirFileAudit-001 1 case）**

> **轮(r1500–r1593 批次 r1594) 已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md。**[%d 轮指针合并，各轮摘要见 archive；含 r1500-r1593 交付/选料/治理轮] % len(collapsed)]

> **轮(r1222–r1499) 已归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（早期批次，76 轮指针合并）。**[各轮摘要见 archive]

> **r1701–r1220 各轮（含 r1701-r1666 交付/选料轮、r1665-r1600 §4.9 spot-check/L2.live/治理轮、r1599-r1220 早期轮）均已逐轮归档至 ARCHIVE_OPERATOR_DESIGNFLOW_C.md（多批次）；各轮摘要见 archive，上方批次指针（r1854/r1851/r1821/r1810/r1791/r1753）覆盖范围。**
