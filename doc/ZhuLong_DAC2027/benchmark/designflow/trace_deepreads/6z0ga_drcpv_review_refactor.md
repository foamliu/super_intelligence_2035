# Deepread: 6z0ga — drcpv DRC pattern tool 代码审查优化

- **session**: 1795773073934_6z0ga.messages.json
- **user/host**: xxchen @ hfeg0plg56 (10.129.35.75)
- **mc**: 792 (drc:4118; calibre:190; .gds:168; schematic:105; techfile:69; rtl:39; pdk:29; .def:19)
- **domain**: physical_verify (DRC pattern tool 代码审查驱动重构)
- **claimer shard**: C
- **size**: 586 msgs (295 user / 291 assistant), 1.58 MB
- **tools**: editor×174, read_files×63, run_approved_command×50, list_allowed_files×5
- **session status**: completed (agent gave final summary)
- **file path on host**: `/home/xxchen/.cline/data/sessions/1795773073934_6z0ga/1795773073934_6z0ga.messages.json` (cline 已改为 `<sid>/<sid>.messages.json` 目录结构，旧 flat 路径不可用 — 本轮踩坑)

## 真实用户意图（唯一一条 user_input）

> ### 优化CODE 代码: drcpv
> 我找其他模型审查了一下当前的代码，
> 审查报告位置：review/code_20261127
> 把问题反馈了出来，你一项一项排查，看看是不是真问题，可以优化。

用户用「其他模型」对自己的 drcpv（DRC pattern verification tool）Python 代码库做了一份代码审查报告（`review/code_20261127`，95 项 H/M/L 分级），让 agent 逐项核实是否真问题、能优化就优化。**不是跑 DRC**，是**按审查报告重构/修复既有框架代码**。

## 代码库

- 根目录: `/home/xxchen/workspace/DRC_pattern_tool/0.7/drcpv_develop`
- 包: `drcpv/{script,device,function,gui,gui/ui,gui/generate,gui/gdsview,gui/model,shapeFeature,manual_html}`
- 关键文件: `script/config_parser.py`, `script/qa_pattern_tool.py`, `script/function_common.py`, `script/plugin_loader.py`, `script/label_flatten.py`, `script/layer_map.py`, `script/pattern_common.py`, `gui/ui/param_config_dialog.py`, `gui/gdsview/ui_mainwindow.py`, `gui/generate/qa_runner.py`, `gui/generate/generator.py`, `gui/generate/gds_view_bridge.py`, `gui/validation.py`, `gui/param_help.py`, `gui/app.py`, `gui/context.py`, `device/mos_module.py`
- 配套: `AGENTS.md`, `PROJECT.md`, `checkList.md`, `layer.map`, `qa_config_device.txt`, `tasks/`, `review/code_20261127`

## Agent 的交付（最终 summary 摘要）

审查报告 95 项（H1-H15 / M1-M44 / L1-L36）**逐项读了代码判定**，分三档：确诊 / 部分成立 / 不成立。完整判定表写入 `tasks/drcpv_code_review_20261127.md`。

**已修复（31 项 + 4 项同类扩展）**，分类：
- **崩溃**: H1 `_WORKSPACE` NameError（File>Open 必崩）、H3 QThread deleteLater、H4 GDS length=0 死循环、M27 NA 编号查重、M28 表跨度残留、M37 clipper 返 None
- **静默错误结果**: H5 `{lay1enclay2 0}` 变 False、H6 重复 waive 块失效、H7 textLayer 笔误画到 errorLayer、M1 checkStep×GRID 顺序、M13 无 rule_label_text 崩溃、M15 收缩翻转负面积、M41/M42 GDS 解析健壮性
- **GUI 体验**: H2 刷新改异步 QThread（原冻结 5 分钟）、M21 cancel 真正杀进程组（0.4s 生效）、M29 closeEvent 未保存提示、M25 calibledrv 中文提示、L19 日志滚屏
- **可移植性**: H13/H14 去掉硬编码 0.6 路径、M34 按路径 import map 脚本、M31 编码容错
- **一致性**: M11 注释 1.5×、M12/L7 缺省值常量化+告警、L24 注释与实现一致、L13 版本 0.7、L17/L30/L34 导入/死代码

**最关键发现 H12（重命名 bug）**: 报告说"`_save` 又 `set_qacell(old_id)` 走 append"，真实根因更深——`_apply_form_to_cell()` 末尾**无条件** `ctx.set_qacell(c.rule_id, c)`，导致校验用的 draft 被写进 model，"查重命中的是自己"。修法：把 draft 与提交彻底分开（`commit=False`）。

**未修（8 项，记录理由）**: H8（flatten 去重键）、H10（VIRLAYER 递归语义）、M5（layer_map key）、M9/M10/M19（结构重构）、M14、M32、L28 —— 语义/结构级变更，"风险大于收益"。

**验证证据**:
- 全树 py_compile COMPILE OK
- 纯逻辑断言 38/ALL PASS
- 离屏 Qt（pyqt5-rhel6）20/ALL PASS
- 取消/线程生命周期 5/ALL PASS（取消 0.4s）
- 全量 CLI（72 cells）exit 0、0 告警、3113 cells / 17637 poly / 3482 text

**交付物**: 代码 script/(8)+device(1)+shapeFeature(1)+function(1)+gui/(20)；文档 `drcpv/update_history.md`(rev22)、`tasks/lessons.md`、`tasks/drcpv_code_review_20261127.md`；临时脚本 `temp_review_20261127/`（~750KB，含两次 CLI 回归产物）。

## 合成方向（下一轮 ETA）

- **LIVE 分类**: LIVE-NA（判分依赖代码重构正确性，非真 EDA 工具产物；纯 Python 代码静态/逻辑断言校验）
- **deliverable**: 重构后的代码 zip（或 solve.py 补丁脚本）
- **A**: 原始 drcpv 代码库 + review/code_20261127 审查报告（scp from xxchen@hfeg0plg56:/home/xxchen/workspace/DRC_pattern_tool/0.7/drcpv_develop）
- **B (hidden)**: 同代码库但审查报告换成 B 变体（不同的 issue 集合 / 不同的 rule_id / 不同的 layer 名），让 SUT 按报告重构
- **check() 断言方向（≥8）**: 校验 B 报告里指定的具体修复点是否落地——例：① 某崩溃项的 NameError 引用已消除（grep 不到 `_WORKSPACE`）② H12 类 draft/commit 分离（`commit=False` 出现且 `set_qacell` 在 draft 路径不无条件调用）③ cancel 杀进程组（`os.killpg`/`kill -9` 出现）④ 某静默错误项的条件式从 `{... 0}` 改为正确判定 ⑤ py_compile 全过 ⑥ 某硬编码路径消除 ⑦ 缺省值常量化 ⑧ 未修项的"理由记录"存在
  - 桩体检 Q2: 形状对但物理量错能骗过吗？check 跑 py_compile + 逻辑断言 + grep 具体修复点，shape-only 骗不过
- **关键资产获取**: 需 scp 整个 drcpv 包（含 review/ 与 tasks/drcpv_code_review_20261127.md 判定表）。注意代码库在 xxchen 机上是 agent **改后**状态；原始 pre-refactor 版本需从代码库 git history 或 review 报告反推。B 变体可基于 review 报告 sed 改 issue-id/rule_id/layer 名造一份"假报告"+ 对应的"应落地修复点"清单。
- **复杂度**: 高（多文件 Python 代码库 + 95 项审查报告）。下一轮需 dedicated 合成轮。

## 备注

- 本轮踩坑：cline session 存储已从 flat `<sid>.messages.json` 改为 `<sid>/<sid>.messages.json` 目录结构。旧 flat 路径 `cat`/`scp` 报 "No such file"，需 `ls <sid>*` 发现目录后进目录取文件。后续选料脚本需适配。
- 6z0ga 在 summary.tsv 中出现在多台 host（hfeg0plg56 + hfhds201 等），因 xxchen home 跨机 NFS 共享；取文件优先 ssh hfeg0plg56（其本机）。
