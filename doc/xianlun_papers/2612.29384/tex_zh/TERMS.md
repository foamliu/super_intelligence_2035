# 术语表（2612.29384 Self-Induced Livelock in LLM Agent Harnesses）

| 英文 | 中文 |
|:--|:--|
| harness | 工具框架（harness） |
| compaction | 压缩（compaction） |
| trigger | 触发阈值（trigger） |
| tail | 尾部（tail） |
| floor | 底内容（floor） |
| working set | 工作集 |
| livelock | 活锁 |
| self-induced | 自致（self-induced） |
| cooperative model | 协作模型 |
| scripted model | 脚本模型 |
| guard | 护栏（guard） |
| governor | 调速器（governor） |
| epoch | 轮次（epoch） |
| onset | 起始阈值（onset） |
| ledger | 账本 |
| joint load | 联合负载 |
| frontier amnesia | 前沿遗忘 |
| re-injection | 重注入 |
| re-injection hooks | 重注入钩子 |
| continuation nudge | 续行提醒（continuation nudge） |
| recovery | 恢复 |
| stop hook | 停止钩子 |
| circuit breaker | 断路器 |
| reserve | 预留（reserve） |
| context window | 上下文窗口 |
| summariser | 摘要器 |
| summary | 摘要 |
| issue | 议题（issue） |
| coding agent | 编码智能体 |
| agent | 智能体 |
| tool call | 工具调用 |
| step | 步骤 |
| subgoal | 子目标 |
| progress | 进展 |
| trace | 轨迹 |
| proof sketch | 证明梗概 |
| liveness | 活性 |
| metastability | 亚稳态 |
| reset graph | 重置图 |
| token | token |
| root cause | 根因 |
| fault | 故障 |
| rollout | 发布 / 推广（视上下文） |
| guard misfire | 护栏误触发 |
| repeated identical calls | 重复相同调用 |
| retry | 重试 |
| resume | 恢复会话 |
| stop | 停止 |
| soft stop / hard stop | 软停止 / 硬停止 |
| feasibility | 可行性 |
| noise | 噪声 |
| noise floor | 噪声底 |
| prompt | 提示词 |
| policy | 策略 |
| message | 消息 |
| request | 请求 |
| calibration | 校准 |
| prospective test | 前瞻测试 |
| held-out | 留出 |
| budget | 预算 |
| cap | 上限 |
| counter | 计数器 |
| invariant | 不变量 |
| lemma / theorem / proposition / corollary | 引理 / 定理 / 命题 / 推论 |
| proof | 证明 |
| appendix | 附录 |

## 翻译硬约束（必须逐条遵守）
1. 只翻译自然语言（正文、`\section`/`\subsection`/`\paragraph` 标题、`\caption{}` 文字、表头文字、`\Description{}` 文字、注释性文字）；所有 LaTeX 命令、环境名、宏名、`\label{}`/`\ref{}`/`\cite{}`/`\input{}`/`\includegraphics{}` 的键与路径、数学公式、表格单元格里的数字/符号/代码/命令、URL、arXiv 编号、仓库名、工具名（pi / Hermes / opencode / Codex CLI / OpenClaw / OpenHands / GPT-5-mini 等）**逐字保留**。
2. 不要增删任何一行 LaTeX 结构；保持命令、参数、括号配对与原文一一对应。不要改 tabular 列定义、不要改 `&` / `\\` / `\toprule` 等表格结构。
3. 作者名、机构名、模型名、产品名保留英文原名。
4. 中文用全角标点；数字、百分比、单位、`Pass@1` 等原样保留；中英文之间不要手工加空格（交给 xeCJK）。
5. `\emph{...}`、`\textbf{...}` 等内部文字翻译但仍保留该命令包装。
6. 输出必须是**完整**的译文文件（包含输入文件全部内容），不是摘录或总结。
7. 不要修改除目标输出文件以外的任何文件。
