# trace_deepread: uiitj — dsgao ra_latch_check PVT 测量过滤+整理

- session: 1796036845539_uiitj (dsgao @ hfhds201, mc141, spice_sim)
- 359 msgs, 1.4MB
- 附件路径: /proj/drcpa/V0/workdir/dsgao/ra_latch_check/ (Permission denied on .75, reframe from trace content)

## 用户意图 (2 个请求)

1. (msg0) "分析这个测量脚本，只保留测量 SS_0.94_-40/110, FF_1.3_-40/110, TT_1.1_25 这些corner，并运行脚本，整理测量数据"
2. (msg74) "根据log 修订一下 measure，为什么报那么多错"

## agent 工具链 + 关键产物

- msg1-4: list_allowed_files + read_files 读 measure 脚本 + meas_ra_latch.sp
- msg11: 分析出 7 个 corner 块 (SS0.94/0.98V × -40/110C, TT1.1V 25C, FF1.3V × -40/110C)，每 corner 32 bank (b0-b31)
- msg14-31: check_env.sh 探测环境: fscript(PrimeSim 2023.03)/finesim/wv 可用; FSDB 输入存在; 测试单条测量 fscript 经 stdin heredoc 跑通产 .mt0
- msg37-42: build_list.sh 生成过滤命令列表: 160 条 = 5 target corner × 32 bank, 验证无 SS0.98 泄漏, 输出到 ./meas_result_kept/
- msg45-54: run_keptbg_20261130.sh 后台跑 fscript (PID 3257349, ~30s/meas, 160 total ≈ 80min), poll 进度
- msg55-59: organize_csv_20261130.sh 解析 .mt0 (name = value 格式) → ra_latch_organized.csv
- msg60-64: mk_wrapper_20261130.sh 生成自包含可运行脚本 measure_kept_160.sh (160 meas, per-corner 32)
- msg73: 总结交付: measure_kept_160.sh + ra_latch_organized.csv; 发现 ra_*/tran_ra* 全 error (net5<> 探针不在 FSDB), 仅 pvcc/rast_1 可提取
- msg75+: 修订 measure: 探查 log 发现 *ERROR* unknown variable: ...net5<n>, 探针 FSDB 确认 _6400_ FSDB 缺 RA 探针 vs _9600_ 变体有

## reframe kernel

原任务依赖 /proj/drcpa FSDB (不可达 + 巨大二进制波形)。reframe 为自包含 HSPICE 4 级反相器链 PVT corner 测量 runner:
- 输入: circuit.sp.tmpl (占位符模板) + corner_manifest.json (7 corner 参数) + keep_corners.json (保留 5) + meas_spec.json (td/tr/tf)
- 交付: corner_meas_runner.py — 过滤 corner → 逐 corner 生成 deck → 真跑 HSPICE → 解析 .lis .measure → 整理 CSV
- L2.live: 隐藏 B = 6 级链, 6 corner 保留 4, 4 measure(td/tr/tf/tdf), 真跑 HSPICE 验泛化
- 反硬编码: B 的 corner 名/拓扑/measure 与 A 全不同; 源码不得硬编码 A 的 corner 名

## self-verify (.75 hfhds201)

- ref runner on A: 5 corner, td 18p(FF)-170p(SS), 物理合理(SS 慢/FF 快, PVT 单调)
- check.py on ref submit.zip: 21/21 PASS (11 static + 10 live)
- 3 neg FAIL: empty_shell(c_py_compile/b_runner) / print_only(r_hspice_ran=0 .lis) / hardcoded_a(s_no_a_leak=Flase A corner 泄漏)
