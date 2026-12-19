# Deepread: 1795426299983_t99ng — SKILL PCell tap_p/_SKILL 名称修正

- **session**: 1795426299983_t99ng (135 msgs, 336 KB)
- **user**: hktklin @ hfeg0pkn002 (mc=210)
- **domain**: layout_virtuoso (SKILL PCell `.il` 源文件改写)
- **trace_source keywords**: pyaether:226; aether:160; drc:106; cmos:70; .gds:50; cellview:41; calibre:39 (tools: 116 pyAether / 31 dbShape / 24 dbGet / 19 schematic / 15 calibre / 13 cellview / 8 virtuoso)
- **ledger**: claimed r1813, domain=layout_virtuoso, status=claim

## 用户真实意图（原话）
> 「如下目录 `/proj/lacaa/TV1_FS_Virtuoso/workdir/hktklin/skl/L54/AMN3P/` 文件中内容为 `tap_p` 替换为 `lacaa_common`，`_SKILL` 去掉」

同一意图在 trace 中重复 11 次（L54/AMN3P 与 L20/AMN3P 两个目录交替），因为 `.il` PCell 文件被外部流程不断重新生成（reverting），用户反复让 agent 重跑修正脚本。

## 文件形态
目录下 7–9 个 `.il` SKILL PCell 源文件，文件名形如：
- `common_AMN_L54_pcell_SKILL.il`
- `common_tap_L54_H_pcell_SKILL.il`
- `common_tap_L54_coner_pcell_SKILL.il`
- `common_tap_L54_edge_V_pcell_SKILL.il`
- `common_tap_L54_edge_lr_fin4_pcell_SKILL.il`
- `common_tap_L54_lr_fin2_pcell_SKILL.il`
- …（L20 同族）

每个文件首行是 SKILL PCell 头：
```skill
pcDefinePCell(list(ddGetObj("tap_p") "common_AMN_L54_pcell_SKILL" "layout") ...)
```
需改成：
```skill
pcDefinePCell(list(ddGetObj("lacaa_common") "common_AMN_L54_pcell" "layout") ...)
```
即：① `ddGetObj("tap_p")` → `ddGetObj("lacaa_common")`；② cell 名中去掉 `_SKILL` 后缀。文件名不改，只改内容。

## assistant 工具链
1. `get_agent_policy_status` / `list_allowed_files` — 探测可写根（`/proj/...` 只读，可写区在 `/ai_sandbox/.../agentdir/hktklin`）
2. `read_files` — 读目录下所有 `.il` 首行，识别哪些含 `tap_p`/`_SKILL`
3. 复用既有脚本 `fix_AMN3P_tap.py` / `fix_tap_p_v2.py`（`/ai_sandbox/.../agentdir/hktklin/`）
4. `run_approved_command` (profile=python-runner) — 跑修正脚本
5. 脚本输出形如：
   ```
   MODIFIED: /proj/.../L54/AMN3P/common_AMN_L54_pcell_SKILL.il
   NO CHANGE: /proj/.../L54/AMN3P/common_tap_L54_H_pcell_SKILL.il
   ...
   ```
6. 写临时 `verify_*.py` 全文扫描确认无残留 `tap_p` / `_SKILL`，跑完后清空（不能删文件）

## 关键产物（脚本行为，造题依据）
修正脚本逻辑（从 trace 输出反推）：
- 遍历给定目录所有 `*.il`
- 读首行（pcDefinePCell 头），若含 `ddGetObj("tap_p")` 则替换为 `ddGetObj("lacaa_common")`；若 cell 名含 `_SKILL` 则去掉
- 全文扫描其余行也做同样替换（防止 body 里引用 `tap_p` 库 / `_SKILL` cell）
- 逐文件打印 `[MODIFIED]` / `[NO CHANGE] <filename>`
- 幂等：再跑一次全 NO CHANGE

## 真实难点 / 牙点
- 文件名含 `_SKILL` 但**不应改文件名**，只改内容（agent 易混淆）
- cell 名去 `_SKILL` 要精确（`common_AMN_L54_pcell_SKILL` → `common_AMN_L54_pcell`），不能误伤 body 里其他 `_SKILL` 字串？trace 显示只动 pcDefinePCell 头的 cell 名 + ddGetObj 库名
- 幂等性：第二次跑必须全 NO CHANGE（退化提交「无脑 replace」可能破坏已修正文件或非幂等）
- 报告结构：必须逐文件给出 MODIFIED/NO CHANGE + 文件名，可解析计数
- 外部不断 revert → 脚本必须可重复执行

## 造题方案（r1814 合成 ETA）
- **case_id**: EDA-Eval-DesignFlow-PcellTapNameFix-001
- **domain**: layout_virtuoso · **层**: L1 · **judge_layers**: [L0,L1]（纯 Python 文本处理 SKILL 源，LIVE-NA，无真 EDA 工具依赖）
- **deliverable**: `fix_pcell_tap_name.py`（接受目录参数，改写 `.il` 内容，打印 `[MODIFIED]/[NO CHANGE] <name>` + 汇总计数）
- **attachments A**（visible）: L54/AMN3P 目录 7 个 `.il`（含 1 个需修正 `common_AMN_L54_pcell_SKILL.il`，6 个已正确）
- **hidden B**: L20/AMN3P 目录 9 个 `.il`（含 2 个需修正、1 个只缺 `_SKILL` 去除、6 个已正确；规模/取值与 A 不同）
- **check.py ≥8 断言**: ① zip 含脚本 ② 脚本可执行 ③ 跑 B 输出含 `[MODIFIED]`/`[NO CHANGE]` 行 ④ MODIFIED 计数==2 ⑤ NO CHANGE 计数==7 ⑥ 跑后 B 中无任何 `.il` 内容含 `tap_p` ⑦ 无 cell 名含 `_SKILL`（pcDefinePCell 头）⑧ ddGetObj("lacaa_common") 出现在所有原 tap_p 文件 ⑨ 幂等：再跑一次全 NO CHANGE ⑩ 文件名未改（zip 内 .il 文件名集合不变）
- **negative**: naive（只 print 期望串不改文件）/ always-NO-CHANGE（什么都不改）/ over-replace（把文件名也改了 / 误伤 body）
- **test_rationale**: k 条断言清单（k≥8，与 check 一一对应）
- **ref solve.py**: 实现上述逻辑，自验 PASS

## 备注
- trace 中 assistant 无法删临时脚本（只能 editor 清空内容）— 与造题无关，造题用独立 deliverable
- 文件不断 revert 是用户场景特征，不进判分（判分只看单次跑结果 + 幂等）
