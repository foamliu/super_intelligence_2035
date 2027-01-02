# decay 后 L1/L2 能否超越 MiniCPM5-2B —— 数据审视 + 定量预估（2027-01-02）

> 用户令 · 2027-01-02 15:3x。三问：① decay 数据现状 ② 能把 L1/L2 推到多少 ③ 能否超越 MiniCPM5-2B → 不能则 data 侧怎么改。
> 数字全部追落盘文件，不编造。口径差异显式标注。

---

## 0. 一句话结论

**decay 后 L1 ≈ 59–62%（vs MiniCPM5-2B 66.13%）→ 不能超越，差 4–6pp；L2 ≈ 37–45%（vs 58.5%）→ 不能超越，差 13–21pp。** 主因是「thinking + RL 缺位 + 2B 容量上限」，不是 decay 数据配比问题——posttrain 已用 30+ 套 SFT 配方撞到 37.5% 天花板并确认过拟合，数据侧在 D1 前可做的改动预期 L2 收益 ≤5pp，抹不平差距。差距的真正收口在 posttrain（thinking SFT + RL）。

---

## 1. decay 数据现状（只读审视 · 三 blend 成分归桶）

### 1.1 数据成分表（归 7 桶，对照计划书 §3.2）

| 桶 | 目标 prop | 实际 prop（D1） | 偏差 | 主要源 |
|:--|--:|--:|:--|:--|
| Agentic SFT | 0.25 | 0.25 | 0 | AgentTrove 0.15 · agent2609 0.09 · AgentInstruct 0.01 |
| Code SFT | 0.20 | 0.20 | 0 | OpenCodeReasoning 0.15 · Magicoder 0.03 · CodeContests 0.02 |
| Math SFT | 0.15 | 0.15 | 0 | OpenMathInstruct-2 0.08 · NuminaMath-CoT 0.04 · MetaMathQA 0.03 |
| Instr SFT | 0.10 | 0.10 | 0 | sft2605 0.10 |
| Web PT | 0.15 | 0.15 | 0 | en_v1_4 0.12 · ufw_l1_en_hq 0.02 · ufw_zh 0.01 |
| Code PT | 0.08 | 0.08 | 0 | code_l2 0.05 · code_l3 0.02 · stackv3_filt 0.01 |
| Math PT | 0.07 | 0.07 | 0 | math_l1 0.02 · math_l3 0.01 · megamath_pb 0.015 · finemath 0.005 · nemotron 0.01 · megamath_web 0.01 |
| **SFT:PT** | **70:30** | **70:30** | **0** | — |

> 判定：**D1 配比与计划书 §3.2 零偏差**（22 源，prop 和 = 1.000000）。`gen_blend --verify` 历史 PASS。
> D1_total ≈ 200B tok（47,700 step × 256 × 16384）。每源 epoch = total×prop/source_tokens（TSV 已回填）。

### 1.2 D2 成分归桶（对照 §4.3）

| 桶 | 目标 prop | 实际 prop | 偏差 | 源 |
|:--|--:|--:|:--|:--|
| 长文档 | 0.45 | 0.45 | 0 | prolong 0.208 · wholebooks 0.139 · mixcontext 0.070 · nextlong 0.033 |
| 合成检索 | 0.20 | 0.20 | 0 | synth_retrieval 0.20（仅 636M tok → epoch≈11.8 过采样） |
| D1 保留 | 0.20 | 0.20 | 0 | agenttrove 0.06 · agent2609 0.04 · opencode 0.05 · openmath 0.05 |
| 短文档 PT | 0.10 | 0.10 | 0 | en_v1_4 0.04 · code_l2 0.03 · math_l1 0.02 · ufw_l1 0.01 |
| 长指令 | 0.05 | 0.05 | 0 | longalign 0.05 |

> **D2 是否真含 20% D1 保留数据**：✅ 是（0.06+0.04+0.05+0.05 = 0.20，防回退机制到位）。

### 1.3 「哪一桶撑不起目标」判定（结合 posttrain 逐维实测短板）

| 短板维度 | 现状 vs MiniCPM5 | 差距 pp | 对应桶 | 根因 |
|:--|--:|--:|:--|:--|
| HumanEval | 38% vs 70% | **−32** | Code SFT 20% | OpenCodeReasoning(15%) 是 reasoning 型非 instruction-code 型 |
| math | 30% vs 46% | −16 | Math SFT 15% + Math PT 7% | 2B 容量 + 无 thinking；MetaMathQA 为答案蒸馏低质 |
| bbh | 74% vs 87% | −13 | 综合 | 推理链能力缺位 |
| MMLU | 36% vs 45% | −9 | Instr/Web | 知识面；D1 web PT 仅 15% |
| mbpp | 29% vs 24% | **+5** | Code | ✅ 唯一已超越 |

---

## 2. 基线数据（已落盘，直接引用）

| 指标 | 值 | 口径 / 来源 |
|:--|--:|:--|
| MiniCPM5-2B L1 | **66.13%** | llama.cpp GGUF F16 · limit=100 · `rl_baize2b_l2_summary.json` → `minicpm5_2b_ref.l1_avg` |
| MiniCPM5-2B L2 | **58.5%** | llama.cpp GGUF F16 · `minicpm5_2b_ref.l2_avg` |
| BaiZe L1（同口径） | 660k **60.87** / 670k **59.75** / 680k **59.63** | `MEMORY_PRETRAIN_2B.md` L1 trend（gguf llama.cpp） |
| BaiZe pretrain L2（无 SFT） | 670k **18.17** / 680k **20.17** | `.29` L2 autoq（`MEMORY_PRETRAIN_2B.md`） |
| BaiZe SFT 后 L2 | **best 37.5%**（`sft_balanced_295k_600k` 1ep）· 2ep step4000 37.33 → step5000 35.0 → step6000 34.5（过拟合） | HF transformers direct CPU bf16 · `rl_baize2b_l2_summary.json` |
| BaiZe 各维峰值（SFT，不同 ckpt） | gsm8k 49 / math 30 / humaneval 38 / mbpp 29 / bbh 74 / mmlu 36 | 同上 |

> ⚠️ **口径警告**：MiniCPM5 的 L2=58.5% 是 **llama.cpp GGUF F16**；BaiZe SFT 后 37.5% 是 **HF transformers direct CPU bf16**；BaiZe pretrain 18.17% 是 **.29 L2 autoq**（第三种 harness）。三口径不同，直接相减有偏差。
> 「能否超越 58.5%」必须先在**同口径**下判断：HF direct 的 BaiZe base 已见 23.5%（`rl_baize2b_l2_summary.json.base`），SFT best 37.5% 同口径 ⇒ **同口径 SFT 天花板即 37.5%**，离 58.5% 差 21pp 是硬数字（即使 GGUF 口径能再抬几 pp，也不改「不能超越」的结论）。**L1 侧无此问题**（两侧都是 llama.cpp F16 GGUF，6.5pp 差距可直读）。

---

## 3. 三情景预估（能否超越 + 差距 pp）

### 3.1 L1（llama.cpp GGUF F16 · limit=100 · 现 680k=59.63%）

| 情景 | decay 后 L1 | vs 66.13% | 依据 |
|:--|--:|--:|:--|
| 保守 | 58–59% | **−7~8pp** | D1 SFT 占比 70% 高，退火 LR 1e-3 起，SFT 数据冲击 L1 常识，可能略降 |
| 基准 | 59–61% | **−5~7pp** | D1 30% PT 维持 L1；计划书 §8.3 预估 L1 58–60% |
| 乐观 | 61–62% | **−4~5pp** | PT 维持 + 高质量 SFT 轻微增益；历史 L1 峰值 650k=61.75% |

**结论：L1 不能超越，差 4–6pp（乐观口径）。**

### 3.2 L2（两条口径）

| 情景 | 口径 a: decay 完直接评（.29 autoq，base 20%） | 口径 b: decay→SFT（HF direct，SFT best 37.5%） | vs 58.5% |
|:--|--:|--:|:--|
| 保守 | 22–25% | 35–37% | **−21~24pp** |
| 基准 | 30–35% | 37–42% | **−16~21pp** |
| 乐观 | 37–40% | 42–45% | **−13~16pp** |

- 口径 a 依据：D1 退火 ≈ SFT-in-pretraining，高 LR（1e-3→1e-5）下 SFT 收益打折；posttrain 单源 SFT（numinamath/metamath）即 26–27%。
- 口径 b 依据：posttrain 30+ 套 SFT 配方天花板 = 37.5%（`rl_baize2b_l2_summary.json`），decay 抬高 base 后 SFT 略好 → 乐观 42–45%。

**结论：L2 不能超越，差 13–21pp。**

### 3.3 与计划书 §8.3 既有预估的对照

| 集 | §8.3 预估 | posttrain 实测（峰值） | 一致/矛盾 |
|:--|--:|--:|:--|
| GSM8K | 35–45% | 49% | 实测高于预估（+4pp） |
| MATH | 15–25% | 30% | 实测高于预估（+5pp） |
| HumanEval | 45–55% | 38% | **矛盾：实测低于预估 −7pp** |
| MBPP | 45–55% | 29% | **矛盾：实测远低于预估 −16pp** |
| MMLU | 40–48% | 36% | **矛盾：实测低于预估 −4pp** |
| BBH | 25–35% | 74% | **严重矛盾：§8.3 明显低估**（base 已 60%） |
| L1 | 58–60% | 59.63% | 一致 |

> **判定**：§8.3 对 code 类（HumanEval/MBPP）过度乐观（预期 45–55%，实测 29–38%），对 BBH 严重低估（预期 25–35%，实测 74%）。**以实测为准**：code 类才是真短板，§8.3 的 code 预估不可采信。

---

## 4. 归因（差距从哪来）

| 来源 | 贡献 | 归属 |
|:--|--:|:--|
| thinking 模式缺位 | gsm8k/math/bbh 差距主因 | posttrain（thinking SFT + RL） |
| RL（OPD 蒸馏）缺位 | math/code 差距主因 | posttrain（GRPO/RLVR） |
| 2B 容量上限（过拟合确认） | SFT 撞 37.5% 天花板 | 架构/容量（非 data 可解） |
| 预训练知识面（MMLU −9pp） | S1+S2 数据 vs MiniCPM5 | data（S3 阶段可补） |
| code 数据形态（HumanEval −32pp） | instruction-code 缺 | data（D1 可微调 prop） |

---

## 5. data 侧可落地改法（按优先级）

> 硬约束：S2 期不碰训练仓；D1 起训 ~01-04 凌晨 ⇒ 只有「01-03 前能改 blend TSV」的改动有意义。

| 优先级 | 改什么 | 怎么改 | 预期 L2 收益 | 风险 | 落地窗口 |
|:--|:--|:--|--:|:--|:--|
| P0-1 | HumanEval 短板（−32pp） | Code SFT 内调 prop：OpenCodeReasoning 0.15→0.13，Magicoder 0.03→0.05（instruction-code 型） | humaneval +3~5pp | 低（污染检查已建） | D1 前（改 TSV 即可） |
| P0-2 | math 短板（−16pp） | 降 MetaMathQA(0.03) 换更高质 CoT（DeepScaleR/Olympiads 型） | math +2~3pp | 中（需换源+分词，时间紧） | D1 前可改 prop / 换源看窗口 |
| P1-1 | MMLU 短板（−9pp） | 需知识面，D1 web PT 15% 不足以补 | mmlu +1~2pp | 低 | 只能 S3 |
| P1-2 | 真正收口 | thinking 轨迹 SFT 数据 + RL 可验证题交付 posttrain | 决定性 | — | 后续（posttrain 主导） |

> **诚实结论**：data 侧在 D1 前可做的改动（P0）预期总收益 ≤5pp，**无法抹平 13–21pp 差距**。差距主因是 thinking+RL 缺位 + 2B 容量，靠 data 单侧改配比无解。**不建议为「撑指标」无证据大改（如翻倍 math SFT）——posttrain 已证伪该路线（过拟合）。**

---

## 6. 自查清单

- [x] 三 blend 成分归桶逐源核对（D1 22 源 / D2 14 源 / transition 22 源），prop 和 = 1.000000
- [x] 配比 vs 计划书 §3.2 偏差 = 0；SFT:PT = 70:30 = 目标
- [x] D2 真含 20% D1 保留数据（0.20 = agenttrove 0.06 + agent2609 0.04 + opencode 0.05 + openmath 0.05）
- [x] L1/L2 数字追到 `rl_baize2b_l2_summary.json` + `MEMORY_PRETRAIN_2B.md`
- [x] 口径差异显式标注（llama.cpp GGUF vs HF direct vs .29 autoq 三口径）
- [x] 结论直接（不能超越 + 差距 pp + 归因），不骑墙
- [x] 纯 CPU / 只读，未碰训练仓 / GPU / pretrain I/O
