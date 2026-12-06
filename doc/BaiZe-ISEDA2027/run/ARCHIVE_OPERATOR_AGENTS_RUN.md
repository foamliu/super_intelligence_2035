# ARCHIVE_OPERATOR_AGENTS_RUN.md — BaiZe run/AGENTS.md 精简前全文快照（2026-12-06 Cline 精简·原文不改）

---

# AGENTS.md — BaiZe 自动化 agent / loop 状态总表

> **用途**：`run/` 下有多个 `*_loop.sh` 与多个 `MEMORY*.md`，但**真正活跃的 agent 只有 5 个**。
> 本文件是**唯一权威**的"谁在跑"清单，避免数错。
>
> 最后更新：2026-12-05（pretrain 迁至 `.12`）

> 🔑 **应急 API Key**：`doc/token_plan.txt` 是运维个人 API Key 的应急备份，额度耗尽或鉴权故障时可从中取用。⚠️ 仓库须保持 private；不得把 Key 复制进任务书/MEMORY/代码。

---

## 1. 活跃 agent（**5 个**）

| Agent | 机器 | loop 脚本 | 任务书 | 状态文件 | 日志目录 | 跑什么 | 状态 |
|:---|:--|:---|:---|:---|:---|:---|:---|
| **pretrain** | `10.239.2.12` | `baize_pretrain_loop.sh` | `BAIZE_PRETRAIN_2B_TASK.md` | `MEMORY_PRETRAIN_2B.md` | `daily-memories/` | 预训练 R2 P-1~P-8（**torchrun master 在 `.12`，worker 跨 `.12`+`.29` 双机 16 卡**） | ✅ 运行中 |
| **harness** | `10.239.2.29` | `baize_harness_loop.sh` | `BAIZE_HARNESS_TASK.md` | `MEMORY_HARNESS.md` | `daily-memories-harness/` | **H-A** SWE-bench 横评 · **H-B** harness 源码分析（从 cline 起） | ⬜ 待 ops 启动 |
| **vision** | `10.252.32.17` | `baize_vision_loop.sh` | `BAIZE_VISION_TASK.md` | `MEMORY_VISION.md` | `daily-memories-vision/` | 视觉编码器 R2~R8（已收敛，待运维处置）+ **R9** 波形 RL（**2026-11-13 由 `.12` 迁至 `.17`**，空卡） | ⏹ 待启动 |
| **data** | `10.239.2.12` | `baize_data_loop.sh` | `BAIZE_DATA_TASK.md` | `MEMORY_DATA.md` | `daily-memories-data/` | 数据准备 phase0~phase6 + R2/R3 调研 | ✅ 运行中 |
| **posttrain** 🆕 | `10.252.32.17` | `baize_posttrain_loop.sh` | `BAIZE_POSTTRAIN_TASK.md` | `MEMORY_POSTTRAIN.md` | `daily-memories-posttrain/` | Stage(ii) 领域退火/SFT/RLVR-GRPO + EDA-Eval 评测；**当前零 GPU 预研**（P0 诊断 D1–D6 / P1 数据盘点 / P2 方案书 / P3 脚本骨架），正式训练等 pretrain ckpt（ETA≈2026-12-25） | ⬜ 待 ops 启动 |

> **GPU 分配（2026-11-19 用户令）**：`.17` 的 8×A40 分配如下：
> - GPU 0-3：sglang TP4（现有服务，非 BaiZe 线）
> - **GPU 4-5：posttrain**（vLLM 推理服务 + 后续训练）
> - **GPU 6-7：vision**（VQA 服务 + 波形 RL 训练迁回 GPU）
>
> 🆕 **posttrain 线（2026-11-06 新建）**：与其它线**互不干扰** ——
> 正式训练待 pretrain 收敛 ckpt（ETA≈2026-12-25）。当前 GPU 4-5 用于 vLLM 推理服务。
> 重 I/O 仍要避让 `10.239.2.12` / `10.239.2.29` 上的 pretrain 训练（双机 16 卡）。

## 2. 已收敛（**2 个，不应再跑**）

| 轮次 | loop 脚本 | 任务书 | 状态文件 | 终态 |
|:---|:---|:---|:---|:---|
| 1B 架构与超参搜索 | `baize_search_loop.sh` | `BAIZE_PRETRAIN_TASK.md` | `MEMORY.md` | `PHASE=step3_done` |
| 2B 架构搜索 | `baize_2b_search_loop.sh` | `BAIZE_2B_ARCH_SEARCH_TASK.md` | `MEMORY_2B.md` | `PHASE=converged` |

> ⚠️ 这两个 loop 的脚本**是 `while true`**，任务收敛后若没 kill 干净会**一直空转烧 token**。
> 到机器上先确认：`pgrep -af 'baize_.*_loop.sh'` —— 预期只应看到 vision / pretrain / data / harness / posttrain 五个。
> 若还有旧的两个：`pkill -f baize_search_loop.sh` 和 `pkill -f baize_2b_search_loop.sh`。

## 3. 已知的脚本级缺陷（**重启 loop 时顺手修**）

| 脚本 | 缺陷 | 影响 | 状态 / 修法 |
|:---|:---|:---|:---|
| `baize_pretrain_loop.sh` | ① `git_push_if_needed` 只 push 不 pull ② WAITING 正则 `WAITING:[* ]*1` **会误匹配正文散文**（`MEMORY_PRETRAIN_2B.md` 里就有一句 `WAITING: **1**` 被命中） | 远端前进后 push 永久失败；睡眠时长由散文决定 | ✅ **已在仓库修好**（2026-10-01）：改为 `fetch + pull --rebase --autostash`、正则收紧为 `^WAITING:[[:space:]]*1`、兜底提交只 add 本任务文件。`git pull` 后直接启动即可 |
| `baize_vision_loop.sh` | ① 同上 ② WAITING 正则 `^[- ]*WAITING: *1` 偏宽 | 远端前进后 push 永久失败 | 🚫 **暂不修**：它**正在运行**，bash 增量读取脚本，改运行中的脚本有风险。**待停止时再照抄 `baize_pretrain_loop.sh` 的新版** |
| `baize_search_loop.sh` / `baize_2b_search_loop.sh` | 固定间隔、无 git 同步、无 WAITING | 已收敛，无实际影响 | 建议直接停掉（进程疑似已被清理） |

> `baize_data_loop.sh` 是**新建的**，上面三处坑已从设计上避开，可直接作为模板。

### (3) 🧹 `.nfs*` 垃圾（**2026-10-06 用户指出 → 已清理 37 个**）

> **现象**：`doc/BaiZe-ISEDA2027/run/` 与 `doc/ZhuLong_DAC2027/run/` 里存在 **37 个 `.nfs0000000b…` 文件（合计 917KB）**且**已被 git 跟踪**。
> **成因**：NFS 上**「文件被删除、但仍被某进程占用」**时，服务器会把它改名为 `.nfs<hex>`（silly-rename）保留 —— 这类文件被某次的 `git add -A` / 自动提交**卷进了仓库**。
> **处置**：① 37 个已 `git rm --cached` + 删盘；② **根 `.gitignore` 已加 `.nfs*` / `*.nfs*`**（连带 `*.swp`/`*.orig`/`*.rej`/`*.tmp`/`*.bak`/`Thumbs.db` 等）。
> **纪律（新增）**：**各线提交一律用 `git add -- <明确路径>`**，🚫 **不要 `git add -A`**（它会把 `.nfs*`、别线在途文件一并卷进来）；提交前可 `git check-ignore -v <file>` 自查。

### (4) 🔴 **loop 重启必须带「正确 PATH」**（2026-10-06 血泪 · 两个项目各中一次）

> **症状**：loop 进程活着、`git` 正常、任务书在位，**但日志每轮是 `env: 'cline': No such file or directory`** ⇒ **静默空转数小时**（ZhuLong 白停 ~5h、personal-watch 停 ~5h），**极难察觉**。
> **成因**：用**非登录 shell**（如 `ssh` 非交互、或 `bash -c`）重启 loop ⇒ `PATH` 里**没有 cline**，也**没有 `~/.bashrc` 的 `https_proxy`**。
> **正确做法（三种任选）**：
> ```bash
> # ① 登录 shell（最稳）
> setsid bash -lc "exec bash <...>/baize_<线>_loop.sh" > /tmp/baize_<线>_loop.log 2>&1 < /dev/null &
> # ② 显式注入（.29/.12）：cline 在 ~/.bun/bin
> export PATH="$HOME/.bun/bin:$PATH"; export https_proxy=http://172.19.92.25:13128 https_proxy=...
> # ③ 先 `bash -ic 'command -v cline'` 问出真实路径，再 `export PATH="$(dirname <path>):$PATH"`
> ```
> ✅ **重启后必查**：`command -v cline` 有输出；`ps` 见新 PID；`tail` 日志出现 `invoking cline ...` 且**无** `No such file`。

## 3.5 ⚠️ 已知的运维级问题（**会复发，需周期性检查**）

### (1) `ops_relay` 的「多个副本」—— ⚠️ **2026-10-03 更正：多半是「子进程」，不是副本**

> **三台机各跑一个 `ops_relay_v2.sh`**：`.29`（TAG=29）、`.12`（TAG=12）、`.17`（TAG=17，显式设置因 hostname 冲突）。
> 投递语法与启动方式见 `ops/README.md` §9。

> **2026-10-03 实测（RUN_ID 8，`.29`）**：`ps -eo pid=,ppid=,etimes=,args=` 看到 2 行，但
> ```
> 2489749       1  155150 bash ops_relay.sh   ← ppid=1（真守护进程）
> 3521816 2489749       0 bash ops_relay.sh   ← **ppid=2489749、etimes≈0 → 它刚派出的子进程**
> ```
> → **`2489749` 是唯一真 relay**；另一行是**它执行命令块时 fork 出来的子 shell**（所以 etimes≈0、每次执行都换 PID —— 这正好解释了旧证据里"另一个 PID 会变、`2489749` 不变"）。
> ✅ **结论：此前记的「会跑出多个副本、需人工清理」很可能是一次误判**（把子进程当成了副本）。
> （当时的清理**没有造成损害**——保留的正是 etimes 最大的真 relay。）

**✅ 正确判别（先看 `ppid`，再看 etimes）**：

```bash
ps -eo pid=,ppid=,etimes=,args= | grep 'ops_relay\.sh' | grep -v grep
# 真 relay：ppid=1（或不指向另一个 relay）
# 子进程 ：ppid = <另一个 relay 的 pid>，且 etimes 很小
```

- **只有当两个 `bash ops_relay.sh` 的 `ppid` 都不指向对方**时，才是**真副本**（才需要清理）。
- 清理时**仍保留 `etimes` 最大者**（PID 会回绕，数字小 ≠ 启动早）：
  ```bash
  ps -eo pid=,ppid=,etimes=,args= | grep 'ops_relay\.sh' | grep -v grep | sort -k3 -nr | head -1
  ```
- 🚫 **绝不要把两个都杀掉** —— 那会**切断假期/远程的通讯通道**。

**旧证据（保留备查）**：RUN_ID 2 见 `1276654`·`2489749`；RUN_ID 5 见 `2228582`·`2489749`。
按新判据，那两个"会变"的 PID 更可能是**子进程**，而非"被重启的副本"。

### (2) `ops/inbox.md` 中继**只执行<u>第一个</u> ```bash 块** —— 见 `ops/inbox.md` 顶部
下发新命令**必须**把块放到最前面，并把旧块降级为 ```text，否则新命令**永远不会执行**（已踩过一次）。

## 4. 共享资源（**五个 agent 共用**，务必注意）

> 机器分布见 §1 表「机器」列与 §5「全项目机器分布总表」。`.29`/`.12`/`.17` 跑的是**同一块 NFS 上的同一份工作副本**；`.15`（ZhuLong）独立。

- **共享工作副本**：同一个 NFS 路径 `/nas_train/app.e0031982/code/super_intelligence_2035`
  - **只需一个 agent `git pull`，其余立刻看到**——不要重复 pull
  - 工作区里陌生的未提交改动**可能是别的任务的在途文件**，🚫 不要 clean / stash / reset
  - 各 loop 的 `git add -A` 会**互相把对方在途文件一起提交**，这是既有设计的已知副作用
  - **🔴 git push 失败处理规程（2026-11-25 血泪 · 12h「失联」教训）**：
    - **现象**：`git push` 报 `non-fast-forward` / `rejected`，说明 origin 已被其他机器上的 agent 推了新 commit，本地落后。
    - **🚫 不要做的**：`git pull --rebase`（共享 NFS 副本上 rebase 极易因 untracked 文件 / ZhuLong 交叉冲突 / index.lock 竞态而卡死，一旦 detached HEAD + rebase in progress 纠缠，恢复极耗时——本次卡了 12h）。
    - **✅ 正确做法（按顺序）**：
      1. `git fetch origin`
      2. `git merge origin/main`（**不 rebase**，用 merge 合并；共享副本上 merge 比 rebase 安全得多）
      3. 如果 merge 遇到冲突：
         - `git status --short | grep -E '^UU|^DU|^UD|^AA'` 列出冲突文件
         - 对**别线文件**（如 ZhuLong 的 `MEMORY_DESIGNFLOW_*.md`）：`git checkout --ours <file>` 保留本地版本，`git add <file>`
         - 对**本线文件**：手动解决后 `git add <file>`
         - `git commit --no-edit` 完成 merge
      4. 如果 merge 前有 untracked 文件冲突（`would be overwritten by merge`）：`rm -f <文件>` 后重试 merge
      5. merge 完成后 `git push`
    - **如果已经卡在 rebase 中**（detached HEAD / `git rebase-merge` 目录存在）：
      - `git rebase --abort` → `git checkout main` → 从步骤 1 重新开始（用 merge 不用 rebase）
    - **index.lock 竞态**：如果报 `Unable to create .git/index.lock`，等 5 秒后 `rm -f .git/index.lock`，再重试（其他 agent 可能正在 commit）
    - **预防**：各 loop 脚本的 `git_push_if_needed` 函数，若 push 失败应 fallback 到 `git fetch && git merge origin/main && git push`，而非 `git pull --rebase`
- **共享 NFS 与带宽**：`/nas_inference`（只读源）与 `/nas_train`（产出）
  - vision 的 **R2-4 需要"无争用的干净吞吐测量"** → 其他任务的重 I/O 应**主动避让**
  - 多模态**下载仍在进行** → 下载期间不要做重 I/O / 全量扫描

## 5. 相关但不属于本目录的 agent

> 以下属 ZhuLong（DAC 2027）项目，在 `doc/ZhuLong_DAC2027/run/` 下有各自的 loop 与 MEMORY（另一套代码库 `eda_fastmcp`），与 BaiZe 本目录无关。登记于此仅为机器分布对账。

| Agent | 机器 | 项目 |
|:---|:--|:--|
| **zhulong** | `10.251.36.15` | ZhuLong DAC 2027 |
| **designflow** | `10.251.36.15` | ZhuLong DAC 2027（designflow shard） |

### 全项目机器分布总表（BaiZe + ZhuLong）

| 机器 | 上跑的 agent | 备注 |
|:--|:--|:--|
| `10.239.2.29` | harness | 8×H100；pretrain 训练 worker 节点（torchrun node_rank=1） |
| `10.239.2.12` | **pretrain**（torchrun master） · data | 8×H100；pretrain 训练 master 节点 + data 多为 CPU/IO |
| `10.252.32.17` | posttrain · vision · **ops-relay** | 8×A40；**2026-11-09（周一）起分配 4 张给 post-train**；**2026-11-13 vision 迁入（空卡）**；**2026-11-23 ops-relay v2 启动（TAG=17，PID 1409258）** |
| `10.251.36.15` | zhulong · designflow | ZhuLong 项目（独立于 BaiZe） |

> 🔗 **SSH 隧道**：`10.251.36.15` ↔ `10.252.32.17` 之间经一台 Windows 11 中继打通（两机端口 22 被防火墙挡，但 ICMP 互通）。细节见 `doc/dual-nix-tunnel.md`。
> - `.15 → .17`：在 `.15` 上 `ssh -p 2222 app.e0031982@localhost`
> - `.17 → .15`：在 `.17` 上 `ssh -p 3333 app.e0031982@localhost`
> - scp 同理，加 `-P 2222 / -P 3333`（注意大写 `-P`）。

## 6. 📉 记忆体量维护（**2026-10-03 运维新增**）

> **为什么**：loop 脚本对 `MEMORY_*.md` 只做 `grep '^WAITING:'`（近零成本），
> 但 **cline agent 每次唤醒会把整个 `MEMORY_*.md` 读进上下文** → 文件越大，**每次唤醒烧的 token 越多**，且**无上限增长**。

**实测体量（2026-10-03）**：

| 文件 | 体量 | 状态 |
|:--|--:|:--|
| `MEMORY_PRETRAIN_2B.md` | **≈243 KB**（334 行） | 🔴 严重超标 |
| `MEMORY_VISION.md` | ≈94 KB（630 行） | 🟠 超标 |
| `MEMORY_DATA.md` | ≈85 KB | 🟠 超标 |
| `MEMORY_HARNESS.md` | ≈18 KB | 🟢 正常 |
| `MEMORY_2B.md` / `MEMORY.md` | ~13 / ~6 KB | 🟢 已收敛 |

**规程（已写入各任务书「运维指令区」）**：

1. **上限**：每个 `MEMORY_*.md` **≤ 32 KB**；**任务书 `BAIZE_*_TASK.md` 同样 ≤ 32 KB（红线 40 KB）**。
   ⭐ **2026-10-06 用户裁定**：任务书的**归档也由各线 agent 自己滚动**（与 `MEMORY_*.md` 同机制），**不再依赖运维**——只做「已闭合块原文搬迁 + 1 行指针」，不新增/不改写指令（细则见各任务书「📉 体积维护规程」）。
2. **超限即滚动**：把**较早的流水条目**（**保留最近 ~20 条**）**追加**到对应 `daily-memories*/<条目日期>.md`，
   再从 MEMORY 中删除这些旧条目。**归档文件原文不改**，且**不参与每次唤醒读取**（作为长期归档 / grep 用）。
3. **顶部必须保留**：① `WAITING:` 行（**仍只出现一次**）② 状态头 /「进度快照」③ 「运维问答」④ 最近 ~20 条流水。
4. **纪律**：归档**不得改变任何结论**；`WAITING:` 纪律（正文/流水/快照里不得再出现以 `WAITING:` 开头的行）不变。

> 各 loop 的 `git add` **已包含** `MEMORY_*.md` 与 `daily-memories*/`，故滚动后**照常被提交**，无需额外改动脚本。

## 7. 🧭 运维侧记忆（**2026-10-03 新增**）

> §1 的 4 条 agent 线各有自己的 `MEMORY_*.md`；**指挥它们的外部运维（operator）此前没有记忆** → 已补上。

- **主记忆**：**项目根** `MEMORY.md`（即 `doc/BaiZe-ISEDA2027/MEMORY.md`）—— **运维「醒来」先读本文件**（SOP / 通讯协议 / 在途任务 / 待拍板 / 铁律 / 关键事实 / 已知坑）。
- **日流水**：**项目根** `daily-memories/<YYYY-MM-DD>.md`（记录：**用户指令 → 处置 → commit → agent 回报**）。
- **与各线的关系**：operator **不属于**任何 agent 线；它通过**改各任务书的「运维指令区」+ `git push`** 下发，通过**读各线 `MEMORY_*` / `daily-memories*` / 产物** 查看成果（**不登录服务器**）。
- ⚠️ **位置区分**：**运维记忆在项目根**（`MEMORY.md` / `daily-memories/`）；**agent 线的记忆在 `run/`**（`MEMORY_*.md` / `daily-memories*/`）——**两者不要混**。
- **纪律同各线**：`WAITING:` 只在顶部出现一次；**≤32KB**，超限滚动到 `daily-memories/`。

