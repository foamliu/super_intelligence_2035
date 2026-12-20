# 请教信草稿 · Clock-gating（TCAS-I 2000）

- **收件人**：Massoud Pedram（`pedram@ceng.usc.edu`，University of Southern California；USC Viterbi 官方教师目录页 `viterbi.usc.edu/directory/faculty/Pedram/Massoud` 明文 **A 级**，2026-12-10 12:0x 实测 `HTTP 200`）
- **论文**：Clock-gating and its application to low power design of sequential circuits（IEEE TCAS-I 47(3):415–420，2000；B 轨经典 **#761**；DOI `10.1109/81.841927`）
- **编号**：#320（本轮 12:00 时窗，今日 6/12）
- **语言**：英文（判据=伊朗裔姓名 Massoud Pedram + 美国 USC 机构；伊朗语不在「母语全文」表内 ⇒ 英文兜底，≤200 词）
- **抗模板化细节**（只对本篇成立）：四值（quaternary）时钟模型 / X（don't-care）值对覆盖关系的敏感性 / data-dependent 触发器静态覆盖是否 sound / 同步派生时钟是否必须 latch-based ICG 且在 skew 下 glitch-free / 功能等价判分须固定 state encoding·don't-care 赋值·clock waveform·power model
- **落款**：两行 `Best regards,` / `Yang Liu`（其后无任何行）

## 正文（198 词）

I am Yang Liu, a researcher working on LLM agents; you can find my work at https://foamliu.github.io/.

I am reading "Clock-gating and its application to low power design of sequential circuits" because we are building a benchmark of EDA agent tasks and want to score low-power sequential designs honestly, not just by whether they run.

Three questions:
1. Your per-flip-flop derived clock uses the covering relation between clock triggering transitions and flip-flop active cycles, computed from a quaternary model of clock behavior. How sensitive is correctness to the treatment of don't-care/X values, and are there data-dependent flip-flops for which a static covering relation is unsound without simulation?
2. Your synchronous derived clock requires the gating signal to be stable across the active half-cycle. Does this effectively require a latch-based integrated clock gate, and what timing criterion did you use to keep it glitch-free under skew?
3. For a harness that checks "functionally equivalent and lower power", which observables must be pinned (state encoding, don't-care assignment, clock waveform, power model) so we do not pass an unsound gating? Is there a small example where the obvious gating is actually incorrect?

Thank you for your time.

Best regards,
Yang Liu
