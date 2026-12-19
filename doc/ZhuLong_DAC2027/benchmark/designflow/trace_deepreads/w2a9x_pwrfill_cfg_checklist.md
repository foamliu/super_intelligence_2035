# deepread: 1795855151320_w2a9x — Aether PowerFill 参数清单 skill 维护

- **session**: 1795855151320_w2a9x · user=cuij · host=hfeg0plg15 (10.129.8.138 NFS-shared home) · mc=610 · 780 msgs / 2.3MB messages.json
- **domain**: pg_layout (power-grid fill / physical verify) · keywords: aether:1842, drc:470, .gds:463, lib.defs:300, calibre:189, pyaether:125, rtl:71, cellview:63
- **tool histogram**: editor×174, run_approved_command×107, SandBox_MCP_Server__run_code×26, read_files×16, list_allowed_files×5, RAG_MCP_Server__search_apis×2
- **扫描路径修正**: scan 的 trace.tsv 路径 `/home/<user>/.cline/data/sessions/<file>` 缺一层子目录。真实结构是 `/home/cuij/.cline/data/sessions/<sid>/<sid>.messages.json`（probe 的 `find -maxdepth 3` 找到子目录里的文件，但 awk 拼路径时 $4 只取了 basename）。scp 直拼路径会 "No such file"，必须加 `<sid>/` 子目录。.75 sandbox 以 e0031982 身份 ssh 到 plg87，/home/cuij 是 world-rwx (drwxrwxr-x cuij dscqa)，可读。

## 真实意图
cuij 维护 `aether_powerfill_runner` skill（把 Aether 平台的 PowerFill 从"点 GUI 填表单"变成"参数集中、可复现、可无人值守"）。skill 正文 SKILL.md + 4 个 references 已写好，但 Step 1 末尾标注 *to build* 的 `aether_powerfill_config.py` 还没建——这是"正文不缺项"的硬缺口。用户说"可以引领我一步一步改吗"，agent 诊断后判定最该改的就是这个参数载体缺口，然后生成 `aether_powerfill_config.py`。

## 关键产物: aether_powerfill_config.py（只读参数清单模块）
**不是 runtime config**——引擎每次运行重新生成 config 文件名 `.<topCell>_powerfill.config_<时间戳>`，`get_info()` 按 `os.getcwd()` 重新拼路径；`IMCutGenPowerFill()` 无参全从 `aeGetCurDesign()`+`leGlobalVariables` 取并覆写 config。所以预先做一份 config 永远不是被读的那份。模块只是运行前人工逐项确认的清单，import 无副作用。

### 5 个分组（按"脚本能设吗？"排序）
| 组 | 变量名 | 类型 | 内容 |
|----|--------|------|------|
| A | GROUP_A_ENVIRONMENT_DERIVED | dict, 5 keys | project/version(cwd 正则 `^/proj/([^ /]+)/([^ /]+)/?`) + libName/topCell/viewName(`ae.aeGetCurDesign()`)。每个 value = 3 元字符串组(来源,怎么改对,错了坏什么)。topCell 含 "irreversible"(唯一不可逆库写入 strminLib/<topCell>_auto_pgfill) |
| B | GROUP_B_ENV_PROVIDED | dict, 4 keys | process/layerMap/drcRunPath/project_alt(leGlobalVariables 只读)。3 元字符串组 |
| C | GROUP_C_HARDCODED | dict, 5 keys | strmin_lib_default=`auto_pgfill` / convert_initial=`0` / config_name 模板 / rundir_tail=`genPowerFill` / engine_invocation 命令串(逐字含 `unset PYTHONHOME PYTHONPATH` + `genPowerFill.py` + 尾部 `-aether`) |
| D | GROUP_D_GUI_ONLY | dict, 6 keys | Power Name/StrmInLib/Block Name/Run Mode/core_count/Convert(仅 GUI 设，unattended 缺口)。3 元组。Convert 默认含 Yes(只有 Yes(1) 触发 pcell 转换+FastXOR) |
| E | GROUP_E_PREFLIGHT | list, 8 条 | Step 0 的 8 条 pre-flight 检查(含 cwd /proj 正则 + prohibited-fill layer) |

### 验证
agent 写完后用 `verify_pfconfig.py` import 验证：`OK groups: 5 4 5 6 8`（5 组结构完整，每个 value 是 3 元字符串组）。policy 引擎要求新建 .py 落 /home/cuij（不能 /tmp 或 /ai_sandbox）。

## case 抽象: PwrFillCfgChecklist-001
- **domain**: pg_layout · **judge_layers**: [L0,L1] 静态 LIVE-NA（deliverable 是纯 Python 文档模块，import 校验，不调 Aether/calibre）
- **deliverable**: `outputs/submit.zip` 顶层 = `aether_powerfill_config.py`
- **A**: prompt.txt + spec.md + SKILL.md + references/(how_powerfill_actually_runs / genpowerfill_config_blackboard / how_to_target_project_lib_cell)
- **B 隐藏**: 判分器内嵌的期望结构（5 组 key 集合 + engine_invocation 三处逐字细节 + strmin_lib_default==auto_pgfill + Convert 含 Yes + preflight 覆盖项）
- **check.py 15 断言(c1..c15)**: ① zip 含文件+compile ② import 无副作用 ③ GROUP_A 存在 ④ 5 keys 精确 ⑤ 3 元字符串组 ⑥ topCell 含 irreversible ⑦ GROUP_B 4 keys ⑧ 3 元组 ⑨ GROUP_C 含 engine_invocation+strmin_lib_default ⑩ strmin_lib_default==auto_pgfill ⑪ engine_invocation 三处逐字 ⑫ GROUP_D 6 keys 含 Convert+Power Name ⑬ Convert 默认含 Yes ⑭ GROUP_E 8 条 list ⑮ 覆盖 cwd /proj + prohibited
- **自验**: ref PASS 15/15；3 neg(drop_viewname→c4 / drop_aether_flag→c11 / drop_convert→c12) 全 FAIL distinct；§4.9 三假 OK；SKIP_RUN=1 部署 6 附件 + 无泄漏 + jsonl C=665→666

## 注意
- 这个 session 后半段(MSG 28+)用户给了真实工作路径 `/proj/dscqa/V0_20261123Fchip_Clean/workdir/cuij/cuij_powerfill/test_20261128`，agent 实际跑了 PowerFill（SKILL.md 已更新为 verified end-to-end 2026-11-28）。但本 case 只取前半段的 `aether_powerfill_config.py` 产物——它是最干净、最可静态校验的确定性 deliverable。
- engine_invocation 的三处逐字细节是"只能从 how_powerfill_actually_runs.md §1.3 推导"的反硬编码锚点。
