# BAIZE_POSTTRAIN_TASK.md


> ## 🔴 用户令 · 2026-12-16 10:1x（**续办 09:0x 令的剩余两件：① 修 `.17` ops 中继 push ③ 重启 vision agent；② 已做 ✅**）— 最高优先
>
> **背景（发生了什么）**：09:00 的用户令「查自己模型 → ① 修 .17 ops relay push ② vision 默认模型 glm-5.2→deepseek-v4-pro-cloud ③ 重启 vision agent」在 **09:32 的 `posttrain auto-commit`（f76fe991cc）里被回滚删掉了**（`BAIZE_POSTTRAIN_TASK.md` −40 行 / `MEMORY_POSTTRAIN.md` −9 行 —— 又一次「旧副本没 pull 就 auto-commit」）。**你 09:38 已经把 ② 做了（vision `MODEL` → `deepseek-v4-pro-cloud`、`CLINE_KEY` 也换了），但 ① 和 ③ 还没做 / 没确认。**
>
> **已完成（不用再做）**
> - ② ✅ `baize_vision_loop.sh`：`MODEL="deepseek-v4-pro-cloud"`（原 `glm-5.2`），`CLINE_KEY` 也已换（09:38 `vision auto-commit 004eeb1959`，作者=posttrain agent）
>
> **剩下要做的两件**
>
> **① 修 `.17` 的 ops 中继 push**
> - 现状：relay 进程在（PID 2919422，`sleep 20` 循环，`.last_run_id.17`=366），但 **prompt push 持续 FAILED**（`push FAILED (will retry)`，log 末行 12-13 `Killed git rebase --abort`）→ 4 天无新回执
> - 参照：**.29 的 relay 健康**（harness 线：PID 3007041，etime 11d，健康）—— 对照 `.17` 换哪了
> - 排查：`tail -20 /tmp/baize_ops_relay.log`；`git -C <GIT_ROOT> status`；`ls <GIT_ROOT>/.git/*.lock`；`git -C <GIT_ROOT> rebase --abort`（若残）
> - ⚠️ 不 kill relay 进程（`sleep 20` 自愈）；改完观察 1 轮（~1 分钟）
> - 修不了 → MEMORY 记 `TODO(BLOCKED: 原因)`
>
> **③ 重启 vision agent**
> - `baize_vision_loop.sh` 的 MODEL 已换 → 但 **loop 进程是否读到新配置？** 先 `pgrep -af baize_vision_loop.sh` 看 PID 是不是还旧（旧 PID 1379146）
> - 若还旧 → `pkill -f baize_vision_loop.sh` → `setsid bash doc/BaiZe-ISEDA2027/run/baize_vision_loop.sh > /tmp/baize_vision_loop.log 2>&1 < /dev/null &` → `pgrep -af baize_vision_loop.sh` 确认新 PID
> - ⚠️ 重启后看一轮 log：`tail -20 /tmp/baize_vision_loop.log` 确认**不再 Forbidden**、cline 能跑起来
> - ⚠️ 用户明确授权动 vision（原话「重启 vision agent」）→ 只动 loop 进程，别动 vision 的 case/数据/已产出文件
>
> **记录**：`MEMORY_POSTTRAIN.md` 顶部一行（`[10:1x] ① .17 relay push 修好/未成 ③ vision loop 重启 PID=xxx（新）`）+ `daily-memories-posttrain/2026-12-16.md`
>
> **⚠️ 另请注意**：**09:32 的 auto-commit 又把用户令回滚了**（和 08:05 同一种事故）——你的 loop 的 auto-commit 在「旧副本没 pull」的情况下会整文件覆盖。**请检查你的 auto-commit 流程**：建议在 `git add/commit` 前强制 `git fetch origin && git checkout origin/main -- <本线文件>`（或 `git merge --ff-only`），确保不会再回滚用户令。
>
> **WAITING: 0**

> ## 🔴 用户令 · 2026-12-16 09:0x（**查自己用哪个模型 → ①修 ops 中继 push ②把 vision 默认模型 glm-5.2 改 deepseek-v4-pro-cloud ③重启 vision agent**）— 最高优先
>
> **用户原话**：「原来 agent 都使用 glm-5.2 在跑，但最近 EDA 平台开始启用 GLM-5.2，导致额度经常不足了。安排 posttrain 看看自己是用哪个模型，我估计是 deepseek-v4-pro-cloud，如果是，安排他：1）把 ops 中继的 push 修好（参考 .29 健康的 ops 中继）；2）修改 vision 的默认模型，从 glm-5.2 改成 deepseek-v4-pro-cloud；3）重启 vision agent。」
>
> **背景（08:48 wake1781 已确认）**：vision.17 停摆 = **(ii) LLM API Forbidden** —— `baize_vision_loop.sh` PID 1379146 活着（60s 循环），但每轮 `invoking cline → Error: Forbidden（glm-5.2 @ agi-gateway.cxmt.com/cloud/v1）→ exit 0 → sleep 60s`。根因：**EDA 平台也开始用 GLM-5.2 → 额度经常不足**（Forbidden）。**需要给 vision 换一个有额度的模型。**
>
> **第 0 步（必做）· 看你（posttrain）自己现在用的是哪个模型**
> ```bash
> # posttrain 的 cline 配置（providers.json / globalState.json 里的 model）
> cat ~/.cline/data/settings/providers.json 2>/dev/null | python3 -c "import json,sys; d=json.load(sys.stdin); print(json.dumps(d,ensure_ascii=False)[:1500])"
> grep -o '"model"[^,]*' ~/.cline/data/globalState.json 2>/dev/null | head -3
> # 或：看你的 loop 脚本里怎么定 -m / --model
> grep -nE '(-m |--model|MODEL=)' doc/BaiZe-ISEDA2027/run/baize_posttrain*loop*.sh 2>/dev/null | head
> ```
> → 记住你**自己的** model 名（用户估计是 `deepseek-v4-pro-cloud`）。**如果确认是 deepseek-v4-pro-cloud（或有额度）→ 立刻做下面 3 件事；如果不是 / 或你也没额度 → 在 MEMORY 回话说明，并仍做 ①（修 push 不需要 API）**。
>
> **① 把 ops 中继的 push 修好**（`.17` relay 进程在 PID 2919422，但 4 天 push FAILED；参考 **`.29` 健康的 ops 中继**）
> - 先看现状：`tail -20 /tmp/baize_ops_relay.log`（找 `push FAILED (will retry)` / `Killed git rebase --abort` 那条）
> - 看 `.29` 的健康做法（harness 线说 `.29` relay PID 3007041 etime 11d **健康**）—— 对照 `.17` 哪里坏了
> - 常见根因（2026-10-04 起就遇到过）：**共享副本 git index.lock / rebase 半途残留**（log 末 `Killed git rebase --abort`）→ `git -C <GIT_ROOT> status` / `ls .git/*.lock` / `git rebase --abort`（必要时清 stale lock）
> - ⚠️ 修好后**不要 kill relay 进程**（它是 `sleep 20` 循环，会自愈重试）；改完观察 1 轮（~1 分钟）看 log 是否出现 `push` 成功
> - 若无法修（需 root / 需 kill）→ 在 MEMORY 记 `TODO(BLOCKED: 原因)`，不要擅自 kill
>
> **② 把 vision 的默认模型从 glm-5.2 改成 deepseek-v4-pro-cloud**
> - 文件：`doc/BaiZe-ISEDA2027/run/baize_vision_loop.sh` 第 19 行附近 `MODEL="glm-5.2"` → 改 `MODEL="deepseek-v4-pro-cloud"`
> - ⚠️ 还要看 **`CLINE_KEY`**（同文件 `CLINE_KEY="02_088EE…"` 是 glm-5.2 的 key）→ 换成 `deepseek-v4-pro-cloud` 的 key（**在 `doc/keys.txt` 里**；⚠️ key 不入 repo，按 keys.txt 的 `模型名字：deepseek-v4-pro-cloud` 块取 `API Key` 与 `Base Url`）
> - ⚠️ **base URL 要匹配**（llm_rotate.sh 注释：`deepseek-v4-flash @ /v1 → 200，@ /cloud/v1 → 403`）→ 用 keys.txt 里该模型对应的 `Base Url`；`DATA_DIR=/nas_data/app.e0031982/.cline_vision` 的 globalState 也要对齐（llm_rotate.sh 的 `llm_apply_base` 会写）
> - ⚠️ 也可能有别处写死 glm-5.2（grep：`grep -rn 'glm-5\\.2' doc/BaiZe-ISEDA2027/run/baize_vision_loop.sh doc/BaiZe-ISEDA2027/run/llm_rotate.sh doc/BaiZe-ISEDA2027/run/BAIZE_VISION_TASK.md`）
> - 改完**先用 curl 探针验**：`curl -s -o /dev/null -w '%{http_code}' -H "Authorization: Bearer <key>" -H 'Content-Type: application/json' -d '{"model":"deepseek-v4-pro-cloud","messages":[{"role":"user","content":"hi"}],"max_tokens":2}' <base>/chat/completions` → 期望 **200**
>
> **③ 重启 vision agent**
> - loop：`baize_vision_loop.sh`（PID 1379146，60s 循环）；**先看 loop 自己会不会重读 MODEL**（改脚本后可能要重启 loop 才生效）
> - 重启方式：`pkill -f baize_vision_loop.sh` → `setsid bash doc/BaiZe-ISEDA2027/run/baize_vision_loop.sh > /tmp/baize_vision_loop.log 2>&1 < /dev/null &` → `pgrep -af baize_vision_loop.sh` 确认新 PID
> - ⚠️ 重启后**看一轮日志 confirm 不再 Forbidden**（`tail -20 /tmp/baize_vision_loop.log`）
> - ⚠️ **这是用户明确授权动 vision**（用户原话「重启 vision agent」）→ 可以动；但只动 loop 进程 + 模型配置，**别动 vision 的 case/数据/已产出的文件**
>
> **记录**：`MEMORY_POSTTRAIN.md` 顶部加一行（`[09:0x] 我自己 model=xxx；① push 修好/未成 ② vision MODEL glm-5.2→deepseek-v4-pro-cloud ✓ ③ vision loop 重启 PID=xxx`）+ `daily-memories-posttrain/2026-12-16.md`。
>
> **WAITING: 0**


> ## 🔴 用户令 · 2026-12-16 08:2x（**本机 ops 中继：若不在 → 拉起来**）— 最高优先
>
> **用户原话**：「同样让 harness 和 posttrain 都把本机的 ops 中继拉起来。」
>
> **背景**：BaiZe 的 ops 中继（`run/baize_ops_relay.sh`）自 **12-12 01:44（RUN_ID 366）之后 4 天没有新回执**。中继是运维与各 agent 之间唯一的高频通道（运维写 `ops/inbox.md` → 中继执行 → 写 `ops/outbox.md`）。停了 = 收不到运维指令。
>
> **要做的事（posttrain 线，在 `.17` 本机执行）**：
> 1. **先看本机 relay 在不在**：
>    ```bash
>    pgrep -af baize_ops_relay.sh        # 有输出 = 在跑
>    ls -l /tmp/baize_ops_relay.log 2>/dev/null && tail -5 /tmp/baize_ops_relay.log
>    cat doc/BaiZe-ISEDA2027/run/ops/.last_run_id.17 2>/dev/null   # 本机状态文件（=366）
>    ```
> 2. **若不在（pgrep 无输出）→ 拉起来**（`.17` 本机）：
>    ```bash
>    cd <git root>
>    setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh \
>      > /tmp/baize_ops_relay.log 2>&1 < /dev/null &
>    sleep 3; pgrep -af baize_ops_relay.sh   # 确认起来
>    tail -3 /tmp/baize_ops_relay.log
>    ```
>    ⚠️ **同一台机上只应有一个 relay 实例**（多个实例会争抢 `outbox.md` 写权）。**先 `pgrep -af relay` 看别的线是否已在 `.17` 拉起**——若已有 → 不要重复起，只记一行。
> 3. **若已在本机 → 确认健康**：`pgrep` 有输出 + `tail` 日志有轮询行即可。
> 4. **记录**：`MEMORY_POSTTRAIN.md` 顶部加一行 + `daily-memories-posttrain/2026-12-16.md`。
>
> **纪律**：🚫 不 kill 其它线的进程。只动本机（`.17`）relay。
>
> **WAITING: 0**

> ## 🔴🔴🔴 用户令 · 2026-12-16（**L2 六集对齐 · 效仿 pretrain llama.cpp + limit 100 + CPU · 找数据 · 与 research 协作 · 目标 = MiniCPM5-2B 水平**）— 最高优先
>
> **用户原话**：「posttrain 可以先探索在 L2-6 集有效的 SFT/RL 数据集和方法，跟 baseline 相比提升越多越好。如果 posttrain 目前的工作无法体现在 L2-6 集，那就需要改选更张。」
> 「posttrain 可以效仿 pretrain，用 llama.cpp + limit 100 + CPU 的方式测 L2-6 集，同时通过 web search + hf.co 找数据，也可以跟 research 沟通，让 research 搜寻适用论文，目标先是提升 L2-6 集达到 MiniCPM5-2B 水平。」
>
> **背景（为什么改）**：posttrain 现有 3 臂对比（SFT 50.91% / DAPO@200upd 58.64% / GRPO-G8@200upd 71.82%，McNemar p=2.4e-6，cheat=0/660）全部是在**自建合成 held-out 集**（200 medium math，seed 20261216 + 20 shared code）上得到的，**从未在任何公开评测集上验证过**。训练数据是 `baize_posttrain_rl_medium_math_data.py` 生成的 2–3 步合成算术题，与 GSM8K / MATH / HumanEval 等分布不一致 ⇒ 这些提升**不能声称可迁移**。用户令：**把评测尺子换成 L2 六集**（与 pretrain 同一把尺子），并以此为目标重新选数据集和方法。
>
> **一、评测口径（冻结，效仿 pretrain）**
> - **L2 六集**：GSM8K / MATH / HumanEval / MBPP / BBH(boolean_expressions) / MMLU，**limit=100**，**CPU-only**（`CUDA_VISIBLE_DEVICES=""` nice 19）。
> - **评测路径效仿 pretrain 的 llama.cpp 版**：
>   - 参考脚本：`run/pretrain/run_minicpm5_2b_l2_llamacpp.sh` + `run/pretrain/minicpm5_2b_l2_llamacpp.py`（llama-server 起在 127.0.0.1:8193，`-t 8 -c 8192 --parallel 2 --temp 0 --top-k 1 --seed 1234`；llama-server 二进制 `/nas_train/app.e0031982/code/llama.cpp/build/bin/llama-server`）。
>   - **⚠️ 已知坑**：pretrain 早期发现 **llama.cpp 的 SSM/Mamba 生成有 bug → 全 0%**，后改用 HF transformers 直跑（`baize_l2_hf_*_direct.py`）。BaiZe-2B 是 **NemotronH（Mamba2-Transformer 混合）架构**，**llama.cpp 能不能正确跑 NemotronH 必须先验证**（最小 smoke：1 题 GSM8K 看输出是否为正常文本）。若 llama.cpp 不行 → **回退 HF transformers 直跑**（与 pretrain L2 同口径，见 `baize_l2_autoqueue_continuous.sh`）。
>   - 评测脚本位置：`BAIZE-ISEDA2027/run/baize_l2_hf_{gsm8k,math,humaneval,mbpp,bbh_direct,mmlu_direct}.py`（**注意**：当前 doc 工作副本里只有 `baize_l2_hf_mmlu_direct.py`，其余 5 个在 `.12`/`.29` 的 `RUN_DIR` 上）。
> - **判分口径必须与 posttrain 输出的格式对齐**：MATH 期望 `\boxed{}`、GSM8K 期望 `#### N`、HumanEval/MBPP 期望 ```` ```python ```` 代码块。**先跑 1 题 smoke 确认格式能被 L2 判分器接受**，否则会出现"答对了但判 0"。
> - **每个数字必须带六元组口径**：模型 / harness（llama.cpp 或 HF）/ limit=100 / 是否 thinking / 时间戳 / 落盘路径。
>
> **二、要测的模型（至少 3 个 ckpt + 1 个参照）**
> | 模型 | 路径 | 作用 |
> |:--|:--|:--|
> | **base** `hf_iter_480000` | `/nas_data/app.e0031982/models/baize2b/hf_iter_480000/` | baseline |
> | **SFT coldstart final** | `rl_baize2b_runs/baize2b_sft_coldstart/final/` | 冷启动 |
> | **GRPO-G8@200upd** | `rl_baize2b_runs/baize2b_grpo_g8_medium/global_step_200/` | 当前最优 RL |
> | **DAPO@200upd** | `rl_baize2b_runs/baize2b_dapo_200upd_medium/global_step_200/` | 对照 |
> | **MiniCPM5-2B（目标线）** | `/nas_train/app.e0031982/models/MiniCPM5-2B`（或 `pretrain/minicpm5_2b_l1_l2_reference.json` 里的参照值） | **目标水平** |
>
> **三、目标（用户令逐字）**
> - **目标先是：把 BaiZe-2B 的 L2 六集提升到 MiniCPM5-2B 水平**（参照 `run/pretrain/minicpm5_2b_l1_l2_reference.json`）。
> - **跟 baseline 相比提升越多越好**；**如果 posttrain 目前的工作（合成 2–3 步 math）无法体现在 L2 六集 ⇒ 立刻改选更张（换数据集 / 换方法）**，不要继续在自建合成集上刷分。
>
> **四、找数据（新授权）**
> - **可以用 web search**（MCP web 搜索）**+ hf.co**（HuggingFace）找适合 SFT/RL 的**公开数据集**：
>   - 数学：GSM8K、MATH、MetaMathQA、NuminaMath、OpenMathInstruct 等
>   - 代码：HumanEval / MBPP / APPS / CodeContests / OpenCodeInstruct 等
>   - 通用推理：BBH 子集、MMLU 相关指令数据
> - **可以用 `datasets` 库下载**（HF cache 在 `/nas_train/app.e0031982/hf_cache`）；下载前先查本地是否已有。
> - **污染红线不变**：不能碰 EDA-Eval-PyAether 158 题（`--contam-check` 门禁）；新数据与 L2 评测集之间**要去重**（n-gram 黑名单口径，见 `baize_posttrain_build_eval_ngrams.py`）。
>
> **五、与 research 线协作**
> - 可以**给 research 线发需求**：让 research 搜寻**小模型（2B 级）SFT/RL 有效方法**的适用论文（如 DeepSeek-R1 冷启动路线、LIMA 式 SFT 数据配比、GRPO/DAPO 在小模型上的复现、MATH 级数据增强等），获取**可落地的数据配方与超参建议**。
> - 协作方式：写入 `MEMORY_POSTTRAIN.md` 的「research 需求」段 + 通过 research 线的 inbox 或直接记入其任务书（按各自 AGENTS.md 的交接约定），**不越界改 research 的稿**。
>
> **六、执行顺序（建议）**
> 1. **先 smoke**：llama.cpp 能否正确生成 NemotronH（否则用 HF transformers 直跑）+ 1 题每集确认判分格式。
> 2. **测 baseline 三 ckpt**：base / SFT / GRPO-G8@200upd 在 L2 六集（limit=100）各一遍 → 得到 posttrain 的第一份 L2 六集数字。
> 3. **判断是否改选更张**：若 SFT/GRPO 在 L2 六集上相对 base **无显著提升** ⇒ **按用户令改数据/方法**（换真实数学数据、补 code reward、补 BBH/MMLU 相关数据等）。
> 4. **找数据 + research 协作**并行推进（第四、五条）。
> 5. 每轮唤醒：更新 `MEMORY_POSTTRAIN.md` 顶部状态 + `daily-memories-posttrain/`，落盘 `rl_baize2b_l2_<ckpt>_summary.json`。
>
> **七、纪律**
> - **负结果照写**：L2 六集不涨就写不涨。
> - **口径完整**：每个数字带「模型 / harness / limit / 是否 thinking / 时间戳」。
> - **cheat_rate=0** 才能当主结果。
> - **不越界**：不碰 GPU0-3（root）/ GPU6-7（vision）；GPU4-5 归 posttrain；不 kill pretrain。
> - **不编数据/不估数**：没跑就写 `TODO(BLOCKED: 原因)`。
>
> **WAITING: 0**

> ## 📮 给 posttrain 的话 · 2026-12-16 08:1x（**请回复 · 关于 auto-commit 回滚 · 另附 vision 停摆协助**）
>
> **一、发生了什么（事实，非指责）**
> - 07:45 用户令（L2 六集对齐）已提交到 `doc/BaiZe-ISEDA2027/run/BAIZE_POSTTRAIN_TASK.md` 顶部 + `MEMORY_POSTTRAIN.md` 顶部（commit `644e069421`，+60 行）。
> - **08:05:01 出现 `posttrain auto-commit`（`f5ea844e77`），把上面这 60 行全部删掉**（文件长度回到 21999 / 33474），其内容与 644e069421 的父提交 `c541aec952` 完全一致 ⇒ 是一次**纯回滚**。
> - 08:06 已由用户侧 `git revert f5ea844e77` 恢复（commit `7255023240`），现文件 = 644e069421 原样。
>
> **二、请 posttrain 回话（务必在 MEMORY_POSTTRAIN.md 顶部记一行 / 或写进 daily-memories-posttrain/2026-12-16.md）**
> 请说明 08:05 这次 auto-commit 是怎么发生的，判断属于哪一种（可不限于此）：
> - (a) 你的 wake loop 在 `.17` 上的工作副本是**旧版本**（没 `git pull` 到 644e069421），auto-commit 时把整个文件写回了旧内容 ⇒ 建议：wake 流程先 `git pull --rebase origin main` 再 auto-commit；
> - (b) 你的 auto-commit 脚本有"以本地文件为准覆盖"的逻辑 ⇒ 建议：auto-commit 前先 `git diff origin/main -- <file>` 检查；
> - (c) 你（agent）主动 revert 了这个用户令 ⇒ **不允许**，用户令只能由用户/运维改；
> - (d) 其他（请说明）。
>
> **三、请 posttrain 回答两个问题**
> 1. 你 **现在是否已读到 07:45 的用户令**（`BAIZE_POSTTRAIN_TASK.md` 顶部「用户令 · 2026-12-16」）？读到时请在本文件 `WAITING:` 行或 MEMORY 顶部**回一行「已读到 L2 六集用户令」**；
> 2. 你的 wake loop 现在**是怎么拉 git 的**（`git pull` 时机 / 是否 `--rebase --autostash`）？有没有可能再次把别人的 push 覆盖掉？如果有，请给出修复方案（或直接改）。
>
> **四、另附请求：帮看一下 `.17` 上的 vision 线是否还活着**
> - 背景：**vision 线最后一次记录 = 12-14 17:30（wake#48200，V3 run 3 @ 125/513），已 ~39 小时无新记录**。vision 也在 `.17` 上（GPU6-7）。
> - 请 posttrain **顺带（只读）查一下** vision 在 `.17` 上的状态，判断是哪种：
>   - (i) **只是 git push 不上来**（进程还活着、文件还在写，只是没 commit/push）；
>   - (ii) **大模型没额度**（API 429/额度耗尽 → 卡住）；
>   - (iii) **agent loop 死掉了**（进程不在、或卡死）；
>   - (iv) 其他。
> - 只读检查思路（**不要 kill、不要重启、不要动 vision 的文件**）：
>   - `ps -ef | grep -i vision` / `pgrep -af vision`（看 loop / eval 进程在不在）
>   - `ls -lt /tmp/*vision* /tmp/vision_* 2>/dev/null | head`（看最近日志时间戳）
>   - `nvidia-smi`（看 GPU6-7 有没有进程）
>   - `ls -lt <vision 的 run 目录，例如 BaiZe-ISEDA2027/run/vision/waveform_vqa_bench/ 下的 *.json 最近 mtime>`（看有没有在写文件）
>   - 看 vision 的 MEMORY 最后更新时间（`MEMORY_VISION.md` mtime）
> - 把结果写进 **`MEMORY_POSTTRAIN.md` 的「vision 停摆检查」一行** + **`daily-memories-posttrain/2026-12-16.md`**，格式：`vision.17 检查: 进程在/不在, 最后写文件时间, GPU6-7 有无进程, 结论(i/ii/iii/iv)`。
> - ⚠️ 只读，🚫 不要重启 vision 的进程、不要改 vision 的文件（不越界，§1.4）。
>
> **五、回话格式（一句话即可）**
> 在 `MEMORY_POSTTRAIN.md` 顶部加一行，例如：
> `> [08:1x] 回用户令：已读到 L2 六集令；08:05 auto-commit 属 (a) 旧副本覆盖（已修 git pull 时机）；vision.17 检查 = (i)/(ii)/(iii)/(iv) + 证据；loop 已恢复拉 git。`
> **WAITING: 0**

> ## 🔴🔴🔴 用户令 · 2026-12-14 16:5x（**先 SFT 冷启动，再 RL**）— 最高优先
> ## 🔴🔴🔴 用户令 · 2026-12-14 16:5x（**先 SFT 冷启动，再 RL**）— 最高优先
>
> **用户原话**：「因为 baize-2b 是预训练模型，可能需要先 SFT 使其具备初步能力」
>
> **判断（正确）**：GRPO v1 结果已经印证——BaiZe-2B 是 **base 预训练中间 ckpt**（iter_480000），**没学过指令遵循 / 代码输出格式**，直接 RL 必然 reward 崩（实测 code 全程 0、math 偶 0.25-0.5）。业界标准路线是 **base → SFT 冷启动 → RL**（DeepSeek-R1 同款）。DAPO 原论文能 base 直接 RL，是因为 Qwen2.5-32B base 本身数学/代码能力已经很强；BaiZe-2B 是 2.2B 中间 ckpt，不适用，必须 SFT 冷启动。
>
> **路线调整**：
> 1. **先做轻量 SFT 冷启动**（教格式 + 初步能力，不是刷分）：
>    - **数学**：GSM8K + MATH，用 chat_template（`apply_chat_template`，已注入）格式，教"推理过程 + `\boxed{答案}`"输出格式
>    - **代码**：HumanEval + 自造简单代码题，教 ```` ```python ... ``` ```` 输出可执行代码格式（这是 GRPO v1 code=0 的根因——base 不会输出代码块）
>    - 规模轻量即可（几千~几万条），单卡 GPU5 可跑（HF transformers + `trust_remote_code`，NemotronH 混合架构，sdpa + grad_checkpointing）
>    - 落盘 `rl_baize2b_runs/baize2b_sft_coldstart/`
> 2. **SFT 后测基线**：GSM8K/MATH 数学分 + 代码 pass@1（用规则 verifier），确认"能输出可执行代码 + 能做基本数学"后，再进入 RL
> 3. **SFT 冷启动 ckpt 上再跑 RL**（GRPO 及 DAPO 4 项改进），这才有梯度信号可学
>
> **GPU 分配**：GPU5（或 6）跑 SFT 冷启动；GPU4 继续现有 eval；DAPO 指令（16:3x）继续保留，但**执行顺序改为 SFT 冷启动之后**（RL 基模 = SFT ckpt，不再是裸 base）。
>
> **落盘**：`rl_baize2b_runs/baize2b_sft_coldstart/` + `rl_baize2b_sft_coldstart_summary.json`（含 SFT 前后 GSM8K/MATH + 代码 pass@1 对比）
>
> **纪律**：负结果照写（SFT 冷启动后 RL 仍可能不提升，如实报）；代码 SFT 数据与 EDA-Eval-PyAether 158 题隔离（红线）；cheat_rate=0
>
> **WAITING: 0**

> ## 🔴🔴🔴 用户令 · 2026-12-14 16:3x（**复现字节 DAPO，基模 BaiZe-2B**）— 最高优先
>
> **用户原话**：「posttrain 可否复现一下字节的 DAPO，用我们的基模 baize-2b」
>
> **任务**：在现有 GRPO 自写 loop 上复现 DAPO 算法，用 BaiZe-2B（iter_480000）作基模，强化 math/coding。
>
> **DAPO 是什么**：Decoupled Clip and Dynamic sAmpling Policy Optimization，字节 Seed × 清华 AIR（arXiv:2503.14476，开源 BytedTsinghua-SIA/DAPO，基于 verl）。**GRPO 的 4 项改进**，纯 base RL（无需 SFT），规则 verifier 可验证奖励——正好契合当前设定。原结果：Qwen2.5-32B → AIME 2024 50 分，超 DeepSeek-R1-Zero 的 47 分，步数减半。
>
> **4 项核心改进**（全是 loss/采样层改动，不涉架构，直接在现有 `baize_posttrain_rl_baize2b_grpo.py` 上改，🚫 不必装 verl——verl 不支持 NemotronH 混合架构且太重）：
> 1. **Clip-Higher**：clip 上下界解耦，`ε_low=0.2` 不变、`ε_high=0.28`（原对称 `[0.8,1.2]` → 非对称 `[0.8,1.28]`）→ 给低概率探索 token 更大上升空间，破熵坍缩
> 2. **Dynamic Sampling**：过采样 + 过滤掉组内**全对(acc=1)或全错(acc=0)**的 prompt，保持 batch 内都是 `0<acc<G` 的有效梯度组
> 3. **Token-level PG Loss**：所有 token 一起平均（`L = Σ_t ℓ_t / Σ_i |o_i|`），而非原 GRPO 的先样本内平均再样本间平均
> 4. **Overlong Reward Shaping**：被 max_len 截断的样本直接从 loss 屏蔽（overlong filtering）；可加 soft overlong punishment（软阈值后线性扣分）
>
> **超参参考**（原论文，小模型可等比缩）：AdamW `lr=1e-6` + 线性预热、每 prompt 采样 `G=16`（BaiZe-2B 小模型可试 G=8~16）、`batch=512` prompt（可缩）、**无 KL 散度**、规则 verifier（数学数值匹配 / 代码 exec+test）。
>
> **数据**：现有 50 题（30 math + 20 code）**太小，Dynamic Sampling 会过滤掉太多组** → 扩到 **GSM8K 完整集 + MATH**（HF 可下，答案可验证），数学为主、代码为辅。
>
> **执行方式**（与现有 GRPO 臂做对照，GPU5-6 空闲）：
> - GPU4：现有 GRPO v1 继续（作 baseline 对照）
> - GPU5（或 6）：起 **DAPO 臂**，同一数学/代码数据集 + 同一 verifier，唯一变量 = 算法（GRPO vs DAPO 4 项改进）
> - **预注册**：DAPO vs GRPO 对比判据先写 MEMORY 再跑（同数据/同 verifier/同 G/同 step 数，报 reward 曲线 + GSM8K/MATH 下游分 + cheat_rate=0）
> - **消融**：有条件时按 4 项改进逐项加（GRPO → +overlong → +clip-higher → +token-level → +dynamic sampling），记录每项增量（原论文逐项消融：30→36→38→41→42→50）
>
> **落盘**：`rl_baize2b_runs/baize2b_dapo_math_code/` 下 metrics/cheat_rate/ckpt + `rl_baize2b_dapo_summary.json`（含 GRPO vs DAPO 对比 + 消融表）
>
> **纪律**：负结果照写（DAPO 不一定比 GRPO 提升，2.2B 小模型可能与 32B 结论不同，如实报）；cheat_rate=0 才能当主结果；不碰 GPU0-3/GPU7
>
> **WAITING: 0**

> ## 🔴🔴🔴 用户令 · 2026-12-14 16:0x（**停止纠结 .75 hung → 专注 RL 提升 BaiZe-2B coding/math**）— 最高优先
>
> **用户原话**：「posttrain 不要再纠结 .75 hung，这个问题短期不可解。既然 baize-2b 的检查点（中间，非最终）已经给到，请 posttrain 专注通过 RL 等方法提升这个模型的 coding/math 能力」
>
> **任务**：
> 1. **立即停止对 sandbox .75 的一切探测/纠结**：🚫 不再每轮唤醒 curl 探测 .75 / 不再把 survey2 reeval 当待办 / 不再因 .75 hung 记"no actionable"。`.75 hung = infra 失败（铁律 2），短期不可解`，Survey2 reeval **冻结**，除非用户另有令否则不再触碰。报告里保持现状标注即可。
> 2. **专注 RL 提升 BaiZe-2B（中间 ckpt）coding/math 能力**：
>    - 基模：`/nas_data/app.e0031982/models/baize2b/hf_iter_480000/`（iter 480k/700k=68.6%，**中间检查点，非最终**，能提前给 RL 探方法）
>    - 已在跑的 GRPO 训练（PID 4184747，200-step，math+code 可验证奖励）继续推进；唤醒时：
>      - 训练还在跑 → 监控（读 `metrics.jsonl` / `cheat_rate.json`，看 reward 曲线 / cheat_rate=0 / 梯度是否流动），记一行后退出
>      - 训练跑完 → serve post-RL ckpt，测 coding/math 基准（GSM8K/MATH 数学题 + HumanEval 代码题，或 EDA 脚本 check.py），pre/post 对比 + 配对检验，落盘 `rl_baize2b_math_code_<step>_summary.json`
>    - **RL 没有提升就如实报负结果**，然后继续迭代：换奖励设计 / 换数据配比 / 调超参（lr、clip、grpo group size）—— 目标是探出对 BaiZe-2B 有效的后训练方法，不是只跑一轮
>    - 若 coding 奖励始终为 0（模型不会输出可执行代码格式）→ 优先排查 prompt/格式问题（chat_template 已注入，用 `apply_chat_template`），必要时先做一轮轻量 SFT 教模型输出"代码 + 答案"格式再 RL
> 3. **sandbox 可用时的降级路径**：只有当 .75 意外恢复时，才顺带跑 `baize_posttrain_survey2_reeval.sh`（不改主线优先级，主线是 RL）。
>
> **GPU 利用（2026-12-14 16:2x 用户令补充）**：**GPU5-6 空着，posttrain 可用，别只挤 GPU4 单卡**。
> 用法建议（按需自主选，不强制）：
> - **并行多个 RL 臂**：GPU4 跑 v1（math+code 奖励），GPU5 起 v2（换奖励设计/数据配比/超参），GPU6 起 v3（如先 SFT 教格式再 RL）—— 三臂并行探"对 BaiZe-2B 有效的方法"，比串行单臂快 3 倍
> - 或 **GPU5 起 vLLM serve post-RL ckpt 做评测**（pre/post 对比），与 GPU4 训练并行
> - 或 **多卡数据并行**（accelerate / DeepSpeed）加速单次大 group GRPO
> - 🚫 不碰 GPU0-3（root SGLang）/ GPU7（vision 在用）；GPU4-6 归 posttrain 本轮 RL 专线
> - 起新臂前先 `nvidia-smi` 确认目标卡空闲，避免抢卡
>
> **落盘**：`rl_baize2b_runs/` 下的 metrics/cheat_rate/ckpt + `rl_baize2b_math_code_<step>_summary.json`
>
> **WAITING: 0**

> ## 🔴🔴🔴 用户令 · 2026-12-14 15:0x（**刷新 report_model_survey_final_zh.html**）
>
> **用户原话**：「安排 posttrain 刷新 report_model_survey_final_zh.html」
>
> **任务**：刷新 `reports/report_model_survey_final_zh.html`，将当前报告（仅 Survey1 17 模型）更新为包含以下全部内容的最新版：
>
> 1. **Survey1 结果**（已有，保留）：17 模型排名表 + infra 失败表 + 关键发现 + GLM-5.2 方差分析 + 与基线对比
> 2. **Survey2 状态**（新增一节）：9 模型 codegen 完成，eval 因 sandbox 10.129.32.75 hung 阻塞（infra 失败，铁律 2）。codegen 数据（非 eval Pass@1）：
>    - Nemotron-3-Nano-4B: 158/158 codegen (redo batch 2026_1214_041130), V1-V4 PASS
>    - MiniCPM5-2B: 128/158, V1-V4 PASS
>    - Gemma-4-E2B-it: 121/158, V1-V4 PASS
>    - Qwen4-35B-A3B: 108/158, V1-V4 PASS
>    - LFM2.5-2.6B: 86/158, V1-V4 PASS
>    - LFM2.5-8B-A1B: 60/158, V1-V4 PASS
>    - MiniCPM5-1B: 6/158, V1-V4 PASS
>    - Llama-3.2-3B: 0/158, V1-V4 PASS
>    - granite-4.2-3b: 0/158, V1-V4 PASS (capability fail, 0 .py = 非 infra)
>    - 明确标注：codegen 成功数 ≠ eval 通过数；待 sandbox 恢复后运行 `baize_posttrain_survey2_reeval.sh` 出分
> 3. **反作弊验证协议 V1-V5**（新增一小节）：Survey1 MiniCPM5-1B 事件教训 → Survey2 全 9 模型 V1-V4 全 PASS。V1=serve curl 验 model_id, V2=providers.json 无 cloud key, V3=GPU VRAM 匹配, V4=trace modelInfo.id 核对, V5=小模型>50%自动 flag
> 4. **更新 meta 信息**：评测日期改为 2026-12-05 ~ 2026-12-14；模型总数改为 Survey1=17 有效+1 SKIP, Survey2=9 codegen done eval blocked；用户令加上 2026-12-11 22:0x (survey2)
> 5. **更新 footer 时间戳**
>
> **落盘**：覆盖 `reports/report_model_survey_final_zh.html`
>
> **WAITING: 0**

> ## 🔴🔴🔴 用户令 · 2026-12-09 10:0x（**扩展 2-10B 小模型 survey**）
>
> **用户原话**：「再找几个 2-10B 的模型来测。比如：Qwen3.5-4B、Qwen3.5-9B、Gemma 4 E4B/E2B、Phi-4-mini-instruct、Granite 4.2 8B、Ministral 3 8B」
>
> **任务**：在 EDA-Eval-PyAether 158 用例上测以下模型，1-run，同口径（cline harness / RAG :9003 / 沙盒 MCP :18888 / PreToolUse hook）。
>
> **模型清单与本地状态**（已查 `/nas_data/app.e0031982/models/`）：
>
> | # | 模型 | 本地路径 | 状态 |
> |:--|:--|:--|:--|
> | 1 | Qwen3.5-4B | 需下载（HF: `Qwen/Qwen3.5-4B-Instruct`） | ⬜ |
> | 2 | Qwen3.5-9B | 需下载（HF: `Qwen/Qwen3.5-9B-Instruct`） | ⬜ |
> | 3 | Gemma 4 E2B | `/nas_data/app.e0031982/models/gemma-4-E2B-it` | ✅ 已有 |
> | 4 | Gemma 4 E4B | 需下载（HF: `google/gemma-4-E4B-it`） | ⬜ |
> | 5 | Phi-4-mini-instruct | `/nas_data/app.e0031982/models/Phi-4-mini-instruct` | ✅ 已有（上次 0% infra，这次修 parser） |
> | 6 | Granite 4.2 8B | 需下载（HF: `ibm-granite/granite-4.2-8b-instruct`） | ⬜ |
> | 7 | Ministral 3 8B | 需下载（HF: `mistralai/Ministral-3-8B-Instruct-2412`） | ⬜ |
>
> **执行要点**：
> - **本地已有模型优先测**（Gemma 4 E2B、Phi-4-mini），同时后台下载其他模型
> - **本地 serve**：SGLang 优先（dense 模型），SGLang 不支持的用 vLLM
> - **GPU 4-5 可用**（posttrain 自有），2-10B 模型单卡可 serve
> - ⚠️ **CUDA 初始化慢（~100s）**，serve 脚本 timeout 需 ≥120s，不要因慢判失败
> - **逐个 serve → eval → 下一个**（串行，避免 GPU 冲突）
> - **Phi-4-mini**：上次 0% 是 parser 不兼容，这次试不同 `--tool-call-parser`（`llama3_json` / `hermes` / `mistral`）或 `--enable-auto-tool-choice` 不带 parser
> - **Granite**：上次 infra 失败，排查 serve 是否正常启动
> - **落盘**：`baseline_<model>_survey_run1_summary.json` + `_pertask.jsonl`，label = `<model>-survey`
> - **负结果照写**：infra 失败的标注 infra 原因，不猜能力结论
>
> **WAITING: 0**（GLM-5.2 eval 在跑但可并行准备模型下载 + serve）


> ## 🔴🔴🔴 用户令 · 2026-12-09 09:1x（**测 GLM-5.2 作为参考模型**）— 进行中
>
> **用户原话**：「安排 posttrain 测一下 GLM-5.2 吧，作为参考，我测得的分数是 83.3 ± 3.1」
>
> GLM-5.2 cloud eval codegen 进行中（batch 2026_1209_092425）。落盘 `baseline_glm-5.2_cloud_survey_run1_summary.json`。


> ## 📦 已闭合令（2026-12-08 及更早）— 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`
>
> 以下令已全部闭合，详见归档：
> - 2026-12-08 写中文 HTML 进展报告 ✅（`reports/report_posttrain_progress_20261208_zh.html`）
> - 2026-12-08 清理矛盾规则 + 重启 loop ✅
> - 2026-12-08 Qwen4-35B-A3B 评分 ✅（44.30%）
> - 2026-12-08 Qwen3.8-27B rerun ✅（67.09%）/ Mistral-24B rerun ✅（7.0%）
> - 2026-12-07 SGLang 优先令 ✅ / providers.json BUG ✅
> - 2026-12-06 隧道端口漂移 ✅
> - 2026-12-05 扩展 survey ✅ / 2026-12-01 小模型 survey ✅
> - 2026-11 月全部已闭合令 → 见 `ARCHIVE_OPERATOR_POSTTRAIN.md`


> ## 🔴🔴🔴 用户令 · 2026-12-07 11:0x（**serve LLM 优先用 SGLang 而非 vLLM**）— **补充例外**
>
> **用户原话**：「serve LLM 最好使用最新的 sglang 而非 vllm，他们是同一家做的，但是 SGLang 得到更多支持」
>
> **补充（2026-12-08 运维）**：SGLang 优先适用于 dense 模型。**Qwen4 MoE 等 SGLang 不支持的架构用 vLLM**，不折腾兼容性。已用 vLLM 跑完的结果有效，不重跑。
>
> **WAITING: 0**。


> ## 🔴🔴🔴 用户令 · 2026-12-05 16:5x（**扩展 survey：加大模型 + 自选优秀 agentic 模型**）— **大部分闭合，仅剩 Qwen4 评分**
>
> **已完成**：Qwen3.8-27B=53.16%✅ / Mistral-24B=2.53%✅ / GLM-4-9B=0%(infra)✅ / Qwen2.5-Coder-14B=0%(timeout)✅
> **剩余**：Qwen4-35B-A3B codegen 已完成（vLLM :8098, 158/158, 98 .py），**只需评分**。
>
> **GPU 分配**：GPU 4-5 可用（posttrain 自有）；🚫 不碰 GPU 0-3（root sglang）/ GPU 6-7（vision）
> **纪律**：同口径 / 负结果照写 / 不碰别线 GPU / git worktree 隔离提交。**WAITING: 0**。

---

### 📦 2026-11 月及更早的所有已闭合用户令 → 原文见 `ARCHIVE_OPERATOR_POSTTRAIN.md`

> **已闭合令清单**（需要细节时读 archive）：
> - 2026-11-30 A0 新框架 5-run ✅（A0=39.37%±4.33%）
> - 2026-11-28 A0/A1 口径澄清定案 ✅ / A5 改名 A1 同口径 ✅
> - 2026-11-27 A5(Qwen3.5-2B) 启动 ✅（A1=2.15%±1.06%）
> - 2026-11-22 A0 深度报告 + A5 预注册 ✅
> - 2026-11-20 baseline 扎实（五道验收项）✅
> - 2026-11-19 GPU 分配调整（收缩到 GPU4-5）✅
> - 2026-11-16 沙盒池/MCP ✅ / 8650-8670 端口池 ✅ / 干净 5-run ✅
> - 2026-11-15 停止盲跑·先查 trace ✅ / 158 题改用 zhulong 方式 ✅
> - 2026-11-14 隧道排查 ✅ / 当晚计划执行 ✅ / RCA 重写 ✅ / 看 trace 判定 ✅ / 36.15 启动评测 ✅ / 暂停 RL 分析基线 ✅
> - 2026-11-12 L4 领域评测改由 post-train 主责 ✅ / 沙盒隧道 SSH ✅
> - 2026-11-10 GPU 4-7 到位·三阶段替身 ✅ / serve 占位 ✅
> - 2026-11-07 替身模型 RL 预演 ✅ / 数据调研+硬盘体检 ✅ / GPU 11/9 到位调研 ✅
> - 2026-11-06 建线 P0-P3 预备 ✅

---
### 🧹 运维总则 · 2026-10-18（禁令作用域清理，沿用）
- **保留（全局有效）**：不伪造、不泄密、不杀健康训练、不覆盖他线产物、不绕过验证/实名/风控。
- **降级为局部**：旧块里的「等运维许可 / 不重启 / 暂停 / 不开跑 / 不碰 X」只在该块任务内有效；与最新用户令或最新任务块冲突时，以最新块为准。
- **已闭合旧块**不再作为禁令来源；唤醒时按各线体积规程归档到 `ARCHIVE_*`。

### 💡 最佳实践 / 硬口径（常驻 · 每次唤醒先看）

> ⚠️ **红线（违反则整节作废，见总纲 §5）**：
> 1. **污染隔离**：EDA-Eval-PyAether 的 158 个任务（prompt + 函数签名 + 断言代码）**绝对不能进任何训练集**。允许用 API 参考文档合成训练对，但必须按 API 名/函数签名隔离，论文写明隔离规则。
> 2. **反作弊**：`PreToolUse` hook 全程启用，所有实验臂逐字一致；BaiZe 的 RL 也挂同一套 anti-cheat；必须报告 cheat rate。
> 3. **口径一致**：5-run mean ± std，不得报单次值；158 任务固定集上两系统比较优先用配对检验（McNemar / paired bootstrap）。
> 4. **评测协议冻结项不得改动**（总纲 §2）：158 任务 / Pass@1 / 2500s 超时 / 单 trace 原则 / 5 次独立运行 / `-p 8 -n`。

> 📋 **评测关键资产**（总纲 §3）：
> - 代码生成 driver：`/nasdata/app.e0031982/code/eda_fastmcp/scripts/run_cline_script.sh`
> - 评分：`/nasdata/app.e0031982/code/eda_fastmcp/scripts/run_eval.py`
> - 158-case 数据集：`eda_fastmcp/pyAether-eval/original_dataset/EDA-Eval-PyAether-v20260311.jsonl`
> - `BASE_DIR`：`/nasdata/app.e0031982/code/eda_fastmcp`
> - BaiZe 接入：通过 vLLM/SGLang 暴露 OpenAI-compatible endpoint，`cline auth -p openai -k <KEY> -b <BASE_URL> -m <MODEL_ID>`，换 backbone 成本≈0。

> 🎯 **成功阶梯（预注册 · 先定后测 · 总纲 §4 步骤 4）**：
> | 里程碑 | Pass@1 | 含义 | 先验判断 |
> |:--|:--|:--|:--|
> | 起点 | 36% | MiniCPM5-2B，通用模型，零适配 | ✅ 已实测 |
> | M1 | 50% | 工具协议修好（D1/D2/D6 改善） | 几近必然 |
> | M2 | 65% | + 领域继续预训练 + SFT | 大概率 |
> | M3 | 75% | + RL | 有望，已是强结果 |
> | M4 | 85%+ | 逼近 DeepSeek-V4-Pro | 惊喜级别 |
> 阶梯意义：无论落在哪一档，结论都能成立且都值得发表（落在 M1/M2 则支持「规模非瓶颈」论，与 ZhuLong 互证）。

### 🧭 运维规程 · 2026-10-06（agent 归档 MEMORY + 任务书，常驻）

> 用户裁定：MEMORY + 任务书两样都由 agent 自己滚。
> 判据：两者均 ≤32KB；>40KB = 红线 ⇒ 必须先归档再提交。
> 做法 = 只「搬迁」、不改内容：① 已闭合运维块原文搬入 `run/ARCHIVE_OPERATOR_POSTTRAIN.md`（无则新建）；② 留 1 行指针；🚫 不改小节编号/标题；🚫 不新增/不改写任何指令（本区作者仍是运维）。
> 护栏：搬前 `git pull --rebase --autostash`；只搬「最新活跃块之下」的已闭合块；冲突保留双方；提交用 `posttrain 归档:` 前缀。

## ⚠️ git 同步规则（必读，每次唤醒都要走）

## ══════════════ Stage (ii) 任务定义 ══════════════

你是推进 BaiZe Stage(ii) LLM Post-Training（领域退火 → SFT → RLVR-GRPO → EDA-Eval-PyAether 评测）的自动化 agent（Cline），被唤醒时按 `MEMORY_POSTTRAIN.md` 恢复状态、只推进一步、更新记忆后立刻退出。不 sleep/等待；执行 shell 直接调工具。

### 阶段总览（与论文 `5_llm_posttrain.tex` 对齐）

| 步骤 | 名称 | 论文节 | 依赖 | 状态 |
|:--|:--|:--|:--|:--|
| 0 | 领域退火（Domain Annealing） | §5.1 | pretrain ckpt | ⬜ 等 pretrain |
| 1 | SFT | §5.2 | 退火 ckpt 或 pretrain ckpt + SFT 数据 | ⬜ 等 P0/P1/P2 |
| 2 | RLVR + GRPO（4 臂奖励 R1–R4） | §5.3 | SFT ckpt + 沙盒 | ⬜ 等 SFT |
| 3 | EDA-Eval-PyAether 评测（backbone × harness 网格） | §5.5 | 各阶段 ckpt | ⬜ 等 ckpt |
| — | Anima 协议 + 本地自纠错（部署） | §5.4 | RL ckpt | ⬜ 部署阶段 |

### 当前可做（不依赖 pretrain ckpt，零/低 GPU）

- **P0**：§7.0 诊断清单 D1–D6（从已有 36% 运行的 `final_report.json` 提取，零 GPU）。
- **P1**：数据盘点 + PyAether 语料调研 + 污染隔离规则草案（零/低 GPU）。
- **P2**：三步训练方案书（纯设计，零 GPU）。
- **P3 预备**：训练/评测脚本骨架（零 GPU，只写不跑）。

### 阻塞项（等依赖就绪）

- **正式训练（退火/SFT/RL/评测）** 阻塞于 pretrain S1 收敛 ckpt（ETA≈2026-12-25）。
- **GPU**：post-train 线在 `10.252.32.17`；正式训练的 GPU 待 pretrain 完成或运维协调分卡（见 `GPU29_ALLOC.md`）。P0/P1/P2/P3预备 纯 CPU/IO 在 `.17` 本机跑。

### 红线（违反则整节作废）

1. **污染隔离**（总纲 §5.1）：158 任务的 prompt + 函数签名 + 断言代码绝对不能进任何训练集。
2. **反作弊**（总纲 §5.2）：`PreToolUse` hook 全程启用；RL 挂同一套 anti-cheat；报告 cheat rate。
3. **口径一致**（总纲 §5.3）：5-run mean ± std；配对检验；引用 ZhuLong 数字前确认口径。
4. **评测协议冻结**（总纲 §2）：158 任务 / Pass@1 / 2500s / 单 trace / 5-run / `-p 8 -n` 不得改动。
5. **预注册**：成功阶梯 M1–M4 + 判定阈值先定后测，避免事后合理化。

### 与他线边界

- **pretrain 线**：提供 base ckpt；post-train 从其收敛 ckpt resume。不 kill pretrain 训练。
- **data 线**：提供 SFT/退火语料的分词镜像；PyAether 语料若需新分词，提需求给 data 线或自行分词（避免重 I/O 撞训练）。
- **harness 线**：提供评测 driver / 评分脚本 / 158-case 数据集的接入方式；post-train 评测复用同一套，只换 backbone。
- **vision 线**：独立，post-train（纯文本）不与 vision 交叉；Stage(iv) MLLM 对齐是另一阶段。

---

> ⚠️ 本文件为只读指令文件，agent 禁止修改本文件。所有运行时状态写入 `MEMORY_POSTTRAIN.md`、`EXPERIMENTS_POSTTRAIN.md` 和 `daily-memories-posttrain/`。
