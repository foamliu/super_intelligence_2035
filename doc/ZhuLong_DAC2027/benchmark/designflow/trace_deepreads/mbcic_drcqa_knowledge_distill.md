# 深读笔记 — mbcic: DRC QA 知识沉淀

- **session**: `1796278268972_mbcic`
- **user/host**: e0048916 @ hfeg0pkn005
- **match_count**: 165 (physical_verify)
- **msgs**: 23
- **date**: 2026-12-03

## 用户意图（逐字）
`/drcqa-view save M1.A.1 设计经验` — 把 DRC 规则 M1.A.1 的设计经验压缩、清洗后保存为 drcqa-viewer 插件的知识条目（frontmatter markdown，落盘 `~/.cline/plugins-data/drcqa-viewer/knowledge/`，同名 title 原位覆盖）。

## 真实动作链
1. 探查工作区 `/home/e0048916/Documents/code/qa/`，发现 M1.A.1 设计产物：draft YAML、good/bad JSON、add_bad1g_lshape.py、verify_bad1g.py
2. 读插件 `index.js` 确认 `qa_save_knowledge` 落盘机制：frontmatter(title/tags/created/updated) markdown → knowledge/ 目录，同名覆盖
3. 读设计产物：draft/M1.A.1.yaml、good_M1.A.1.json、bad_M1.A.1.json、input_DR_m1.md(#2409 规则行)
4. 跑 verify_bad1g.py → **失败**（`bad1g missing in bad JSON`）：bad JSON 只有 bad_crit/bad_1g/bad_30pct 三类，add_bad1g_lshape.py 尚未生效
5. 写 save_knowledge_m1a1.py（等价复刻 qa_save_knowledge 格式）→ 执行落盘成功
6. 回读验证 frontmatter + 中文正文完整

## 关键事实（全部有文件证据）
- **规则**：M1.A.1 = Min M1 area，A1 ≥ 0.00368 μm²，轨A，severity A（input_DR_m1.md #2409）
- **场景**：good/bad 各 3 类（crit/1g/30pct），行布局 y=0/1/2，每类 2 area（0.2 横条 + 转置竖条）
  - crit：good 0.00370 / bad 0.00350
  - 1g：good 0.00380 / bad 0.00340（crit 基础上高度 ±0.0005，"再偏1步"）
  - 30pct：good 0.00480(+30.4%) / bad 0.00250(−32.1%)
  - label：文本 "M1.A.1 <category>"，置于形状顶边上方 0.03、水平居中
- **bad1g L 形补充**（脚本已备、尚未生效）：
  - 两个等宽臂 L 形（l_shape_corner_bl + l_shape_mirror_v，与 M1.W.1 第 2 个 L 同款）
  - W=0.02, L=0.095, 面积=2LW−W²=0.0034 < 0.00368 → bad
  - 关键约束：臂宽 0.02 ≥ M1 最小线宽 0.014，确保只违反面积、不串扰 width 规则
  - shoelace 复算面积 assert |a−0.0034|<1e-12 且 a<limit
  - 放置：Y0=3.0（避开既有三行），X2=0.5；label 顶边上方 0.03
  - 幂等写入：重建 bad dict，bad1g 插在 bad_1g 之后，indent=1，末尾换行
- **verify_bad1g.py 覆盖点**：bad1g 仅在 bad 侧；每 area 1 polygon（type/layer/purpose 校验）；shoelace<limit；label 文本+高于顶边；与既有场景无坐标重叠；draft↔JSON 类别一致（YAML bad 侧含 bad1g, kind=func, shape=L_polygon）
- **清洗纪律**：删除无证据的"为什么加 L 形"动机猜测；如实记录 verify 失败状态 + 三步待办

## 合成方向（C shard case）
- **domain**: physical_verify
- **layer**: L1（离线 Python，无真实 EDA 工具依赖）
- **任务**：给定 DRC QA 设计产物（规则行、good/bad JSON、draft YAML、verify 脚本、add_bad1g 脚本、插件 save 格式规格），产出 `distill_knowledge.py`——读产物目录 → 计算面积/参数 → 如实记录 verify 状态 → 生成 frontmatter markdown 知识条目
- **A（可见）**: M1.A.1 真实产物（verify 失败）
- **B（隐藏主判）**: M2.A.1 合成产物（不同层/限值/几何，verify 失败）
- **B2（隐藏反硬编码）**: M3.A.1 合成产物（verify 通过——bad1g 已落盘，测脚本是否如实记录 pass 而非硬编 fail）
- **判分**：check.py 跑 distill_knowledge.py on B → 解析输出 md → 独立从 B 产物复算面积/参数/verify 状态对比
