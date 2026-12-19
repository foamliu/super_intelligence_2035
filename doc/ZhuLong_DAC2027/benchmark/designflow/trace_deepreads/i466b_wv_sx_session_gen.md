# 深读笔记 · i466b · wellesc WaveView .sx 会话恢复文件生成

- session: `1789522974581_i466b.messages.json`（dir 形式，json 顶层 dict）
- user: wellesc @ hfeg0plg17 (10.129.32.75 网段，.75 ssh 免密 OK)
- mc=243, 182 msgs, 1.18MB, agent=lead (deepseek)
- domain: **waveform**（waveview:1455/netlist:252/synopsys:87）
- ledger: shard D claimed (r1695), domain=waveform
- status: DEEPREAD DONE → case 合成同轮收口

## 真实任务（9 条 user_input）

wellesc 在 `/home/wellesc/AutoDebugWithPassRef_V1` 项目中生成 WaveView 会话恢复文件 `.sx`，用于在 GUI 中 File → Load Session 直接打开 divergence 信号的波形窗口。用户从 `sxcmd.log` 发现 `.sx` 是 LoadSession 文件格式（`wv_press_tool_button {Custom WaveView} {} {LoadSession0}`），又从真实 GUI Save Session 产物 `w1` / `1.sx` 文件逆推出正确格式。用户迭代修复了三个关键 bug：
1. 把 `.sx` 当 TCL 脚本写 → "invalid session file"
2. `line` 的 `lidx` 用了全局 panel 索引而非每 panel 内的 0
3. 信号名带前导点 `.v(dq0<0>)` 而非 `v(dq0<0>)`

最终加 `xmin/xmax` 时间范围参数让波形自动缩放到 830ns-838ns 窗口。

## 从 trace 亲抓的 gotcha（造题显性化）

- **G1**：`.sx` 是 WaveView LoadSession 会话文件（非 TCL 脚本），header 两行必须以 `### Custom WaveView session file (version` / `### saved at` 开头（从 `w1`/`1.sx` 真实 GUI Save Session 产物逆推）
- **G2**：`wdf <fidx> "<path>"` 声明 FSDB，fidx = fsdb_files 列表索引
- **G3**：`scalar list` 段列出所有标量信号 `fidx=<fidx> signame="<name>"`
- **G4**：`waveview_begin "W0" "xmin=<xmin>" "xmax=<xmax>"` 带 `xmin`/`xmax` 时间范围（秒，科学计数法）
- **G5**：每个信号一个 panel（`panel_begin`/`line`/`panel_end`），`pidx` 递增 0..N-1
- **G6**：`line` 的 `lidx` 恒为 `0`（每 panel 内行索引，**不是**全局 panel 索引——trace 里的真实 bug）
- **G7**：`line` 的 `name` 为 `v(<sig_name>)`（**无前导点**——trace 里的真实 bug `.v(dq0<0>)` 是错的）
- **G8**：`waveview_end` 收尾

## 判可移植

原 deliverable 依赖 WaveView GUI + FSDB 文件 + 真实 sx_* 运行时，不可直接移植。
**可移植抽象** = 纯 Python `wv_sx_session_gen.py <spec.json> <out_dir>` 生成器：读 spec（wv_version/saved_at/fsdb_files/signals/time_range/output_sx）→ 生成符合 WaveView .sx 会话文件格式的文本文件 + report.json，**无 WaveView 二进制依赖**。判分静态/结构校验生成的 .sx（不跑真 wv）→ LIVE-NA。

## case

**EDA-Eval-DesignFlow-WvSxSessionGenProduce-001**（waveform, L1 judge-run, LIVE-NA, judge=[L0,L1]）。
candidate `wv_sx_session_gen.py <spec.json> <out_dir>`。
A/B 双输入 token-structurally 不相交：
- A: fsdb_files=wellesc/AutoDebugWithPassRef_V1/reports/{sim_fail,sim_pass}.fsdb, signals=abusrdenn_h_l/abus0_bg0rctop/abus0_bg0mid/abusbg0_rvn/dataloc0/dqrdl/dq0/abusrdenn_h_r, time=830ns-838ns, output=divergence_earliest_diff.sx
- B: fsdb_files=ryanren/pumpcore/sim/{a04_postsim_psrr_burnin_0,1}.fsdb, signals=wck0_psrr/vref_bg_top/vco_ctrl_h/pdet_out/shft_dqs0/shft_dq0/ibias_ref/vddq_mon, time=1.2us-1.28us, output=psrr_divergence_earliest_diff.sx

15 断言（a/b 静态 + c..o L1）：含 G1(header×2)、G2(wdf)、G3(scalar list)、G4(waveview_begin xmin/xmax)、G5(panel_begin/end count)、G6(lidx=0)、G7(name=v(sig) 无点)、panel order(pidx 0..N-1)、waveview_end、report 字段、反硬编码 B、确定性。
§4.9 5 neg 5-distinct first-fail{b,g,e,i,m}: empty→b / print_only→g / core_deleted→e / wrong_lidx→i / hardcode_a→m。
trio{empty,print_only,core_deleted}={b,g,e} 3-distinct。
自验全绿：ref check.py 15/15 PASS + neg ALL_FAIL 5-distinct + SKIP_RUN D.jsonl 645→646 infra_fail=0 hook_blocks=0 workdir 无泄漏。
test sha 36dddef4f109 3-way sync（disk==JSON test==JSON.test_sha256）。
ledger i466b→case (covered 699→700); nonlite_D.tsv 追加 LIVE-NA (review 520→521, NA 514→515)。
