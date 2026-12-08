# 草稿 · HotSpot: a compact thermal modeling methodology for early-stage VLSI design（IEEE TVLSI 2006，B 轨 #711）

- 收件人：Kevin Skadron（University of Virginia；`skadron@virginia.edu`，本人主页 `cs.virginia.edu/~skadron/` 明文 = A 级当前地址）
- 论文：`10.1109/tvlsi.2006.876103`（B 轨 #711，Huang / Ghosh / Velusamy / Sankaranarayanan / Skadron / Stan，IEEE TVLSI 14(5):501–513，2006，被引 OpenAlex 1,213 / Crossref 933）
- 语言：英文（判据 = 英文姓名族属 + 美国机构，无中文/日韩/欧陆母语信号）
- X：`@skadron` 经 `<title>` 核为「putra satrya」（他人）⇒ 未找到 X，不猜
- 落款：固定两行 `Best regards,` / `Yang Liu`
- 三问只对本篇成立：① 叠层封装紧凑热模型里误差主导项（热阻/热容/互连自热）与标定流程；② 让「功耗-热」结论可复算所需的最小、非专有输入；③ 仅能跑短仿真时，稳态 + 小修正能否界定瞬态峰值、何处失效。
- 抗模板：以「做可执行判分的低功耗/热题、重读 HotSpot」起句；与本窗另一封（Memory access scheduling）零共用开头/句式。

---

**Subject:** HotSpot: three questions on making thermal conclusions reproducible

Dear Dr. Skadron,

I am Yang Liu, and I work on LLM agents and execution-verifiable design benchmarks (homepage https://foamliu.github.io/). I have been re-reading "HotSpot," because I want to add power/thermal tasks to our benchmark in a way that is reproducible rather than dependent on proprietary setup. Three questions, very much in your area:

1. In the compact stacked-layer model (silicon + package, plus the interconnect self-heating power/thermal model), which parameters dominate the prediction error at the pre-RTL/presynthesis stage - the thermal resistances/capacitances of the package, or the interconnect self-heating term - and what calibration workflow do you consider adequate when only public, coarse data are available?

2. For a benchmark that must be execution-verifiable, what is the minimal, non-proprietary set of inputs (floorplan/area, layer stack, power trace granularity, ambient/boundary conditions) that is still enough to make a thermal conclusion reproducible and hard to game?

3. In practice we can only afford short transient runs per design iteration. Can the transient peak be bounded reasonably from a steady-state solve plus a small correction, and if so, under what conditions does that shortcut break down (e.g., bursty power, thin dies, strong lateral coupling)?

Thank you for your time and for a tool that so many of us rely on.

Best regards,
Yang Liu
