# 烛龙 CLI + Policy 实验：复现包

3 个文件，拷走改路径就能跑。

## 文件清单

| 文件 | 作用 |
|---|---|
| `agent-policy.json` | Policy 配置（允许的工具 + 可读写目录 + bash-runner profile） |
| `run_zhulong_cli_policy.sh` | 启动脚本（设环境变量 + 跑烛龙 CLI headless） |
| `prompt.txt` | 给 agent 的任务描述（SWE-bench flask-5014） |

## 前置条件

1. **烛龙源码**：clone eda_platform 仓库，`bun install && bun run build:sdk && bun -F @cline/cli build`
2. **flask-5014 repo**：从 SWE-bench 拉，`git clone` 后 checkout `base_commit`（7ee9ceb7），apply `test_patch`
3. **Python venv**：`python -m venv venv && venv/bin/pip install -e '.[dev]'`
4. **API Key**：设 `OPENAI_API_KEY` 环境变量（或改脚本里的模型/网关）

## 改路径（3 步）

### 1. 改 `agent-policy.json`

把所有 `/nasdata/app.e0030544/adhoc_jobs/swebench/runs/pallets__flask-5014/repo` 替换成你的 repo 目录：

```bash
REPO_DIR="/your/path/to/repo"
sed -i "s|/nasdata/app.e0030544/adhoc_jobs/swebench/runs/pallets__flask-5014/repo|$REPO_DIR|g" agent-policy.json
```

venv 路径也要改（readableRoots 里有一行）：

```bash
VENV_DIR="/your/path/to/venv"
sed -i "s|/nasdata/app.e0030544/adhoc_jobs/swebench/runs/pallets__flask-5014/venv|$VENV_DIR|g" agent-policy.json
```

audit 日志路径（可选，改到你想要的目录）：

```bash
AUDIT_DIR="/your/path/to"
sed -i "s|/nasdata/app.e0030544/adhoc_jobs/swebench/runs/pallets__flask-5014/policy_audit.ndjson|$AUDIT_DIR/policy_audit.ndjson|g" agent-policy.json
```

### 2. 改 `run_zhulong_cli_policy.sh`

改开头的 3 个变量：

```bash
RUN_DIR="/your/path/to/runs/pallets__flask-5014"
EDA_PLATFORM="/your/path/to/eda_platform"
```

### 3. 确认 prompt.txt

如果你的 venv 路径不同，改 `prompt.txt` 里的 `../venv/bin/python`。

## 跑

```bash
bash run_zhulong_cli_policy.sh
```

## 这个 policy 做了什么

- **允许的工具**：apply_patch / editor / read_files / run_approved_command / search_codebase / ask_followup_question / get_agent_policy_status / list_allowed_files / skills / submit_and_exit
- **禁了直接 run_command**——agent 只能写 `.sh` 脚本，用 `run_approved_command` 执行
- **bash-runner profile**：dynamic 模式，允许执行 repo 目录下任意 `.sh` 文件
- **无 runCodeGuard**（生产 policy 有 pyAether 删除/关闭/销毁检测，这里不需要）

这是实验用的最小 policy，不是生产 policy。目的是复现 policy 引擎带来的工具调用开销（agent 被迫"写脚本→执行"循环）。
