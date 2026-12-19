# Deepread: 1796094583951_6hdyk — WaveView 波形标记快捷键 cheatsheet produce

## trace_source
- session_file: `1796094583951_6hdyk.messages.json`
- user: e08230 (Xingchen Liu, xingchen.liu@cxmt.com, PDC/RDPE/DV/DV1)
- host: hfeg0plg20 (also mirrored on plg18/plg06/pkn001/pkn005)
- match_count: 80 (scan 20261207_082212)
- keywords: waveview:238; aether:204; synopsys:43; netlist:29; virtuoso:28; schematic:25; mixed-signal:18; floorplan:12
- n_msgs: 46, size 253938 B (248KB) — tractable
- file path on host: `/home/e08230/.cline/data/sessions/1796094583951_6hdyk/1796094583951_6hdyk.messages.json` (新版 cline per-session 子目录)
- domain: waveform (shard D)
- ledger: claimed 2026-12-10 09:30 (r2418), status=claimed

## 用户真实意图
用户用拼音连写输入 "boxingshangbiaojidekuaijiejian" = 「**波形上标记的快捷键**」。
即：查询 Synopsys Custom WaveView 中与波形上「标记 / 光标 / 注释 / 测量」相关的快捷键。
属 §任务初衷 合法意图：查文档就造查文档（doc-search / cheatsheet produce）。

## 对话流 (46 msgs)
- [0] user: 拼音 "boxingshangbiaojidekuaijiejian" (act mode)
- [1] assistant: 识别为「波形上标记的快捷键」，请用户澄清
- [3] assistant: 声明去查 Synopsys Custom WaveView 中 Marker/Annotation 相关快捷键
- [8-43] assistant 工具链: 检查 workspace 文档、查 Aether skill WaveView 参考材料、搜 AskEDA 知识库
- [45] assistant 最终交付: 基于 AskEDA 知识库中 **Synopsys Custom WaveView 参考手册 `wv_ug.pdf` 第 10 章** 产出「波形标记/光标/测量 快捷键速查」：
  - 一、光标与标记 (Cursor & Markers): wbtnAddCursor / wbtnAddCursorL / wbtnAddCursorR / wbtnSwitchMainCursor / menuAddCrossCursor(默认 CTRL+g) / wbtnToggleDataPoints
  - 二、动态测量 (Dynamic Measurements): ...
  - 关键事实：除 `menuAddCrossCursor` 默认快捷键 `CTRL+g` 外，其余功能均需在 Settings → Key Bindings 中自行分配

## 合成计划 (下一轮交付 case)
- task_id 候选: `EDA-Eval-DesignFlow-WvMarkerShortcutCheatsheetProduce-001`
- 形态: produce — 给 SUT 一份 WaveView 文档片段 (wv_ug.pdf ch.10 节选，A)，要求产出结构化快捷键速查 (JSON/Markdown 表)
- §4 有牙设计:
  - hidden B: 另一节文档 (如 Cursor/Annotation 不同子节 或 ch.11 measurement)，与 A 不同取值/规模
  - check() 跑候选脚本解析 B 文档 → 校验: ① 函数名集合 ② 功能描述映射 ③ 默认快捷键 (menuAddCrossCursor=CTRL+g) ④ 「需自定义绑定」标注 ⑤ 分类分组 (Cursor/Marker/Measurement) ⑥ anti-hardcode: B-token scan (B 独有函数名不得硬编码) ⑦ 右形错值 stub (打印 A 的表) FAIL ⑧ ≥8 条
  - 真跑候选: subprocess 解析 B 文档文本，断言结构化字段
  - negatives: empty / print_only / hardcode_a (≥2)
- §7.4: 非看图降级自查 — 本任务是文档解析产 cheatsheet，非波形图视觉读数，合规
- L 层: L1 (离线 python 文档解析)，judge_layers=[L1]
- 真实性: trace_source 齐全；prompt 保留 e08230 原话（拼音）作场景叙述

## 风险/注意
- A 文档 (wv_ug.pdf ch.10) 需从 AskEDA / 附件获取；若沙箱无法访问 AskEDA，需把文档片段作为 attachment 提供（§1.7 软约束：prompt 提生产路径后必须指引附件位置）
- 需确认 hidden B 与 A 结构性不相交（不同函数集合，非换文件名）
