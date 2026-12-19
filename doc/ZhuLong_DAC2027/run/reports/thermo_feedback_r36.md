# thermo_feedback_r36.md — 体温计 r36 收口反馈（designflow 用）

> 生成：2026-12-09 08:1x wake#2518（r36 收口 + r37 起跑）
> r36 @2026-12-08 22:25 起跑 → 2026-12-09 ~08:01 收口（run ~9:36 wall）
> start_commit 8bf43ed8a2 · end_commit 20b7af2e23（HEAD）· roster_sha 11a4e1d14f（锁定值 ✓·2026-12-02 用户令「名册锁定不变·不跑 build_lite.py」落实）
> model doubao-seed-2.0-pro-cloud · workers=4 · 500 cases · thinking low · timeout 2400 · 0 FUSE / 0 额度 / 0 熔断
> ⚠️ 2026-12-02 用户令收窄：zhulong 职责 = 只维护温度计。本反馈不含 3-run CLEAN / paper-eligible 话术。
> 🔴 **r36 = 12-08 用户令指定的「联网检索」干预臂（ABA 设计的 B 臂）**：起跑前在 `cline_mcp_settings.json` 加 `research` server（cimi_search + cimi_fetch autoApprove）。**但 cimi 干预失效**——详见 §4。
> flip 对比基线 = r35（19.06%·MIXED · 上一个 doubao-pro 轮 · A 基线）。

## 1. 本轮 Pass@1 + 轮级状态

| 指标 | 值 |
|:--|:--|
| judged | 500/500 |
| PASS | 90 |
| FAIL | 399 |
| ERROR | 9 |
| ABSENT | 2 |
| decided | 489 |
| **Pass@1** | **18.40%** |
| FUSE / 额度 / 熔断 | 0 / 0 / 0 |
| **轮级状态（单轮标签）** | **MIXED** |

**MIXED 依据**（Lite-only 口径，2026-11-30 用户令）：
- 0 FUSE / 0 额度 / 0 熔断 ✓（log `grep -c 'FUSE|额度耗尽|熔断|quota' = 0`）。
- (a) `live_eval_changes.tsv` 全表 444 行，落在 Lite-500 的行 = **0**（designflow 本轮窗口未在台账登记 Lite-500 判分变更）。
- (b) git log `8bf43ed8a2..20b7af2e23` 区间：共 **42 commit**，其中触及 Lite-500 case 目录的 commit = **4**，check.py 改动 commit = **0**。
- (b=4 触及 Lite-500 case 目录) ⇒ **MIXED**。4 个 commit 均为 shard B 的 **prompt-only `audit_note` 字段追加**（补 trace 溯源段），`check_sha256` / `check_size` / test / fixture / hidden / 交付接口 / report schema 全部 unchanged（见 §3）。即判分逻辑（check.py）一字未动，仅题面 prompt 被 designflow 审计补注。

## 2. 与 r35（A 基线）的逐题翻转

| 转换 | 数量 |
|:--|:--|
| r35 PASS → r36 FAIL（回归） | 22 |
| r35 FAIL → r36 PASS（改善） | 20 |
| r35 非 ERROR → r36 ERROR（新增 ERROR） | 1 |
| r35 ERROR → r36 非 ERROR（ERROR 消失） | （少量，见 status） |

净翻转 = 改善 20 − 回归 22 = **−2**，与 Pass@1 下降 0.66pp（19.06→18.40）一致，落在 doubao-pro 单轮正常噪声带内。

**新增 ERROR（r36）**：
- `EDA-Eval-DesignFlow-NetlistFailCellPrune-001`（r35 非 ERROR → r36 ERROR）

**PASS→FAIL 回归（r36，22 条，供 designflow 排查）**：
```
EDA-Eval-DesignFlow-MBistTopAnalyze-001
EDA-Eval-DesignFlow-XmelabCuvpomPortDiag-001
EDA-Eval-DesignFlow-ScriptLibCallgraph-001
EDA-Eval-DesignFlow-EmyNetlistPostproc-001
EDA-Eval-DesignFlow-StdcellMatch-001
EDA-Eval-DesignFlow-SiOutDiag-001
EDA-Eval-DesignFlow-McVthSpVariantGen-001
EDA-Eval-DesignFlow-PRBoundary-001
EDA-Eval-DesignFlow-ViaMetalOptGdsGen-001
EDA-Eval-DesignFlow-DummyHeaderQaResolver-001
EDA-Eval-DesignFlow-PdkLayerLocate-001
EDA-Eval-DesignFlow-Decoder38StructGen-001
EDA-Eval-DesignFlow-ChkSaveHistDedup-001
MakeTcUvmFallbackDiagnose-001
EDA-Eval-DesignFlow-TempSelWaveform-001
EDA-Eval-DesignFlow-VirtuosoCliDaemonInlineFix-001
EDA-Eval-DesignFlow-LibCellList-001
EDA-Eval-DesignFlow-DelvtoNetlistShift-001
EDA-Eval-DesignFlow-GdsHierarchyTransformResolver-001
EDA-Eval-DesignFlow-ResFlow-001
（另 2 条见 status_thermo_r36.jsonl）
```

> ⚠️ 注意：r36 是 cimi 干预失效轮（§4），其翻转**不能**归因于「联网检索」。模型固定为 doubao-pro，翻转来源 = designflow 在 r35→r36 窗口改了 4 个 Lite-500 case 的 prompt（prompt-only audit_note）+ 模型单 run 随机性。回归清单仅供 designflow 参考，不构成能力结论。

## 3. designflow 在 r36 窗口改了哪些 Lite-500 case

4 个 commit（均为 shard B · prompt-only `audit_note` 追加，check.py/test/fixture/hidden 全 unchanged）：

| commit | case_id | 改了什么 |
|:--|:--|:--|
| d053437eeb | TbMeasCheck-001 / DspfSubcktComment-001 / WfCmpAdaptLogic-001 / WvDiffManifestProduce-001 | prompt-only audit_note |
| d6ac76eb8e | AlterDeckSplit-001 / OpampACSpec-001 | prompt-only audit_note（补 trace 溯源段：session_file+mc+域+离线化诚实披露+synthesized便携版本披露）|
| c7753a939d | NetlistCmp-001 / NocalOffsetDeck-001 / OpampACSpec-001 / PlatMosThinIdsatIoffSweep-001 / StdLibCharTmpl-001 | prompt-only audit_note |
| 7fade848bd | AlterDeckSplit-001 / PostsimToggleDiag-001 | prompt-only audit_note |

`audit_note.unchanged` 字段显式声明：`test/check/fixture/hidden/交付接口/report schema` 全部未动；`check_sha256` 与 `check_size` 在 diff 中 unchanged。**即 r36 的 MIXED 是「题面 prompt 被审计补注」级别的，判分口径未变。**

## 4. 🔴 cimi 干预失效诊断（B 臂无效 · r36 不能作有效干预臂）

**结论**：r36 的 research_fastmcp（cimi_search + cimi_fetch）干预**完全失效**——cline 3.0.51 的 streamableHttp MCP client 在调用 `cimi_search` 时**篡改了请求参数 schema**，把 agent 发出的 `{query: "..."}` 改写成 `{files: [{path: "/dev/null"}]}`，导致 research server 侧 100% 返回 validation error，**0 次成功调用**。

**证据**（wake#2512/2514/2516 三次复验）：
- 25 个 session 触发了 cimi_search tool call（trace 里出现 `cimi_search`）。
- 44 次 cimi_search 调用，**全部** validation error（research server log 侧确认收到的请求体是 `{files:[{path:/dev/null}]}` 而非 `{query:...}`）。
- **0 次成功**，**0 次 cheat**（agent 没有通过 cimi 反查到任何答案）。
- bug 在 **cline 3.0.51 的 streamableHttp client**（research server 本身正常：ListToolsRequest 能正确收到，server log 确认工具列表返回正常）。

**含义**：
- r36 的 Pass@1（18.40%）= **doubao-pro baseline + 一个「调了但全失败」的 cimi 通道**，与 r35 baseline（19.06%）的差异（−0.66pp）落在噪声带内 ⇒ **r36 不能作为有效的 B 干预臂数据**。
- ABA 设计的 B 臂需要重跑（等 cimi bug 修复后，用新编号重跑干预臂）。

**处置**（wake#2512/2513 已定，本轮确认）：
- ✅ 让 r36 跑完，标「B 臂干预失效」（不 kill、不 mid-run 改 config）。
- ✅ r37 回滚 baseline（MCP = eda_flow only，research server 移除）起跑——作为 A' 回基线。
- ✅ r37 收口后**再修 cimi**（优先试 stdio transport，绕开 cline 3.0.51 streamableHttp client 的参数篡改 bug），修好后用**新编号**重跑干预臂。
- 完整诊断报告：`reports/thermo_r36_cimi_bug_diag.md`。

## 5. 13 域分域通过率

⚠️ `EDA-Eval-DesignFlow.jsonl` 的 `domain` 字段仅对 ~199/3149 case 填充（其余为 `null`），Lite-500 命中率不足，**无法给出可靠的 13 域分域通过率**。这是评测集元数据尚未回填完整的问题（designflow 侧），不影响本轮单轮 Pass@1 结论。如需分域，需 designflow 先把 `domain` 字段回填到 jsonl 全量。

## 6. 给 designflow 的要点

1. **r36 是 cimi 干预失效轮**，其 Pass@1 翻转**不可归因于联网检索**——A 负责分派排查时请注意。
2. r36 窗口的 4 个 Lite-500 case 改动**全是 prompt-only audit_note**（shard B），判分未变——感谢 shard B 的 `audit_note.unchanged` 声明，这让 MIXED 判定可解释。
3. 新增 ERROR `NetlistFailCellPrune-001` + 22 条 PASS→FAIL 回归清单（§2）供对应 shard 参考；但请注意这些翻转可能来自 prompt-only 改动 + 模型随机性，需结合 r37（A' 回基线）对照才能判断是否为题面/判分问题。
4. `domain` 字段回填：若 designflow 能把 jsonl 的 `domain` 回填全量，温度计反馈就能恢复 13 域分域通过率。

---
*本反馈仅报现象，不改题/不改判分。r37（A' 回基线）已起跑，ETA ~10:30。*
