# non-Lite D LIVE-UPGRADE 三分类轮 r2405b (2026-12-09)

## 背景
- 接续 r2400 / r2403 抽审。r2403 建议「转向 from-scratch deck 合成 Gen 家族」。
- 并发 r2405 agent 已 triage 7 个 Gen-family case（ChPulse/Cpump/DlyBiasn reconfirm-UPGRADED；DqBus/SxProbe/TimingMeasFile/FzcpFn na）。为避免碰撞，本轮 r2405b 抽审 Gen 家族唯一未claimed 的 **SpSweepDeckGen-001**，并补 2 条 waveform 域未审 case（DqDqsAlign / AvcPatternCompare），覆盖 §7.4 看图降级红线自查。

## 三分类判据（同 r2400/r2403）
- **NA**：deliverable 产物静态可全验（纯文本/JSON/解析报告；或结构/数值重算 oracle；或 regex 命中即 HSPICE 语法合法），realbin=0，桩体检 GAP 不成立。
- **REQ**：deliverable = 候选合成的 SPICE deck / Verilog 网表，静态用 substring/regex 验结构（非 byte-identity），候选可造「关键字齐但 HSPICE/ncvlog 拒」退化 deck → 需真 EDA elaboration tooth。
- **OPT**：部分算数（elaboration 牙边际收益低或 judge 造 stub 成本高）。

## 本轮抽审（3 条）

| case_id | domain | 静态判据 | 判定 | 理由 |
|---|---|---|---|---|
| SpSweepDeckGen-001 | spice_sim | _split_sp 独立解析每 .sp 抽 9 swept .param + _expected_combo 独立重算 SanadjN==SapadjN 0/1 组合 + cond(i/n) deck body 与 base 模板 **verbatim byte-level 相等**(非 substring) + cond(f/g/h/m) param 值精确匹配独立重算 + runsim cond(k/o) bsub 计数+sp path 集合相等+sleep 计数 + 跨输入 B/C/A 三 base 不同 prefix/rbl | NA | realbin=0。桩体检 GAP 不成立：候选无法造「关键字齐但 HSPICE 拒」deck 过静态——cond(i) verbatim body 强制生成 deck = 真实有效 base_B body + 合法 0/1/R_BL .param 替换（base_B 是真实 trace deck），此 deck 必 HSPICE elaborate，live tooth 零判别力。runsim 是 shell bsub 批提交脚本（非 EDA deck）。确认旧 r1 NA。 |
| DqDqsAlign-001 | waveform | reference_solution/align_check.py 独立跑 hidden B/C 算 oracle + cond(f-m) num_dq_bursts/edges/aligned/alignment_type/mean_offset_ns/max_offset_ns/pulse_width/period 精确匹配(容差 0.15-0.20ns) + cond(t) 3-seed 随机抽 DQS edge 子集 per-edge breakdown 匹配 oracle + cond(n) anti-hardcode B!=A(center vs edge) + cond(p-r) 跨输入 C | NA | realbin=0。桩体检 GAP 不成立：候选须真实解析波形文本+数值计算才能在紧容差内匹配 oracle + per-edge 随机子集；无「关键字齐但错值」可过。**§7.4 红线自查**：deliverable 解析文本波形导出（dq_dqs_*.txt，非 FSDB/非图），DQ/DQS 对齐本就是数值测量任务（非视觉模式识别），诚实离线化（prompt 明示），**非看图降级**。确认旧 r1 NA。 |
| AvcPatternCompare-001 | waveform | cond(a-k) visible-A vs hidden-B signal_count/names/record_count/unique_patterns/shared/only/bit_diff_positions/total_lines 精确匹配 + cond(l-o) §4.9(b/c) **hidden A'(pattern_A2.avc 不进 SUT 沙箱) cross-check** + judge 侧 _gt_parse/_gt_diff 独立重算 A'-gold/B-gold，候选须真实解析 A' 才匹配(record_count=24/unique=8 非 A 的 40/10) | NA | realbin=0。桩体检 GAP 不成立：B-hardcoded stub 在 hidden A' 必败（cond m/n），regex-gaming 候选在独立 _gt_parse 重算必败。无 EDA 二进制可加判别力（AVC 纯文本解析/集合差）。确认旧 r1 NA。 |

## 小结
- 本轮 3 条：NA×3 / REQ×0 / OPT×0。
- 累计 non-Lite D 已审：r2400(7) + r2403(7) + r2405 并发(7) + r2405b(3) = **24/485**。
- 观察：from-scratch deck 合成 Gen 家族REQ 信号弱（与 r2403 一致）。SpSweepDeckGen 是「模板 parametrization」型——cond(i) verbatim body 把生成 deck 钉死为真实 base 的合法 parametrization，live tooth 零判别力。REQ 仅出现在「spec-driven 从零合成 deck + substring 关键字验」组合（如 LdoTbGen-001 / CpumpDeckGen-001 已升级）。
- waveform 域 2 条均为数值/结构重算 oracle，realbin=0；DqDqsAlign 经 §7.4 红线自查确认非看图降级（文本波形数值测量，非视觉任务）。

## 产出
- `designflow/live_eval_review_nonlite_D.tsv`：3 行 verdict/round 刷新（r2405b-桩体检-na-reconfirm）。
- `designflow/live_upgrade_nonlite_triage_D_r2405b.md`：本轮抽审报告。
- `MEMORY_DESIGNFLOW_D.md`：LIVE-NL 心跳 14→17/485 + r2405b 流水行。

## 心跳
LIVE-NL: D review=17/485 · REQ=1(done 1) · OPT=2 · NA=14 · L2.live(non-Lite D)=1
