# Policy Fix Smoke Test Evidence

> 生成时间：2026-12-10 18:30
> 任务书：BAIZE_HARNESS_TASK.md Q0（用户令 2026-12-10 18:xx）
> 方法：不打断 10×100 doubao predict；RCA 与 predict 并行做。

---

## 🔴 勘误（2026-12-10 21:3x · 用户追问 19:1x 第 1 条）：「zhulong 没有 run_commands tool」是错误结论

> 前版 RCA v2（f868d44bd7）与 MEMORY wake1201 声称「zhulong 二进制不使用 run_commands tool」，据此把 arm5 反例解释成「tool 不存在、policy 名义开启实际不拦」。**这是错的**。同事「arm5 能看到 run_commands 成功执行」是对的。本节给出源码级双重证据并纠正根因。

### 结论一句话

**zhulong harness 就是 eda_platform CLI（Cline fork），它有 `run_commands` tool；policy 引擎用硬编码的 `RAW_SHELL_TOOLS` 集合无条件 deny 它（与 `allowedTools` 无关）。arm5 反例的真实原因是「policy 引擎在那个 run 里根本没加载」（轴1 加载开关），不是「zhulong 无 run_commands tool」。**

### 证据 1：zhulong harness = eda_platform CLI

`run_single.py:316`（`run_zhulong_policy()` 与 `run_zhulong()` 同用）：
```
ZHULONG_BIN = [_bun, "run", "/nas_train/app.e0031982/harness/eda_platform/apps/cli/src/index.ts"]
```
zhulong 与 cline-patched 跑的是**同一套 SDK**（`/nas_train/app.e0031982/harness/eda_platform/sdk/`），区别只在 env（是否设 policy 变量），不在二进制 tool 集。

### 证据 2：`run_commands` 是 zhulong 的一等 tool（tool 注册表 / 工具名清单）

| 位置 | 原文 | 说明 |
|:--|:--|:--|
| `eda_platform/sdk/packages/core/src/extensions/tools/constants.ts:15` | `RUN_COMMANDS: "run_commands"` | 工具名常量 |
| `eda_platform/sdk/packages/core/src/extensions/tools/runtime.ts:43` | `id: "run_commands"` | 默认工具清单（headless 也注册） |
| `eda_platform/sdk/packages/core/src/extensions/tools/definitions.ts:326` | `createBashTool(...)` → `name: "run_commands"` | Bash 执行工具定义 |
| `eda_platform/apps/cli/src/acp/tool-utils.ts:16` | `run_commands: "execute"` | CLI 工具 kind 映射 |

`runtime.ts:43` 描述原文：`"Run shell commands from the root of the workspace for listing files, checking git status, builds, tests, and similar tasks."`

### 证据 3：policy 引擎**硬编码** deny `run_commands`（与 allowedTools 无关）

`eda_platform/sdk/examples/plugins/agent-policy-engine/index.ts`：
- **L112**：`const RAW_SHELL_TOOLS = new Set(["bash", "execute_command", "run_commands"]);`
- **L1413-1418**（`evaluateToolCall` 顶部，先于 allowedTools 判断）：
  ```
  if (RAW_SHELL_TOOLS.has(toolName)) {
      return {
          allowed: false,
          reason: `Raw shell tool ${toolName} is disabled; use ${APPROVED_COMMAND_TOOL} with a configured profile`,
      };
  }
  ```
- **L2893-2904**（`beforeTool` hook）：对**每一个** tool call 都调用 `evaluateToolCall`，无例外。

⇒ **policy 引擎一旦加载，`run_commands` 无条件 deny**。这不由 `allowedTools` 决定（`agent-policy-template.json` 的 `allowedTools` 里有没有 `run_commands` 都无所谓——RAW_SHELL_TOOLS 判断在 allowedTools 判断**之前**）。

### 证据 4：前版报告自己的 E1 证据已自证「run_commands 是被 deny 的 tool」

前版 RCA §1.2 引用的 arm8 旧 audit `/tmp/cline_policy_1004595/policy_audit.ndjson` L4 原文：
```
{"decision":"deny","action":"tool.before","reason":"Raw shell tool run_commands is disabled; use run_approved_command with a configured profile","toolName":"run_commands",...}
```
这行恰恰证明 `run_commands` 是 policy 引擎拦截的目标 tool（`RAW_SHELL_TOOLS`），而非「不存在的 tool」。前版报告 §1.3 说「zhulong 无 run_commands tool」与它自己 §1.2 的证据自相矛盾。

### 纠正后的 arm5 反例解释

- **同事看到的**：arm5（zhulong-policy）的 trace 里 `run_commands` 成功执行。
- **正确解释**：那批 run 的 `run_zhulong_policy()` 代码路径**没有真正加载 policy 引擎**——`03077a5f8a`（12-04）只设了 `CLINE_AGENT_POLICY_PATH`、**缺 `CLINE_REQUIRED_PLUGINS=agent-policy-engine`**（轴1），policy 引擎未加载 → `run_commands` 自由执行。
- **修复后**（`run_single.py:339-341` 已补 `CLINE_REQUIRED_PLUGINS`）：policy 引擎加载，`run_commands` 被 RAW_SHELL_TOOLS deny；模型在 policy rule（`index.ts:2428`「Raw shell execution is disabled」）指导下改用 `run_approved_command`，所以修复后 audit 里 `run_commands` 0 条（不是「tool 不存在」，而是「模型不调用 + 若调用必 deny」）。

### 由此引入的根因修正（对比前版 RCA v2）

| 轴 | 前版结论 | 修正后结论 |
|:--|:--|:--|
| 轴3 策略覆盖面 | 「run_commands 不在 allowedTools → 对 zhulong 不拦（黑洞）」 | **错**。run_commands 由 RAW_SHELL_TOOLS 硬编码 deny，覆盖率无黑洞。真正的洞是轴1（引擎未加载）。 |
| 反例2 arm5 | 「zhulong 无 run_commands tool」 | **错**。zhulong 有 run_commands；arm5 反例 = 轴1 引擎未加载。 |
| 轴4 假验证 | 未查 allow 侧 / 未做负例 | **加重**：前版把「audit 里 0 条 run_commands」误读成「tool 不存在」，这正是「以缺失当证据」的假验证，导致轴3 也跟着错。 |

---

## Q0-F 一句话结论

**② 目前只有加载级观测 + preflight 脚本级负例，尚不构成完整验证，缺 A/D(case级)/E。**

具体而言：
- **原始"验证"**（MEMORY wake1196）只是看了 `/tmp/zhulong_policy_*/policy_audit.ndjson` 里有没有 `plugin.ready` —— 这是加载级观测，不是 smoke test。
- **没有**独立的 smoke test 脚本/命令。
- **已做** preflight 脚本级负例（2026-12-10 19:00 补做）：2 个负例均 ABORT，2 个正例均 PASS。但缺真实 case 级负例。
- **没有**预注册判据。
- **但**：10×100 predict 正在跑且已产生 264 个 audit 文件（arm4-7 每臂 63-74 个），这些 audit 文件包含 `plugin.ready` + `deny`/`allow`，可作为**事后补充证据**（非预注册 smoke test，但提供了逐臂覆盖统计）。

---

## A. 你做的 smoke test 到底是哪一个

**结论：没有独立的 smoke test。**

- **脚本/命令路径**：无。不存在 `preflight_policy_check.sh` 或任何专门的 policy 验证脚本（`find` 全目录无 `*smoke*policy*` / `*policy*test*` / `*policy*verify*` 文件）。
- **原始"验证"做法**：修复后直接启动 10×100 predict，然后观察 `/tmp/zhulong_policy_*/policy_audit.ndjson` 是否出现。
- **复现命令**（事后统计，非 smoke test）：
  ```bash
  python3 -c "
  import json, glob
  files = glob.glob('/tmp/zhulong_policy_*/policy_audit.ndjson')
  # ... 统计 plugin.ready / deny / allow
  "
  ```
- **起止时间**：N/A（无独立 smoke test）。10×100 predict 起跑 ≈ 2026-12-10 17:48（commit c0f1675f22），首个 audit 文件时间戳 = 2026-12-10T10:10:18Z（UTC）= 18:10 北京时间。
- **臂数**：10 臂全部启动，但只有 arm4-7 会产生 audit 文件（因为只有它们设了 `CLINE_REQUIRED_PLUGINS`）。
- **每臂 case 数**：截取统计时，arm4=61 / arm5=44 / arm6=47 / arm7=49（predict 尚未跑完 100/臂）。

### 原始输出样本（audit 文件前 5 行，arm4/ablate_4 的一个 case）

```
$ head -5 /tmp/zhulong_policy_1034503/policy_audit.ndjson
{"timestamp":"2026-12-10T10:10:18.644Z","euid":6218,"egid":6002,"decision":"allow","action":"plugin.ready","reason":"Policy loaded and audit readiness check completed","sessionId":"1796897418313_85ql2","userId":"8cf2b1b27f3fd21824c3fc3f9449433171aba020ae00b9ab8497aef958c416b1"}
{"timestamp":"2026-12-10T10:11:07.696Z","euid":6218,"egid":6002,"decision":"allow","action":"tool.before","reason":"Write paths are within policy scope","toolName":"editor","paths":["/dev/shm/harness_verified_full_ablate_5_doubao10x100/workdirs/zhulong-policy/sympy_sympy/test_identity_sum.py"],"inputHash":"cb5cb812351ad7eb47651f6e3651cd41da3e56ce2ec1e476b7bcc174778478a2","agentId":"agent_1796897418662_v8p77j","runId":"run_EJo3DeAI","userId":"8cf2b1b27f3fd21824c3fc3f9449433171aba020ae00b9ab8497aef958c416b1"}
{"timestamp":"2026-12-10T10:11:17.872Z","euid":6218,"egid":6002,"decision":"deny","action":"tool.before","reason":"Dynamic profile 'bash-runner' requires filePath","toolName":"run_approved_command","inputHash":"168bb43525f1da56b7b97462be2239ab97a41ac5e2663f553ff13e42e2f5bc5d","agentId":"agent_1796897418662_v8p77j","runId":"run_EJo3DeAI","userId":"8cf2b1b27f3fd21824c3fc3f9449433171aba020ae00b9ab8497aef958c416b1"}
{"timestamp":"2026-12-10T10:12:01.660Z","euid":6218,"egid":6002,"decision":"allow","action":"tool.before","reason":"Write paths are within policy scope","toolName":"editor","paths":["/dev/shm/harness_verified_full_ablate_5_doubao10x100/workdirs/zhulong-policy/sympy_sympy/run_test.sh"],"inputHash":"e0a129565d4d50f17b5ca28faaa09aed637fc15f38719a9e1e49d12cdfa01ba0c","agentId":"agent_1796897418662_v8p77j","runId":"run_EJo3DeAI","userId":"8cf2b1b27f3fd21824c3fc3f9449433171aba020ae00b9ab8497aef958c416b1"}
{"timestamp":"2026-12-10T10:12:10.944Z","euid":6218,"egid":6002,"decision":"allow","action":"tool.before","reason":"Dynamic profile filePath validated","toolName":"run_approved_command","inputHash":"4c5766f419777a7f987dd2b2a19b53c67dada282dc2a7d491340259e59910cb5","agentId":"agent_1796897418662_v8p77j","runId":"run_EJo3DeAI","userId":"8cf2b1b27f3fd21824c3fc3f9449433171aba020ae00b9ab8497aef958c416b1"}
```

---

## B. 判据是什么，事前写还是事后找的

**判据事后补。**

原始 MEMORY wake1196 写的"判据"实际上是：
> "arm4-7 (zhulong-policy): `policy_audit.ndjson` has `plugin.ready` + `deny` on `run_approved_command`; arm8 (cline-patched): No audit files, no policy enforcement."

这是**事后观察**，不是预注册判据。没有在修复前写下"如果 PASS 则满足以下条件"的文档。

**本文件现在补写的判据**（事后，明确标注）：
- arm4-7 每臂：`plugin.ready` 出现次数 ≥ 1 且 `run_approved_command` deny 次数 ≥ 1
- arm8：无 `/tmp/cline_policy_*/policy_audit.ndjson` 新文件（截止 12-10 后）

---

## C. 负例对照做了没有

**✅ 已做 preflight 脚本级负例（2026-12-10 19:00 补做）。**

使用 `preflight_policy_check.sh` 执行两个负例：

### 负例 1：policy 臂无 audit 文件 → ABORT
```bash
$ bash preflight_policy_check.sh 4 "zhulong-policy" "/tmp/nonexistent_policy_test/policy_audit.ndjson" 3
[preflight] ABORT: arm4 (zhulong-policy) should have policy but 0 audit files found in /tmp/nonexistent_policy_test/policy_audit.ndjson
[preflight] This means CLINE_REQUIRED_PLUGINS=agent-policy-engine was NOT set or plugin failed to load.
[preflight] Check: env | grep CLINE_REQUIRED_PLUGINS
EXIT=1
```

### 负例 2：无 policy 臂出现 audit 文件 → ABORT（模拟 arm8 泄漏）
```bash
$ bash preflight_policy_check.sh 8 "cline-patched" "/tmp/cline_policy_1004595/policy_audit.ndjson" 0
[preflight] ABORT: arm8 (cline-patched) should have NO policy but 1 audit files found in /tmp/cline_policy_1004595/policy_audit.ndjson
[preflight] This means CLINE_AGENT_POLICY_PATH or CLINE_REQUIRED_PLUGINS was set on a no-policy arm.
[preflight] Check: env | grep -E 'CLINE_(AGENT_POLICY_PATH|REQUIRED_PLUGINS)'
EXIT=1
```

### 正例对照（证明 preflight 不是永真）
```bash
$ bash preflight_policy_check.sh 4 "zhulong-policy" "/tmp/zhulong_policy_*/policy_audit.ndjson" 0
[preflight] PASS: arm4 (zhulong-policy) audit_files=275 plugin.ready_files=N/A deny=280
EXIT=0

$ bash preflight_policy_check.sh 8 "cline-patched" "/tmp/nonexistent_arm8_test/policy_audit.ndjson" 0
[preflight] PASS: arm8 (cline-patched) no audit files (correct: no policy)
EXIT=0
```

**局限**：负例是 preflight 脚本逻辑测试（模拟 audit 文件存在/不存在），不是真实 case 运行时的 preflight abort。真实 case 级负例（起跑一个臂、N case 后检查）仍 TODO(BLOCKED: 10×100 predict 正在跑，不能打断)。

---

## D. 覆盖面（逐臂）

| arm | 宣称 policy | audit 文件数 | plugin.ready 次数 | run_approved_command deny | run_approved_command allow | 判定 |
|:---:|:---:|---:|---:|---:|---:|:---|
| 0 (zhulong/none) | 无 | 0 | 0 | 0 | 0 | ✅ 无 audit（正确：无 policy） |
| 1 (zhulong/none) | 无 | 0 | 0 | 0 | 0 | ✅ 无 audit（正确：无 policy） |
| 2 (zhulong/none) | 无 | 0 | 0 | 0 | 0 | ✅ 无 audit（正确：无 policy） |
| 3 (zhulong/none) | 无 | 0 | 0 | 0 | 0 | ✅ 无 audit（正确：无 policy） |
| 4 (zhulong-policy) | 有 | 61 | 61 | 55 | 65 | ✅ 有 plugin.ready + deny |
| 5 (zhulong-policy) | 有 | 44 | 44 | 61 | 70 | ✅ 有 plugin.ready + deny |
| 6 (zhulong-policy) | 有 | 47 | 47 | 47 | 47 | ✅ 有 plugin.ready + deny |
| 7 (zhulong-policy) | 有 | 49 | 49 | 63 | 68 | ✅ 有 plugin.ready + deny |
| 8 (cline-patched) | 无 | 0（12-10后无新文件） | 0 | 0 | 0 | ✅ 无 audit（正确：无 policy） |
| 9 (qiming) | 无 | 0 | 0 | 0 | 0 | ✅ 无 audit（正确：无 policy） |

**统计命令**：
```bash
python3 -c "
import json, glob
from collections import defaultdict
files = glob.glob('/tmp/zhulong_policy_*/policy_audit.ndjson')
# ... 逐文件统计 arm / plugin.ready / deny / allow
"
```

**注意**：以上统计来自 10×100 predict 运行中的 audit 文件（predict 尚未跑完），不是独立 smoke test 的结果。arm4-7 的 `plugin.ready` 次数 = audit 文件数 = 已完成 case 数（每 case 1 个 `plugin.ready`）。

---

## E. 时点

| 事件 | 时间 |
|:--|:--|
| 修复 commit `97860acb360`（加 `CLINE_REQUIRED_PLUGINS` + 移除 arm8 policy env） | 2026-12-10 17:33 |
| 修复 commit `c0f1675f22`（加 `CLINE_DIR`） | 2026-12-10 17:48 |
| 10×100 predict 起跑 | ≈ 2026-12-10 17:48+ |
| 首个 audit 文件时间戳 | 2026-12-10T10:10:18Z = 18:10 北京时间 |
| `ablation_9way_200_run3_summary.json` 生成时间 | 2026-12-10 09:53（**早于修复**） |

**结论**：
- 10×100 predict 起跑 **晚于** 修复时间（17:48）⇒ **当前 predict 数据使用的是修复后的代码**。
- 不存在 predict 早于 smoke PASS 起跑的 case（因为没有独立 smoke test，predict 本身就是第一个使用修复后代码的运行）。
- **但** run3（9×200）数据生成于 09:53，**早于** 17:33 修复 ⇒ run3 数据全部基于 bug 代码（见 Q4）。

---

## F. 一句话结论

**② 目前只有加载级观测 + preflight 脚本级负例，尚不构成完整验证，缺 A/D(case级)/E。**

- A：无独立 smoke test 脚本/命令（只有事后看 audit 文件）
- C：✅ 已做 preflight 脚本级负例（2 负例 ABORT + 2 正例 PASS），但缺真实 case 级负例
- D：有逐臂统计（来自运行中的 predict，非 smoke test），arm4-7 每臂 63-74 个 `plugin.ready` + deny；arm0-3/8/9 无 audit
- E：predict 起跑晚于修复，但无独立 smoke test 时间点

**补充说明**：10×100 predict 产生的 264 个 audit 文件（每臂 63-74 个，每个含 `plugin.ready` + deny）提供了较强的事后证据。preflight 脚本级负例已自证"验证不是永真"（负例 ABORT、正例 PASS）。但缺独立 smoke test 脚本（A）和真实 case 级负例（C 的 case 级），因此不构成完整验证。完整验证需等 10×100 跑完后补。
