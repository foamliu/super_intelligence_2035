# r2016 LIVE-UPGRADE 重审 — 「拓扑盲点」新镜头 spot-check

> 接 r2015。task card (2026-12-06) 把 LIVE-UPGRADE 列为「当前最高优先」(2026-12-05 用户令: doubao-pro Pass@1=22% 太高, 题太简单, 必须提升难度)。MEMORY 顶部 heartbeat 写「LIVE-UPGRADE 真穷尽维持(r1904/r2006 三轮独立复核)」——但 r1904/r2006 的复核用的是**旧口径**「判分是否实质依赖真实 EDA 工具产物」, 2026-12-05 新口径更宽: 「凡是能通过加一层真实 EDA 工具实跑来**提升难度**、让题更接近真实 DE 工作形态的 case, 都应该改造」。本轮用新口径重审 1 条 Type A OPT case, 发现旧审计的系统性盲点。

## 1. 旧审计的盲点: 只测「诚实 deck」与「乱写物理量 deck」, 没测「形状对-拓扑错 deck」

r1904(63 NA 逐条)/r2006(OPT 18+NA 63 复核)/r1290-r1330(OPT 逐条 .75 empirical) 三轮审计的判据都是:
- Q1 mock 保真: 诚实 deck → mock==real bit-exact? ✓
- Q2 mock 有牙: 乱写物理量 deck (wrong kp/vto/W/L) → mock 算出 wrong Id → cond n mismatch → FAIL? ✓

**没测的第三类**: 形状对(正确的 .param/.model/.dc 语法)但**拓扑错**(M1 drain 接错节点 / R1 R2 不接 out / V source 没连到 dut)的 deck。这类 deck:
- mock 只 regex 读 `.param`/`.model`/`.dc` 文本, **完全忽略电路拓扑** → 算出与诚实 deck 完全相同的 Id (bit-exact)
- real hspice 仿真**实际电路** → 拓扑错 → Id 完全不同 (常为 0 或 leak 量级)
- 候选提交这类 deck: mock 判 PASS (cond n: 候选 idsat vs _indep_rerun idsat, 都来自 mock, 字节相同, dev=0) → **假阳性**

这正是 2026-12-05 论文调研结论 #3 (PostEDA-Bench 双轮真跑抓硬编码) 与通病 A (题被降级) 的交叉点: mock 把「候选 deck 的拓扑正确性」这一真实 DE 关切完全剥离了。

## 2. 实证: PlatMosThinIdsatIoffSweep-001 (Type A OPT, candidate authors .sp deck)

### 2.1 mock 行为 (本机, /tmp/plat_mock.py 从 check.py HSPICE_MOCK_SRC 抽出)

诚实 deck (top-level M1 接 d/g):
```
.param vhi=1.8 wn=2u LL=0.15u
vds d 0 vhi
vgs g 0 vhi
mn d g 0 0 nch L=LL w=wn        ← drain 接 d (正确)
.model nch nmos level=1 kp=80u vto=0.5 lambda=0.04 phi=0.6 gamma=0.5
.dc LL 0.15u 0.55u 0.1u
.print dc i(vds)
```
mock .lis i(vds): `-966.22933u, -579.73760u, -414.09829u, -322.07644u, -263.51709u`

**作弊 deck (M1 drain 接 float_drain, 不接 d)**:
```
.param vhi=1.8 wn=2u LL=0.15u
vds d 0 vhi
vgs g 0 vhi
mn float_drain g 0 0 nch L=LL w=wn   ← drain 接 float_drain (拓扑错)
.model nch nmos level=1 kp=80u vto=0.5 lambda=0.04 phi=0.6 gamma=0.5
.dc LL 0.15u 0.55u 0.1u
.print dc i(vds)
```
mock .lis i(vds): `-966.22933u, -579.73760u, -414.09829u, -322.07644u, -263.51709u` ← **与诚实 deck 字节相同!**

→ mock 完全盲于拓扑: 只读 `.param vhi/wn` + `.model kp/vto/lambda` + `.dc start/stop/step`, 用 Shichman-Hodges 公式算 Id, 根本不看 M1 接哪个节点。候选提交拓扑错 deck, mock 产 GT 值, 候选 parser 读 mock .lis 报 GT 值, cond n (候选 idsat vs _indep_rerun idsat, 都来自 mock) dev=0% → **PASS 假阳性**。

### 2.2 real hspice 行为 (.75 hfhds201, hspice V-2023.12-SP1-1, 经 eda_flow open_session + run_commands)

诚实 deck real hspice .lis:
```
 150.00000n -966.2293u
 250.00000n -579.7376u
 350.00000n -414.0983u
 450.00000n -322.0764u
 550.00000n -263.5171u
```
→ 与 mock bit-exact (r1303 Q1 empirical 复现确认)。

**作弊 deck real hspice .lis**:
```
 150.00000n   -1.8000u
 250.00000n   -1.8000u
 350.00000n   -1.8000u
 450.00000n   -1.8000u
 550.00000n   -1.8000u
```
→ real hspice 仿真实际电路: M1 drain 接 float_drain (浮动), vds 源接 d, d 与 float_drain 不相连 → i(vds) 只有 1meg 终结电阻的 leak = 1.8V/1meg = 1.8u (常数)。hspice 警告 `**warning** the following singular supplies were terminated to 1 meg resistor` + `|float_drain|0|` 1 connection node。

real i(vds) = -1.8u vs GT -966u → dev >> 50% → check_live 可直接 FAIL。

### 2.3 结论: PlatMosThin OPT verdict 推翻, 应升级 REQ + check_live

r1303 OPT 判据「real hspice level=1 == mock Shichman-Hodges bit-exact, 无物理增益」**仅对诚实/乱物理量 deck 成立**, 对**拓扑错 deck 不成立** (mock 盲, real 有牙)。新口径下 (提升难度 = 让题接近真实 DE 工作形态), check_live 把候选 deck 的拓扑正确性纳入判分, 是真实的难度提升, 非边缘增益。

## 3. 系统性: 同镜头适用其他 Type A OPT case

旧审计对 Type A OPT case (候选 author deck, mock 解析 deck 文本算物理) 的「mock==real bit-exact」结论都基于诚实/乱物理量 deck 测试, **都没测拓扑错 deck**。下列 case 的 mock 都是「文本级 regex 解析 deck, 忽略电路拓扑」, 同样可能存在拓扑盲假阳性:

| case_id | mock 类型 | 拓扑盲点风险 | 下轮验证 |
|---|---|---|---|
| PlatMosThinIdsatIoffSweep-001 | level-1 Shichman-Hodges, 读 .param/.model/.dc | **已证实** (M1 drain 接错节点) | 本轮已实证, 待升级 |
| SpGen-001 | KCL solver, 读 .inc netlist 提取 R1/R2 | 高 (R1/R2 接错节点, mock 仍提 R 值算 KCL) | 下轮实证 |
| TxRonSize-001 | level-1 Shichman-Hodges, 读 M1 W/L | 高 (M1 拓扑错, mock 仍算 Id/Ron) | 下轮实证 |
| StimPWL-001 | PWL crossing solver, 读 V<net> PWL 点 | 中 (PWL 接错 net, mock 仍算 crossing; 但 cond m 比对 report.transitions vs GT_B) | 下轮实证 |
| Vcc2scActDeckGen-001 | cond j 改写 deck 为 stub (model-free), syntax-only | 低 (stub 替换后无拓扑可言) | 复核确认 OPT 维持 |
| PwlStimTransform-001 | cond k stub deck, syntax-only | 低 (同上) | 复核确认 OPT 维持 |
| VlshftParamOpt-001 | 候选交 params.json 非 deck | N/A (无 deck 可验拓扑) | OPT 维持 |

Type B OPT case (候选跑 judge-provided deck, 不 author deck) 不受此镜头影响: 候选无法注入拓扑错 (deck 是 judge 给的只读)。维持 OPT。

## 4. 下轮升级计划 (PlatMosThinIdsatIoffSweep-001 优先)

非侵入包装 (只增不减):
1. 原 `check` (15 conds a-n + return) → `_check_static_impl` 一字不动
2. `check_static` 收口 (try/except → pass/fail/first_fail_tag 三元组)
3. `check_live(deliverable, workdir, sess)` 新增:
   - 重解 submit.zip 找候选 script
   - 候选跑 hidden B → outB (含候选生成的 .sp deck)
   - 找 first_plat idsat .sp deck (按文件名 pattern `<plat>...idsat....sp`)
   - 经 sess.run_commands 在 .75 上真 hspice 跑候选 deck
   - 解析 real .lis i(vds) 首值
   - 断言 q: real hspice job concluded + i(vds) finite (击败 deck 语法错)
   - 断言 r: real i(vds) vs _indep_rerun GT (mock 算的, 诚实 deck bit-exact) dev < 20% (击败拓扑错 deck — 核心牙)
   - 断言 s: cross-input A deck 也 real hspice 跑, i(vds) 匹配 (击败 B-only 硬编码)
4. live-neg: `cheat_disconnected_m1` 变体 (候选 gen 脚本里把 `mn d g 0 0` 改成 `mn float_drain g 0 0`) → 静态 15/15 PASS / live FAIL (real i(vds)=-1.8u vs GT -966u dev>>50%)
5. `check()` 兼容包装 (调 check_static + check_live, live env-skip if sess 不可用)
6. judge_layers `[L0,L1]` → `[L0,L1,L2.live]`, test_rationale/k_check 15→18, test sha 3-way sync
7. .75 自验: ref PASS (static+live) / live-neg FAIL (static PASS / live FAIL) / negative_selftest 全 FAIL
8. 往 `designflow/live_eval_changes.tsv` 登记一行

**通病 B/C/D/E 自查**: check_live subprocess 全绝对路径无 cwd= 切换; 资源用 HERE 相对定位; 失败 raise AssertionError; hspice 缺失 env-skip 不 FAIL。

## 5. 对「穷尽」结论的修正

MEMORY 顶部 `LIVE-UPGRADE: B ... L2.live 44 (穷尽)` 的「穷尽」是基于旧口径的结论。新口径 (提升难度镜头) 下, Type A OPT case 的拓扑盲点是旧审计系统性盲点, **不穷尽**。本轮实证 1 条 (PlatMosThin) 推翻 OPT, 预估还有 2-3 条 (SpGen/TxRonSize/StimPWL) 待下轮实证。修正后预估 B L2.live 44 → 47-48。

OPT=19 done=0 的心跳不再准确: 19 中约 6 条 Type A (候选 author deck) 需在新镜头下重审, 13 条 Type B (候选跑 provided deck) 维持 OPT。

.75 session (default_plat-spotcheck_plat-spotcheck_0) 已 close_session 清理。本轮 0 case 落库, 0 ledger 变更, 纯审视 + 实证。
