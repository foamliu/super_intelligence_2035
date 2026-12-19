# jylo7 深读 — pcell SKILL 库引用规范化 + 内容审计

- **trace**: `1795236890519_jylo7.messages.json`（hktklin @ hfeg0pkn002, mc=230, D-pure cellview:391+dbcreaterect:249+virtuoso:232+ddgetobj:117+dbget:99+dbcreatepath:59+transistor:7+cmos:7）
- **size**: 297KB / 69 msgs（41 user / 28 assistant），4 条真实 user_input
- **域名归属**: D（schematic_netlist · SKILL/.il pcell 文件 · ddGetObj 库引用规范化），无 verilog/drc/lvs/spectre 噪声
- **eda_flow**: open_session + scp（hfeg0pkn002 免密 OK）+ run_commands 全 OK；.75 REACH_OK

## 真实任务（4 条 user_input）

工作目录 `/proj/lacaa/TV1_FS_Virtuoso/workdir/hktklin/skl/L20/`，内含 16 个 `.il` SKILL 文件（7 个文件名带 `pcell`）。每个文件第 1 行形如 `ddGetObj("<lib>") "<cellName>"`。

1. **[0]** 文件名带 `pcell` 的文件：内容 `lacaa_ldo`→`lacaa_common`，内容 `_HT` 去掉。
2. **[25]** （policy 拒写后重发，同 [0]）— agent 改走 `/ai_sandbox/.../agentdir/hktklin/replace_pcell.py`（python-runner，可写沙盒）执行 sed 式批量替换，再 read_files 验证 7 个文件第 1 行均为 `ddGetObj("lacaa_common")`、cell 名无 `_HT`。
3. **[43]** 文件名带 `pcell` 的文件：内容 `tap_p`→`lacaa_common`，内容 `_SKILL` 去掉。agent 发现仅 `common_tap_L20_coner_pcell_SKILL.il` 仍含 `tap_p`+`_SKILL`，单文件替换。
4. **[57] 审计（核心可判分意图）**：「检查 L20 下文件内容不带 `lacaa_common` 找出来，有带 `_SKILL` 的文件找出来，有带 `_HT` 的文件找出来」。agent 写 `check_pcell.py` 扫全部 16 个 `.il`，按**全文内容字面子串**判定（与文件名无关），输出三类违规清单 + needs_fix 结论。结果：2 个文件（`common_tap_L20_lr_fin2_SKILL.il` / `common_tap_L20_lr_fin4_SKILL.il`）仍含 `tap_p`+`_SKILL`，`_HT` 已全清。

## 关键语义（造题映射点）

- **判定按内容字面子串，不按文件名**：文件名带 `_SKILL`（16 个）但内容已清的不算违规；文件名不带 `pcell` 但内容违规的仍要抓（审计覆盖**全部**文件，非仅 pcell 命名）。
- **三类互不排斥**：一个文件可同时归 `not_lacaa_common` + `has_SKILL` + `has_HT`；`needs_fix` = 三者之并集；`clean` = 三者皆不满足。
- **空文件**：无 `lacaa_common` ⇒ 归 `not_lacaa_common`（⇒ needs_fix）。
- **lib 引用 token**：违规库引用可为 `lacaa_ldo` 或 `tap_p`（均为「非 lacaa_common」）。
- **`_SKILL`/`_HT` 可出现于 cell 名后缀或注释**，只要内容含该子串即归违规类（字面子串）。

## 造题映射 → EDA-Eval-DesignFlow-PcellLibAudit-001

- **domain**: schematic_netlist · **LIVE-NA[L0,L1]** · reframe 为 state-JSON 驱动纯 Python `pcell_audit.py`（`--state <state.json> --out <report.json>`），剥离 live Virtuoso 文件系统。
- **state.json 形状**: `{"dir_name":"L20","files":[{"name":"<fn>.il","content":"<全文>"}]}`。
- **report.json 形状**: `not_lacaa_common`/`has_SKILL`/`has_HT`/`needs_fix`/`clean`（各为排序后的 name 列表）+ `per_file`（每文件三类 bool + needs_fix bool）+ `summary`（total/6 类计数）。
- **可见 A**: 8 个 `.il`（含 pcell/非 pcell 命名、含 `lacaa_common`/`lacaa_ldo`/`tap_p`、含 `_SKILL`/`_HT`/空文件），gold 独立复算。A-leak token = `AMN_L20`。
- **隐 B**: 10 个文件，完全不同命名（无 `AMN_L20`），不同违规分布，含非 pcell 命名违规文件（测审计全覆盖）+ `lacaa_common` 在注释但 ddGetObj 为 `tap_p`（测字面子串）。
- **隐 B2**: 6 个文件，测 filename-vs-content（文件名 `_SKILL` 但内容清 ⇒ 不归 has_SKILL）+ 非 pcell 命名违规文件被抓。
- **anti-hardcode (cond l)**: check 读 state_A，对 file1（clean）注入 `tap_p`+`_SKILL`、file6（has_SKILL）清成 `lacaa_common`，重跑候选；报告须跟踪新 gold（file1 翻 clean→fix、file6 翻 fix→clean），击败硬编码 A 答案。
- **14 conds a-n**；4 neg（empty_stub / hardcode_a / print_only / wrong_logic[按文件名判 _SKILL]）全 FAIL distinct；REF PASS 14/14；§4.9 三假 FAIL。
