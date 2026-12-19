# r2405 non-Lite D 桩体检抽审 — from-scratch deck 合成 Gen 家族

## 背景
接续 r2403 结论「下轮转 from-scratch deck 合成 Gen 家族，优先找 spec-driven 合成 + substring 验的 REQ」。本轮抽审 Gen 家族 7 条（4 条 fresh 桩体检 + 3 条 stale-NA 翻正为 UPGRADED）。

## 抽审清单与判定（§2.1 桩体检 + compile-check-lens）

| case_id | 静态判据形态 | 桩体检 GAP? | 判定 | 理由 |
|---|---|---|---|---|
| ChPulseRespGen-001 | 16 static a-p regex（.TRAN/PWL/RS/.subckt/XCH/CC/RBI/CL/.lib/.PROBE/.MEAS 文本结构） | **是**：token 形状对但 .TRAN/.MEAS 语法破损的 deck 过全 16 静态 | **LIVE-UPGRADED**（r2293 已升级，本轮翻正 stale r1-NA） | r2293 +3 live q/r/s real HSPICE V-2023.12-SP1-1@.75 judge-side transform(strip .lib + S-elem->R 50). live_neg broken .TRAN 过静态 16 但 HSPICE rc=255. .75 REF PASS+neg FAIL. k 16->19. |
| CpumpDeckGen-001 | 16 static regex（Dickson 电荷泵 .tran deck） | **是**：token 形状对但 .tran/.meas 语法破损过静态 | **LIVE-UPGRADED**（r2312 已升级，本轮翻正 stale r2140-NA） | r2312 +5 live q-u real HSPICE _inject_model Level-1 nmos. bad_meas v(NONEXISTENT) FAIL cond s + bad_tran BOGUS_XYZZY FAIL cond u. .75 REF PASS 5/5. k 16->21. |
| DlyBiasnBatchDeckGen-001 | 14 static regex（FineSim delay cell deck） | **是**：token 形状对但 deck 语法/端口失配过静态 | **LIVE-UPGRADED**（r2295 已升级，本轮翻正 stale r2140-NA） | r2295 +4 live o-r real HSPICE RC-delay stub strip .lib. live_neg portmismatch 过静态 14 但 HSPICE abort. .75 REF PASS+neg FAIL. k 14->18. |
| TimingMeasFileGen-001 | 16 条：独立 parse_sig+expected_from_sig 重算 B 期望 .measure 结构，严格 MEASURE_RE 正则逐字段比（TRIG/TARG node, VAL=pvint*0.5/pvnoc*0.5/pvpcsg*0.5, RISE=1） | 否：候选造对 .measure 行形状但 TRIG/TARG 节点或 VAL 物理量错 → 与 gold 重算不一致 → FAIL | **LIVE-NA** | 字段级语义比对（非子串），realbin=0。真跑 FineSim 需完整电路网表（本 produce 任务不含）。诚实离线化。 |
| DqBusStimulusGen-001 | 14 条：独立 _gt(netlist_path) ground-truth 重实现（.subckt 端口表+driver pattern+top_inst+data_port_base），比 path 集合/V-name 集合/stim 值(pvdd vs pvcc)/bit 范围/驱动器数/行数 | 否：候选造对 V 行形状但层次 path 或 stim 值错 → 与 _gt gold 不一致 → FAIL | **LIVE-NA** | 多维集合比对（非子串），realbin=0。真跑 FineSim 需 DQByte 完整电路（本 produce 任务不含，trace 核心是层次 path 解析）。诚实离线化。 |
| SxProbeGen-001 | 16 条：重算 A_expected_count=116 + 代表性 token + 层次改写(xi_...v(sig)->v(xi_...sig)) + 总线位展开，跨输入 B(28 信号/不同层次/不同总线名) | 否：候选造对 .probe 形状但 token 数或层次改写错 → FAIL | **LIVE-NA** | realbin=0。trace 显式说明真实 FSDB 不可达（.75 权限拒绝 reneeg sim 目录），离线 L1 为诚实降级。16 条断言全结构语义。 |
| FzcpFnDeckGenProduce-001 | 16 条：独立整数路径重算 hi<7:5> 4-组+回卷 + lo<4:0> 偶=x/奇=~x 互补 + 6 基值互异校验 + 384 run 枚举，逐 run 逐 fn 比 hi_str/lo_str + combos.txt 全行匹配 + report.json schema | 否：候选造对 fn.sp 行形状但 bit 编码错 → 与 gold 整数重算不一致 → FAIL | **LIVE-NA** | realbin=0。trace 后段测量（真 FineSim 跑+.mt0 解析）被显式排除（强依赖仿真器产物，不合成 produce 题）。诚实离线化。 |

## 结论
- 本轮 7 条：NA×4 / UPGRADED×3（翻正 stale-NA）。
- 累计 non-Lite D 桩体检已审 21/485（r2400 7 + r2403 7 + r2405 7）。
- **观察（Gen 家族 REQ 信号已饱和）**：from-scratch deck 合成 Gen 家族里，真正的「spec-driven 合成 + substring 关键字验」REQ（tongbing-A 通病）集中在 3 条真仿真意图题（ChPulseRespGen/CpumpDeckGen/DlyBiasnBatchDeckGen），均已在 r2293-r2312 升级 L2.live。剩余 4 条（TimingMeasFileGen/DqBusStimulusGen/SxProbeGen/FzcpFnDeckGenProduce）虽然产物是 SPICE 语法文件，但 check 采用「独立 gold 重算 + 字段级/集合级语义比对」而非子串匹配，桩体检无 GAP，且真跑 EDA 需要的电路网表/FSDB 不在 produce 任务范围内（诚实离线化），判 NA。
- **书订正**：non-Lite D L2.live 实际为 20 条（MEMORY 旧心跳误记为 1，仅 LdoTbGen-001）。20 条中 4 条 PREEXISTING + 2 条 REQ-DONE + 14 条 r2293-r2324 LIVE-UPGRADED（含本轮翻正的 3 条）。stale-NA 翻正 3 条是本轮识别的台账 bug（升级未回填 tsv）。
- **下一轮方向**：Gen 家族 REQ 信号已探尽，转去抽审其余高 EDA-keyword 密度家族——pyAether 45 条（aether 关键字假阳性家族，旧 P4 判为 NA 但需按新桩体检复验）、verdi 38 条（波形/dump 真跑候选）、hspice 23 条（已升级外的剩余 hspice_mock 家族）。

## 产出
- `designflow/live_eval_review_nonlite_D.tsv`：7 行 verdict/judge_layers_now/reason/evidence/round 刷新（r2405-桩体检-na / r2405-桩体检-reconfirm-UPGRADED）。
- `designflow/live_upgrade_nonlite_triage_D_r2405.md`：本报告。
- `MEMORY_DESIGNFLOW_D.md`：LIVE-NL 心跳 14→21/485 + L2.live(non-Lite D) 1→20（书订正）+ r2405 流水行。

## 心跳
LIVE-NL: D review=21/485 · REQ=1(done 1) · OPT=2 · NA=15 · UPGRADED=3(reconfirm) · L2.live(non-Lite D)=20（书订正）
