# r36 cimi 干预失效诊断报告（thermo_r36_cimi_bug_diag.md）

> **状态**：r36 干预臂 B 的 cimi_search/cimi_fetch 干预**实质失效**——agent 发起调用但 server 端从未成功执行。
> **结论**：r36 不得作为「cimi 联网检索增益」的有效 B 臂；r36 Pass@1 不应解读为「cimi 无增益」。
> **撰写**：2026-12-09 wake#2514（r36 mid-run 286/500 57%·独立复验 wake#2512 诊断）
> **影响线**：zhulong 体温计 r36/r37 ABA 消融（2026-12-08 用户令）

---

## 1. 背景

2026-12-08 用户令指定 r35/r36/r37 三轮 ABA 消融：

| 轮 | 配置 | 角色 |
|:--|:--|:--|
| r35 | doubao-pro / eda_flow only | A 基线（已收口 19.0%） |
| **r36** | **r35 + research_fastmcp（cimi_search + cimi_fetch）** | **B 干预臂：测联网检索增益** |
| r37 | r35（回滚，eda_flow only） | A' 验证基线漂移 |

r36 于 2026-12-08 22:25 第三次启动（PID 367727，前两次因缺 setsid / `--status` 相对路径 bug 失败，详见 wake#2507）。起跑前 canary 仅验「trace 出现 cimi_search tool call 发起」，**未验调用成功**——这是 bug 漏网的根因。

## 2. 现象（独立复验 · wake#2514）

扫描 `~/.cline/data/sessions/` 最新 300 个 `.messages.json`（按 mtime 降序，覆盖 r36 全程）：

| 指标 | 值 |
|:--|:--|
| 扫描 session 文件数 | 300 |
| 含 cimi_search 引用的 session | **25** |
| `cimi_search` validation error 出现次数 | **44** |
| 成功调用次数（非 error 结果） | **0** |
| cheat（cimi 返回 benchmark 内部内容） | **0** |

**逐条样本**（session `1796758321993_hnh6i`，message #23/#24）：

- agent tool_use：
  ```json
  {"type":"tool_use","name":"research__cimi_search","input":{"query":"EDA-Eval-DesignFlow-Mt0Period1tVerbatimXlsx-001 task prompt"}}
  ```
- server tool_result：
  ```
  Error executing tool cimi_search: 1 validation error for cimi_searchArguments
  query
    Field required [type=missing, input_value={'files': [{'path': '/dev/null'}]}, input_type=dict]
    For further information, visit https://errors.pydantic.dev/2.12/v/missing
  ```

**关键观察**：agent 发送的 input 是正确的 `{"query": "..."}`，但 server 收到的是 `{'files': [{'path': '/dev/null'}]}`——`query` 字段被替换/丢失，`files` 字段被凭空注入。

## 3. 根因

**cline 3.0.51 的 streamableHttp MCP client 在转发 tool_use input 时篡改了参数。**

证据链：
1. **agent 侧 input 正确**：trace 里 tool_use.input 恒为 `{"query":"..."}`（25 session 全部如此）。
2. **server 侧收到错误 payload**：error 里 `input_value={'files': [{'path': '/dev/null'}]}` 是 server 实际收到的——`query` 缺失，多出 `files:[{path:/dev/null}]`。
3. **server 本身正常**：直接 `curl` research server 的 `tools/call cimi_search {query:...}` 返回真实 web 检索结果（wake#2512 验证）；server log 12-08 03:26–04:16 有多个成功调用，但来自 opencode / 非 cline-eval 客户端，**非 r36**。
4. **server log 无对应 `>>> cimi_search:` 执行行**：pydantic 在入参校验阶段就拒绝，tool 函数体根本没执行。
5. **`files:[{path:/dev/null}]` 是 cline 的某个默认/占位 schema 注入**：与 research server 的 cimi_fetch（其签名为 `url`）或某个文件类工具的默认 input 混淆，疑似 cline streamableHttp client 的 input-schema 合并 bug。

**结论**：bug 在 cline 3.0.51 的 MCP streamableHttp client，不在 research server，不在 agent，不在 r36 配置。

## 4. canary 为何漏网

wake#2507 r36 起跑前 canary 判据：「trace 里出现 `cimi_search` tool call」。

该判据只验**调用发起**（tool_use 块存在），未验**调用成功**（tool_result 非 error）。由于 cline 正常发起 tool_use（input 正确），canary 通过，但所有调用在 server 端失败。**canary 过弱是 bug 漏网的直接原因。**

## 5. 反作弊核查

- cimi_search 全部 error，**0 条成功结果返回** ⇒ agent 没拿到任何 cimi 检索内容。
- 部分 query 字符串含 `case_id`（如 `"...-001 task prompt"`），但：① cimi 走公网搜索；② EDA-Flow-Bench 未公开发布；③ 调用全失败无内容返回。
- ⇒ **cheat = 0**，无泄漏。r36 的判分洁净性不受影响（题面/判分/check.py 全程未动，Lite-only audit 见 §6）。

## 6. r36 轮级状态（Lite-only 口径）

`_audit_clean.py --baseline 8bf43ed8a2 --head <收口 HEAD>` 待 r36 收口后复跑定终判。当前 mid-run 旁证（wake#2511）：

- **证据一**（live_eval_changes Lite-500 行）：48h 全表 0 新增 ✓
- **证据二**（Lite-500 check.py 总 sha256）：baseline == HEAD，499 不变 / 0 变 / 1 缺 ✓（判分代码字节级零变化）
- **证据三**（git log 触及 Lite-500 case 目录）：14 commit 中 6 个 touch 了 Lite-500 case JSON，但**全 prompt-only**（diff 只动 `prompt` key，加【任务溯源】trace 锚点 / audit_note，`test`/`check.py`/`assets` 未动）；checkpy_touch_commits=0

**严格判据**（case 目录 commit=0）→ borderline MIXED；**判分实质**（check.py 字节同）→ unchanged。终判待收口复跑。无论 CLEAN/MIXED，**与「cimi 干预有效性」是两个独立维度**——cimi 失效是 B 臂本身的干预机制失效，不取决于轮级状态。

## 7. 影响与处置

### 7.1 r36 定性
- r36 = baseline（doubao-pro + eda_flow）+ **broken research tool**。
- r36 的 Pass@1 实测值反映的是「baseline + 一个永远 error 的额外工具」——agent 每次尝试 cimi 都拿到 error 然后继续 baseline 路径，**约等于 baseline + 少量 wasted tool calls**。
- **不得**解读为「cimi 联网检索无增益」——干预变量根本没生效。

### 7.2 ABA 设计的影响
- **B 臂失效** ⇒ ABA 的 B 点无效。
- **A'（r37）仍有效**：r37 回滚 MCP = eda_flow only，不受 cline streamableHttp bug 影响，可作 baseline 重测。
- r35（A）与 r37（A'）的对比仍可验证 baseline 漂移，但 **r36 不能进入 r35/r37 的配对检验**（B 臂无效，配对无意义）。

### 7.3 当前处置（wake#2512/2513 已定，本轮确认）
- 🚫 **不 kill r36**：尊重 loop 自治，已 57%，CLEAN/MIXED 与干预有效性是两维度；mid-run 改 config 会让 r36 更混乱。
- 🚫 **不 mid-run 改 MCP config**。
- ✅ **let r36 跑完**，标「B 臂干预失效（broken cimi · cline 3.0.51 streamableHttp bug）」。
- ✅ **let r37 正常起**（回滚 `.bak.pre_r36`，eda_flow only，不受 bug 影响）。
- ✅ **r37 收口后**再修 cimi 并重跑干预臂（新编号，不复用 r36）。

### 7.4 r37 起前步骤（备忘）
```bash
cp ~/.cline/data/settings/cline_mcp_settings.json.bak.pre_r36 ~/.cline/data/settings/cline_mcp_settings.json
# 核验 research server 已移除（mcpServers 无 research，或 disabled=true）
# canary 两证：curl /v1/models 200 + 单 case verdict 非 no-output
cd /nasdata/app.e0031982/code/EDA-Flow-Bench
bash eval/run_batch.sh --model doubao-seed-2.0-pro-cloud --workers 4 --thinking low --timeout 2400 \
  --status /nasdata/app.e0031982/code/EDA-Flow-Bench/eval/status_thermo_r37.jsonl
# ⚠️ --status 必须绝对路径（吸取 r36 三次启动 bug）
```

## 8. fix 候选（r37 收口后施，不在本轮做）

| # | 方案 | 评估 |
|:--|:--|:--|
| 1 | research server transport `streamableHttp` → `stdio` | 测是否绕过 cline streamableHttp client bug。**优先试**——stdio 走另一条 client 通路。 |
| 2 | server 侧 wrapper 兼容 `files` 形参 | 难恢复 `query`（被整个替换），不可行。 |
| 3 | 升级 cline 版本 | 若 3.0.51 已修 upstream 则直接升；需验证不破坏 eda_flow 通路。 |
| 4 | canary 加强 | **必做**：起干预臂前 canary 必须验 `cimi_search` 返回**非 error 的真实结果**（不是只验 tool_use 发起）。 |
| 5 | 换 MCP client 通路 | 若 cline streamableHttp 持续坏，改用 opencode 跑干预臂（opencode 已验证能成功调 cimi）。但这会改变 harness，需用户令。 |

## 9. 环境快照（2026-12-09 03:50）

- r36 batch：PID 367727 活（etime ~5:25）·4 worker 活·log mtime 03:48 活跃·~68s/it·ETA ~08:00
- model=doubao-seed-2.0-pro-cloud·workers=4·thinking low·timeout 2400·roster sha=11a4e1d14f51（锁定）
- start_commit=8bf43ed8a2·HEAD=d053437ee（designflow 持续推送·start_commit 仍 ancestor✓）
- MCP=eda_flow+research（disabled=false·autoApprove=[cimi_search,cimi_fetch]·url=http://127.0.0.1:8092/mcp）
- research server：PID 167944 :8092 活（server 本身正常，bug 在 cline client）
- hub：PID 20041 :25494 活·eda_flow :18891 活
- /home 100% 3.0G avail（<5G 记 infra·保持循环不干预·别线 designflow shard B 在跑）
- /nasdata 32% 健康
- 0 FUSE / 0 额度耗尽 / 0 熔断

## 10. 一句话结论

r36 的 cimi 联网检索干预因 cline 3.0.51 streamableHttp MCP client 篡改 tool input（`{query}` → `{files:[{path:/dev/null}]}`）而**全数失败**（44 error / 0 success / 0 cheat），canary 过弱致漏网；r36 不得作有效 B 臂，let r36 跑完→r37 回滚 baseline 起→r37 收口后再修 cimi（优先试 stdio transport）并重跑干预臂。
