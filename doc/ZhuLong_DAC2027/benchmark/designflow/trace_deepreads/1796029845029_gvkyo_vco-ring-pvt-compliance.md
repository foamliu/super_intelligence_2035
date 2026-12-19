# deepread — 1796029845029_gvkyo (wnyu@hfeg0pkn005, mc110, spice_sim)

## trace 概况
- 161 msgs, 585KB messages.json + 5.3MB archive, on remote host hfeg0pkn005 (reachable from .75 via ssh, ~9s first connect)
- 用户 wnyu 做 PLL VCO bias LDO 验证，跨多轮迭代设计
- domain 关键词: netlist:392 hspice:190 schematic:232 pdk:47 transistor:17 — 真实 spice/analog 设计流

## 真实任务意图（逐字锚点）
硬性规格（用户原话）：
- "3.2–6.4GHz范围内，包括ss/0.94V/−40°C，别超压"
- "KVCO≤20 GHz/V"
- "我想知道VCTRL和VRING的电压变化，后面的VCO RING做多少合适"
- "如果是跟随电压，KVCO是多少"

架构：CP 高阻 VCTRL → 两级 LDO(PMOS 差分对→电流镜→反相器→pass→VRING→反馈) 1:1 跟随 → 低阻 VRING 驱动环形 VCO。LDO 透明故 KVCO_eff == KVCO_VCO。

## assistant 关键产出（trace 真实数据）
三 PVT corner 的 VRING 窗口 + KVCO + 合规结论：
| corner | VDD | VRING@3.2G | VRING@6.4G | KVCO |
|---|---|---|---|---|
| ss (−40°C) | 0.94V | 0.667V | 0.827V | 20.0 |
| tt (25°C) | 1.025V | 0.595V | 0.763V | 19.1 |
| ff (110°C) | 1.085V | 0.501V | 0.679V | 18.0 |

- 覆盖: 三角 [fmin,fmax] 均 ⊇ [3.2,6.4] ✓
- KVCO: 三角 ≤20 ✓
- 超压: VRING 峰值 0.827 < 各角 VDD ✓
- 结论: 三角全 PASS，定稿可用

后段: 迭代 LDO 拓扑/电阻选型(rm1s/rndifsab/500K 电阻实现)/网表抽取(/proj/m2701/V0_DDR4/workdir/wnyu/simulation/VCO_BIAS_LDO/)/3-corner sim/目录整理(README+tb+netlist+result+docs)。

## 便携化 reframe
trace 原始是多轮 analog 设计 + sim 迭代（生产路径 /proj/m2701/... 不可移植，PDK 模型 nicap_2t 不在沙箱）。抽「VCO ring PVT f-VRING 合规审计 CLI」produce 子技能：给定 f-VRING 特性表 CSV + 硬性规格 JSON，逐 corner 算 KVCO/覆盖/超压并判 pass/fail，产出 audit.json。这是用户硬性规格的忠实子集（"3.2-6.4 覆盖 / KVCO≤20 / 不超压"）。

## 合成
- A (可见, trace 真实量级): vco_fvring_A.csv 三角各 6 采样点(扩展到 3.2-6.4 之外以测覆盖判据), 全 PASS; spec_A.json
- B (隐藏, 反硬编码): vco_fvring_B.csv 不同数值, 故意 ss KVCO=21.43>20 FAIL, ff 覆盖 6.0<6.4 FAIL, tt PASS; overall=False
- reference solve.py: argparse --table/--spec/--out, 按 vring 升序取端点算 KVCO=(fmax-fmin)/(vmax-vmin) round4, coverage/kvco_op le|ge/overvoltage, 4 顶层键 audit.json
- check.py 16 断言: compile/exit0/4keys/3corners/vdd/vring_range/freq_range/kvco/coverage/kvco_pass/overvoltage/corner_pass/overall/summary/A-round-trip/非硬编码(B≠A)/判别力(ss KVCO fail + ff coverage fail + tt pass)/determinism
- 3 negative: hardcode_A(memorise-A) / empty(stub) / stub(always-pass), 全 FAIL

## 自验
- reference solve.py: 16/16 PASS, audit A 全 pass / audit B ss+ff fail overall=False
- negative_selftest: 3/3 全 FAIL
- SKIP_RUN 部署: attachments(vco_fvring_A.csv+spec_A.json+prompt.txt) 复制 OK, workdir 无 check.py/reference/hidden 泄漏, infra_fail=0
- build_jsonl B: 749→750

## 池观察
mc5-19 fresh 8 候选(r1820)中: zi9mi(r1820 已消费)/zx1or+r1819 标 thin/ceahh thin(env-config)/6xeya thin(meta"找回对话")/6kfqu thin(doc-Q&A"how to use skill")/1kskg LSF-Q&A(分析)/gvkyo 本轮消费(最强 mc110 真实 analog 设计)。剩余 fresh 池趋 thin，与 r1819 结论一致。
