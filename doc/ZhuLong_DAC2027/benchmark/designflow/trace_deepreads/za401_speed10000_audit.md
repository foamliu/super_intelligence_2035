# deepread: 1795742282313_za401 (ethanw @ hfeg0pfn104)

## 用户意图
- U#0: 「/proj/drvqa/V0/setup/sim/sim_vector/verilog.ddr5.drvqa.1121_spf/log_20261121/vec_*/sim.saved 帮我看下上述路径有多少speed 10000的行。并提取他们的配置，学习runstimulus_all的样式。因为10000的激励有问题，我需要重新抽」
- U#47 (关键纠正): 「_ss.cfg 是把 Corner 强制成 SS0.94v-40C，这个不准确，是 SS* 都算」
- mc=155, 190 msgs, domain=verification (DDR5 sim stimulus audit + regen)

## 数据格式 (从 trace 脚本输出验证)
- `log_*/vec_<fam>/sim.saved`: 每行 `<run_dir_basename>  <corner>  <width>`; basename 含 `_10000_<cornerclass>.X<width>` 标 speed-10000. cornerclass ∈ {SS,FF,TT} + 多电压变体 (SS0.94v-40C / SS0.94v110C / SS0.92v-40C / FF1.3v* / FF1.45v* / TT0.94v25C).
- `config_Vec/vec_<fam>.cfg`: tab 分隔 8 列 `#PatternName  Speed  Width  BL  MR_setting  TimingParameter  Bank  Corner`; Speed=10000 行 = speed-10000 配置.
- `config_Vec/vec_<fam>_ss.cfg`: 自动生成 SS-only 副本 (Corner 强制 SS0.94v-40C), **非 base**, 计 base 行数时须排除.
- `runstimulus_all`: `/apps/cad/bin/vecgen -p drvqa -v V0 -f config_Vec/<fam>.cfg -l log_20261121/<fam>`, SS 类加 `-d "DQF SS0P94"`.

## agent 流水线 (trace 观察)
list_allowed_files 扫目录 → read_files 读 sim.saved/cfg/runstimulus_all/config_splitter.py/SS_Config_gen.sh → editor 造 5 个 python+2 个 sh 脚本 (含 break->continue bug 修复) → run_approved_command 跑出真实数字: 550 行/18 family, SS*=220/FF*=220/TT*=110, cfg base 106 行/90 唯一签名 (含 16 完全重复行).

## 造题 (B 档 synthesized, A 档 trace-faithful prompt)
- task_id: EDA-Eval-DesignFlow-Speed10000Audit-001
- domain: verification, level L1, judge_layers [L0,L1]
- 形态: produce-task (speed10000_audit.py <project_root> <outdir> → report.json + regen.sh)
- A=proj_sample (3 family, 合成同形); B=proj_hidden (7 family: dfe 0-speed/timing 无 SS/golden 多 width/多 SS 电压/_ss.cfg 干扰)
- k_check=18 (deliverable zip/脚本找到/退出 0/report.json 解析/sim 总数/corner SS/FF/TT/vec_golden per-family/cfg base rows 排除 _ss/unique signatures/families_with_10000/regen.sh 写出/bash -n/vecgen 行数/SS-deck 行数/vec_timing 无 SS-deck/每 family 有 vecgen)
- 负样本: naive_stub(硬编码 A 数)/print_only(只 print 不写文件)/delete_core(含 _ss.cfg + SS 字面量误判 + 无 SS-deck)
- self-verify: ref PASS, 3/3 negatives FAIL, framework SKIP_RUN=1 case 入 shard A build (579), workdir leak 自检通过

## 选料
承 r1801 池 (87 remaining from /tmp/a_dom_untouched.tsv r1798 full sweep 626 untouched A-domain-dominant). 选 za401 (ethanw@hfeg0pfn104, mc155, keywords 包含 verilog/sim, verification 域). scansync scan=041358 SAME_LATEST.
