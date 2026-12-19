# 深读笔记 · wqeeo · Aether PowerFill Runner SKILL.md 编写

- **session**: `1795143431133_wqeeo` · user `cuij` @ `hfhds201` · mc=65 (aether:391/pyaether:192/virtuoso:136/drc:41/calibre:10)
- **trace 路径**: `/home/cuij/.cline/data/sessions/1795143431133_wqeeo/1795143431133_wqeeo.messages.json`（292KB / 78 msgs，本机持久）
- **claim**: r1821（ledger C）

## 用户意图流（多轮，连续同一 workspace `/home/cuij/13_AI/PowerFill/`）

1. **[0]** `eda_agent` 触发：用户给 `virtuoso-powerfill-runner` 的 SKILL.md + 三段调用代码素材，问 PowerFill 批量无人值守跑法。
2. **[15]** 用户贴 `virtuoso-powerfill-runner` SKILL.md 全文，要 agent 拆解「GUI→批处理」改造成本。
3. **[17]** 问 SKILL.md 里 `---`/`###`/`"""` 符号作用（Markdown 排版 vs 代码语法）。
4. **[19]** 问 SKILL.md 由 AI 写还是开发者写（source-of-truth 哲学）。
5. **[23]** `continuous-learning` 触发：要为 **Aether(PyAether) 平台** 新建 `aether_powerfill_runner` skill（落点 `/home/cuij/13_AI/PowerFill/skill/aether_powerfill_runner/`，空目录已建好等填）。
6. **[56]** 「一步一步来，先写 SKILL.md」→ **核心交付请求**。
7. **[62]** gvim 打开 SKILL.md 中文乱码（编码问题）。
8. **[68]** 「把 SKILL.md 中文全部替换成英文」→ 最终交付 = **英文版 SKILL.md**。

## agent 工具链与关键产物

- `list_allowed_files` / `read_files` 探素材：`/home/cuij/.cline/skills/eda_agent/scenarios/layout_optimization/`（Virtuoso 版 PowerFill 场景卡）、`/apps/imctf/cad/init/settings_aether/python_ae/`（Aether 一手来源）、`/apps/imctf/cad/script/PowerFillTool/genPowerFill.py`（去 GUI 引擎）。
- `run_approved_command(python-runner)` 跑自写检索脚本（`_search_powerfill.py`/`_grep_skill.py`/`_peek.py`/`_src.py`）确认 Aether 侧 PowerFill Python 源真实存在（避免编造路径）。
- `editor` 写 `aether_powerfill_runner/SKILL.md`（[57] 中文版 6334 字符 175 行 → [69] 英文版 10703 字符）。
- `run_approved_command(python-runner)` 跑 `_enc.py`/`_verify_en.py` 验证 UTF-8 无 BOM + 中文残留 0。

## 核心交付件：英文版 SKILL.md（msg 69，10703 字符）

**YAML frontmatter**:
- `name: aether-powerfill-runner`
- `description:` 含 source-of-truth 路径 `ut/IMCutGenPowerFill.py, veri/CXMleRunPowerFill.py, le/cxmt_layout_convertYlayerToPcell.py in settings_aether/python_ae` + `host /apps/imctf/cad/script/PowerFillTool/genPowerFill.py`；明确「Virtuoso(SKILL) 版属 layout_optimization 场景，本文件是 Aether 平台 sibling，不重复」。

**章节结构**:
1. Context & Problem（3 annoyances 表：GUI 要人点 / 参数散 / 图形依赖 → 解法 de-GUI/config-driven/pyAether 沙盒）
2. Direction principles（先对齐口径再优化 / 优化降阻兜底正确性 / 未本地验证不算事实 / source-of-truth / 不重复）
3. Execution flow（4 步闭环：`RsCalc 测量 → AutoVia 插孔 → PowerFill 铺铜填充 → RsCalc 重测验证`）
4. Step 0 配置参数表（process/libName/cellName/viewType/workDir/powerName/strminLib/runMode...）
5. Files 目录结构（SKILL.md / prompt.md / config.py / scripts/{gen_aether_powerfill_agent.py, genPowerFill.py} / assets/run_aether_powerfill_nogui.py / references/）

**已核实一手来源**（agent 用 `_src.py` 验证文件真实存在）:
- `/apps/imctf/cad/init/settings_aether/python_ae/ut/IMCutGenPowerFill.py`
- `/apps/imctf/cad/init/settings_aether/python_ae/veri/CXMTleRunPowerFill.py`
- `/apps/imctf/cad/init/settings_aether/python_ae/le/cxmt_layout_convertYlayerToPcell.py`
- `/apps/imctf/cad/script/PowerFillTool/genPowerFill.py`

**已核实函数名**: `IMCutGenPowerFill` / `CXMTPowerFill_fromYLayer` / `IMCleAutoViaForPowerFill` / `runPowerFillCB` / `cxmt_layout_convertYlayerToPcell`

**诚实标注**: 沙盒拉起方式 / 各步真实调用签名 / 配置默认值标「待验证/to-build」，不写「已跑通」。

## reframe 评估（本轮深读结论 · DEBT 1）

**意图真实性**: ✅ 真实多轮 trace，用户明确要「为 Aether 平台 PowerFill 写 SKILL.md」+「翻成英文」，可溯源。

**契约适配问题**（为何本轮未合成）:
- 交付件 = 一份 Markdown 文档（SKILL.md），**无可执行脚本**。
- design_flow 契约 §4.1（A 给 SUT / B hidden，check 只跑 B）+ §4.2（≥1 条用 subprocess 在 B 上执行候选脚本）对**文档型交付**不适配：没有「在 B 上跑脚本产出结构化输出」的环节，B 只能是另一主题的 SKILL.md，check 退化为纯结构/内容断言，无 subprocess 真跑牙。
- §4.9 三假（empty/printonly/core_deleted）对纯文档可设，但「core_deleted」对文档定义模糊；整体牙口弱于脚本型 case。
- 与既有 C-shard PowerFill 主题 case（`PwrFlowConfigAudit-001` 配置审计 / `AapgDummyFillVerify-001` dummy-fill verdict）主题重叠，虽交付类型不同（doc vs script），但多样性增益低。

**可能的强行 reframe（不推荐）**: 把 SKILL.md 拆成「SKILL.md + 一个生成脚本」，让 SUT 交付生成脚本 + 文档，check 跑脚本生成 B 主题文档再断言。但这偏离用户原意（用户只要 SKILL.md），属过度设计。

**结论**: wqeeo 暂存为 DEBT 1 候选，**不强行合成**。若后续需要 doc-authoring 型 case 可回取；当前优先级是找符合 §4.1/§4.2 脚本交付契约的 fresh trace。

## 池质量发现（r1821 选料 Screening）

r1817 落地的 fresh hfhds201 池（398 条）top C 域候选本轮逐一深读/screen：

| sid | user | mc | 判定 | 理由 |
|---|---|---|---|---|
| m4aia | e0020134 | 34 | **parked (dup)** | Calibre SVRF PDF→skill 蒸馏 = SvrfSkillDistill-001 (5h4m9) 同用户同任务 |
| dhrfs | e0020134 | 43 | **parked (off-domain)** | zl-cli model 切换教程，非 layout/C 域 |
| cymp2 | colinxu | 51 | **parked (thin)** | list-libs Q&A，agent 卡在 API 检索循环未执行(SIGKILL)，<8 断言可行 |
| ek7ap | colinxu | 36 | **parked (thin)** | what-cellview-open/list-libs Q&A，空结果，无交付件 |
| 6v2bz | chengk | 41 | **parked (thin)** | cross-probe doc-search Q&A，无可运行交付件 |
| wqeeo | cuij | 65 | **claimed (DEBT 1)** | PowerFill SKILL.md 编写，doc-only 不适配 §4.1/§4.2，暂存 |

**结论**: fresh hfhds201 池 top C 域（mc≥34）已无强脚本交付型 trace；剩余多为 Q&A/doc-search/doc-authoring。**下轮应扩面**：① 扫 rows450+（mc<34）hfhds201 fresh；② 用 r1816 修正排除集扫 pkn/plg compute hosts（先 ssh ls 验 trace 存活再 claim，吸取 r1813 NFS-purge 教训）；③ 考虑 .75 本机 cuij/其他用户更多 session。

## ETA

r1822: 用修正排除集扩面选料（pkn/plg 验存活 + hfhds201 rows450+），找符合 §4.1/§4.2 脚本交付契约的 fresh trace 合成 1 case；wqeeo DEBT 保留待议。
