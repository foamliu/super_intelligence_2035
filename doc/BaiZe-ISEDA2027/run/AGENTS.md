# AGENTS.md — BaiZe agent / loop 运行细则（精简版）

> 只放「正常运行必需」：谁在跑、在哪、怎么起、几条必踩的坑。历史细节（relay 考古 / 旧 RUN_ID / .nfs 故事 / 修法长文）见 `run/ARCHIVE_OPERATOR_AGENTS_RUN.md`。
> 最后更新：2026-12-06。

## 1. 活跃 agent（5 个）

| Agent | 机器 | loop 脚本 | 任务书 | 记忆 | 状态 |
|:--|:--|:--|:--|:--|:--|
| **pretrain** | `10.239.2.12`（rank-0；worker 跨 `.12`+`.29` 16 卡） | `baize_pretrain_loop.sh` | `BAIZE_PRETRAIN_2B_TASK.md` | `MEMORY_PRETRAIN_2B.md` | ✅ 运行中 |
| **harness** | `10.239.2.29` | `baize_harness_loop.sh` | `BAIZE_HARNESS_TASK.md` | `MEMORY_HARNESS.md` | ✅ 运行中 |
| **vision** | `10.252.32.17`（GPU 6-7） | `baize_vision_loop.sh` | `BAIZE_VISION_TASK.md` | `MEMORY_VISION.md` | ✅ 运行中 |
| **data** | `10.239.2.12` | `baize_data_loop.sh` | `BAIZE_DATA_TASK.md` | `MEMORY_DATA.md` | ✅ 运行中 |
| **posttrain** | `10.252.32.17`（GPU 4-5） | `baize_posttrain_loop.sh` | `BAIZE_POSTTRAIN_TASK.md` | `MEMORY_POSTTRAIN.md` | ✅ 运行中 |

- `.17` GPU0-3 = sglang（非本线，不碰）；GPU4-5 posttrain；GPU6-7 vision。
- pretrain rank-0 = `.12`（2026-12-06 用户令）；`.29` 作 worker。重 I/O 避开 `.12`/`.29` 的 pretrain。

## 2. 怎么起 loop（必带登录 shell + PATH + 代理）

🚫 非登录 shell（`ssh` 非交互 / `bash -c`）重启 ⇒ `PATH` 没 cline、没 https_proxy ⇒ **静默空转 `env: 'cline': No such file`**。正确：

```bash
setsid bash -lc "exec bash <...>/baize_<线>_loop.sh" > /tmp/baize_<线>_loop.log 2>&1 < /dev/null &
```
起后必查：`command -v cline` 有输出；`ps` 见新 PID；`tail` 日志有 `invoking cline` 且**无** `No such file`。

## 3. git 同步（共享 NFS 工作副本，血泪条款）

- 各机是**同一份 NFS 副本** `/nas_train/app.e0031982/code/super_intelligence_2035`；一个 pull 其余立见。
- 陌生未提交改动 = **别线在途文件** ⇒ 🚫 不 `clean` / `stash` / `reset`。
- 提交一律 `git add -- <明确路径>`，🚫 `git add -A`（会卷进别线文件/.nfs 垃圾）。
- **push 被拒（non-fast-forward）**：`git fetch` → **`git merge origin/main`（不 rebase）** → push。共享副本上 rebase 易卡死（曾卡 12h）。
- **防覆盖（2026-12-08 事故）**：每轮唤醒**先 `git fetch` + `git pull`（或 `git checkout origin/main -- doc/<本线>/run/`）再读写任务书 / MEMORY**；否则 auto-commit 会用**陈旧工作副本**把别人刚推进去的用户令整段覆盖回滚（实例：posttrain auto-commit `5006b723c9` 把 12-08 19:4x 用户令任务书块 40 行回滚）。
- auto-commit 前必查：`git log --oneline -3 -- doc/<本线>/run/` 是否含自己未见过的提交；有 ⇒ 先合并再提交，🚫 用旧字节覆盖。
- **auto-commit 必须是「先合并再提交」**（2026-12-08 用户令）：参考 designflow `designflow_bench_loop_shard.sh` 的 `git_sync_one`——fetch → behind 则 `pull --rebase --autostash` → 只 `git add -- <本线白名单>` → commit → push。worktree 隔离版（posttrain / vision helper）也必须**三方合并**（本地 diff + `git apply -3` 到 origin/main），🚫 把共享 WT 文件原样拷进 worktree（会静默回滚远端同文件）。
- **改 loop 脚本后必须重启该线 loop**（`pkill -f <脚本>` → `setsid bash -lc "exec bash <脚本>" ... &`）：bash 按需读脚本，改运行中的脚本可能半途读新字节出错；不重启则不生效。

## 4. ops 中继（`.29`/`.12`/`.17` 各一个 relay）

- 投递 = 编辑 `run/ops/inbox.md`；**relay 只执行第一个 ```bash 块** ⇒ 下发新命令**把新块放最前**，旧块降级为 ```text，否则永不执行。
- 结果写 `run/ops/outbox.md`。agent 只读，🚫 手改 inbox/outbox 结构。
- ⚠️ 判断 relay 是否"重复副本"：看 `ppid`（真 relay `ppid=1`；被它派出的子进程 ppid 指向它）。清理只删真副本、保留 etimes 最大者，🚫 别两个都杀（断通讯）。

## 5. 凭证

- API Key / providers.json **不入库、不写进任务书/MEMORY/报告/日志**。仓库须 private。此处不再记录任何 Key 位置（走密码库）。
