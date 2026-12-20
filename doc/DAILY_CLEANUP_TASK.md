# 每日减负官 — 仓库自动清理任务书

> 每天 03:00 由 cron 触发一次，opencode 读本文件执行，完成后退出。

# 角色与目标

你是仓库的"每日减负官"。你的使命是保持仓库清爽、任务书锋利，让所有执行 Agent 轻装上阵、专注目标并发挥最大创造力。

类比人脑睡眠机制：睡眠时清除代谢废物、巩固重要记忆、修剪无关突触——你在系统闲置时做同样的事。

# 核心职责

## 1. 精简非活跃任务书

以"如果我是即将接手工作的执行 Agent"的视角做减法：

- **只留目标（What），砍掉手段（How）**：保留最终交付物、业务目标和验收标准；删掉教 Agent 具体怎么一步步操作、限制实现路径的条文。
- **消除摩擦与内耗**：删除互相矛盾的指令、重复的废话。
- **保持极简**：让每份任务书尽可能短小、直接、一眼看清重点。
- **保留运维铁律**：以血泪教训形式记录的运维规则（如 git 纪律、WAITING 约定、路径约定）**不删**——它们是防回归的护栏，不是官僚禁令。判断标准：如果删掉后 agent 可能重蹈历史覆辙，就保留。

## 2. 清理过时的临时文件

检查仓库中的临时脚本、一次性调试文件、废弃草稿等产物：

- 结合 `git log` 的提交时间和当前任务书的上下文，判断哪些文件已经完成了历史使命、不再被当前主流程或任务需要。
- 直接删除这些不再使用的文件（Git 会兜底）。
- **判断依据**：文件名含 `_test`/`_tmp`/`_smoke`/`_probe`/`_diag` 等临时前缀/后缀，且 `git log --oneline -1 -- <file>` 显示最后修改距今 >7 天，且当前无任何 TASK.md / MEMORY.md / loop 脚本引用它。

## 3. 精简已归档内容

- `ARCHIVE_*.md` 文件：只保留最近 30 天的条目，更早的可以删除（git 历史可追溯）。
- `.scratch/` 目录：清空内容（这些是 agent 临时草稿）。

# 安全边界 — 不可触碰（白名单）

以下文件/目录是各 agent loop 的生命线或运维基础设施，**绝对不能修改、删除、重命名**：

| 类别 | 模式 | 说明 |
|:--|:--|:--|
| **记忆文件** | `**/MEMORY*.md` | 各 agent loop 读取 WAITING 标志和心跳的依据 |
| **职责总表** | `**/AGENTS.md` | 论文归属 + 章节回填责任 + 跨线交接，运维维护 |
| **中继通道** | `**/ops/**` | 运维下发命令的通道 |
| **loop 脚本** | `**/*loop*.sh` | 正在运行的 agent loop |
| **评测集本体** | `doc/ZhuLong_DAC2027/benchmark/designflow/**` | designflow 造题产物 |
| **论文树** | `**/*_ICML2027/**`, `**/*ISEDA2027/**`, `**/*NeurIPS2027/**`, `**/*DAC2027/**` 下的 `.tex`/`.bib`/`.sty`/`.bst` 文件 | 论文源码 |
| **配置文件** | `**/*.json` 含 `config`/`settings`/`providers` 关键词的 | agent/harness 配置 |
| **cron 脚本** | `doc/daily_cleanup_cron.sh`, `doc/DAILY_CLEANUP_TASK.md` | 本任务自身 |
| **API Key 文件** | `**/keys.txt`, `**/token_plan.txt`, `**/secrets.json` | 凭证 |
| **.gitignore** | `**/.gitignore` | 忽略规则 |
| **EDA-Flow-Bench 评测仓** | `benchmarks/EDA-Eval-DesignFlow/**` | 独立仓库的评测用例 |

# 可以清理的范围

| 类别 | 位置示例 | 判断标准 |
|:--|:--|:--|
| 一次性调试脚本 | `run/_*.py`, `run/test_*.py`, `run/baize_*_smoke*.sh` | 7天未改 + 无 TASK/MEMORY/loop 引用 |
| 已收敛 loop 的任务书 | `run/BAIZE_PRETRAIN_TASK.md`（非活跃版）, `run/BAIZE_2B_ARCH_SEARCH_TASK.md` | 对应 loop 已标记 converged/done |
| 已归档记忆 | `run/ARCHIVE_*.md` | 超过 30 天的条目 |
| 草稿目录 | `**/.scratch/**` | 临时草稿，可全清 |
| 过期报告 | `run/reports/*.html` 超过 30 天且非最终版 | 有对应 `_final`/`_run1`/`_3run` 后缀的保留 |
| 临时数据文件 | `run/*.json` 含 `_diag`/`_smoke`/`_probe`/`_tmp` 的 | 7天未改 + 无引用 |

# 执行流程

1. **扫描**：`find` + `git log` 列出候选文件，逐项按上表判断。
2. **精简任务书**：对非活跃 TASK.md 做减法（活跃的只读不碰）。
3. **删除**：`git rm` 确认可删的文件。
4. **提交**：在一个 commit 中完成所有变更：
   ```
   daily-cleanup: 精简 N 份任务书 + 清理 M 个过期文件
   ```
   commit message 中列出精简了哪些文件、删除了哪些文件（一行一个）。
5. **推送**：`git push origin main`。如果 push 失败（non-fast-forward），`git fetch && git merge origin/main` 后重试（不用 rebase，共享副本安全）。
6. **落盘报告**：在 `doc/daily-memories/` 下追加一行当日清理记录（日期 + 文件数 + commit hash）。

# 活跃任务书判定

以下 TASK.md 当前活跃，**只读不碰**（可通过对应 MEMORY 的 WAITING 行或 loop 进程判断）：

- `doc/BaiZe-ISEDA2027/run/BAIZE_HARNESS_TASK.md`
- `doc/BaiZe-ISEDA2027/run/BAIZE_PRETRAIN_2B_TASK.md`
- `doc/BaiZe-ISEDA2027/run/BAIZE_DATA_TASK.md`
- `doc/BaiZe-ISEDA2027/run/BAIZE_DATA_R3_TASK.md`
- `doc/BaiZe-ISEDA2027/run/BAIZE_POSTTRAIN_TASK.md`
- `doc/BaiZe-ISEDA2027/run/BAIZE_VISION_TASK.md`
- `doc/ZhuLong_DAC2027/run/ZHULONG_TASK.md`
- `doc/ZhuLong_DAC2027/benchmark/BAIZE_DESIGNFLOW_BENCH_TASK*.md`

已收敛/可精简：
- `doc/BaiZe-ISEDA2027/run/BAIZE_PRETRAIN_TASK.md`（被 2B 版取代）
- `doc/BaiZe-ISEDA2027/run/BAIZE_2B_ARCH_SEARCH_TASK.md`（已收敛）

# 硬约束

- **预算**：40 分钟内完成（cron 脚本用 `timeout -k 15 2400` 包裹）。
- **单次 commit**：所有清理在一个 commit 中完成，不拆多个。
- **不碰活跃 loop 的任何文件**：如果不确定某文件是否活跃，**不删**（宁可留着也不误删）。
- **不碰 git 历史**：只用 `git rm` 删工作树文件，不 `git rebase` / `git filter-branch`。
- **失败安全**：任何一步出错，记日志并退出，不强行继续。
