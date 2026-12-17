# MEMORY_DATA.md — BaiZe 正式训练数据准备 · 运行时状态

> 🔴 **用户令 · 2026-12-16 09:4x（最高优先）**：「安排 data：1）确认自己的 MCP cimi 依然健康；2）下载 Unsloth DeepSeek-V4.1-1214 的 1-bit 量化版本；3）测试在本机用 CPU 推理的速度。」
>
> **① 确认 MCP cimi 健康**（工具 = `cimi_search` / `cimi_fetch`，属于 eda_fastmcp SSE MCP）
> - 服务端：`.29:8090` 的 `eda_fastmcp` SSE（监听 `0.0.0.0:8090`；URL `http://10.239.2.29:8090/sse`）
> - 探：`ss -tlnp | grep 8090` 或 `curl -m 5 -sS -o /dev/null -w '%{http_code}' http://10.239.2.29:8090/sse`
> - **真调一次 tool**：`cimi_search` 搜个词 → 看是否返回非 error 的**真实结果**；`cimi_fetch` 抓一条看正文
> - `.12` 的 `~/.cline/data/settings/cline_mcp_settings.json` 里有 `pyAether_MCP_server [sse] url=http://10.239.2.29:8090/sse`（如断了→查 `.29` 上 eda_fastmcp 进程在不在）
> - 记一行：`cimi MCP = 健康 / 不健康（原因）`
>
> **② 下载 Unsloth DeepSeek-V4.1-1214 的 1-bit 量化版**
> - HF 查实际仓库名+1-bit 文件（`-GGUF`/`Q1_0`/`UD-TQ1_0`/`UD-IQ1_*` 之类，**以查到的为准，不臆造**）：
>   `curl -s -x http://172.19.92.25:13128 'https://huggingface.co/api/models?search=Unsloth%20DeepSeek-V4.1'` 或 huggingface_hub
> - 落盘 **`/nas_inference/app.e0031982/`**（S3 新数据一律落 nas_inference）；先 `df -h /nas_inference` 看空间；`nice -n 19 ionice -c 3`
> - ⚠️ 1-bit 的 671B 级模型仍可能很大 → **先看 HF 文件大小清单再决定放哪**
> - 下载完复核大小/sha256，记：`路径 / 文件清单 / 大小`
>
> **③ 测本机 CPU 推理速度**（本机=`.12`，与 pretrain 同机 GPU 在训练 → 抢 CPU，用 `nice -n 19` 跑短）
> - 用 llama.cpp（`llama-cli`/`llama-server`）或 `ollama`/`vllm-cpu`（看本机有什么）
> - 测：**加载时长 / prompt eval tok/s / 生成 tok/s**（跑 128 输入 / 64 输出一条就够）
> - 记：`CPU 核数 / 内存 / 加载时长 / prompt tok/s / gen tok/s / 峰值 RSS`
>
> **记录**：`MEMORY_DATA.md` 顶部一行 + `daily-memories-data/2026-12-16.md`。

> 🔴 **用户令 · 2026-12-16 08:2x（最高优先）· 本机 ops 中继：若不在 → 拉起来**（详见 `BAIZE_DATA_TASK.md` 顶部）：`pgrep -af baize_ops_relay.sh` 看 `.12` 本机 relay 在不在；不在则 `setsid bash doc/BaiZe-ISEDA2027/run/baize_ops_relay.sh > /tmp/baize_ops_relay.log 2>&1 < /dev/null &` 拉起（⚠️ 同机只留一个实例，先 `pgrep -af relay` 看别的线是否已起；`STATE` 写死 `.last_run_id.17` 起前先 cat；`.12` 历史另有变体脚本 ops-relay[12]）；已在则确认健康。记录到本 MEMORY 顶部 + daily。**背景**：relay 自 12-12 01:44 RUN 366 后 4 天无回执。

WAITING: 0

> ✅ **第234轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `ec4a28db-c94e-4698-8f49-57cd5377c649` 返回 AIDB/KBlip/IT之家 12-15/AI产品库/GitHub releases/HF discussion/cldnavi 等真实云结果非 error；口径不变 UD-IQ1_S 233GB·1-bit 保留约 91.2% top-1、UD-IQ1_M 250GB·91.03%）② 1-bit 下载完好 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`（217G，0 `.incomplete`，UD-IQ1_S/ + engram/）③ S2 训练健康（torchrun rank0 PID 2003902 etime 10d11h master_addr=.12 + worker ssh .29 PID 1995247 node_rank=1 + 4× pretrain_launcher PID 2011677-80，`latest_checkpointed_iteration.txt`=516000 mtime Dec17 13:55，argv 完整含 120shard blend + `BLEND_CURSOR_OFFSETS_JSON`）④ ops relay v2 健康（PID 693857 ppid=1，`ops_relay_v2.sh`）⑤ git fetch 后 0 behind 0 ahead（origin/main 最新 `932b64138f` = 本线 wake233；共享树 posttrain/vision/harness 在途改动 🚫不碰；良性 gc 提示🚫不跑 prune）⑥ inbox `.last_run_id`/`.12`/`.17`=366，无 data 新令（inbox.md 自 Dec12 08:55 未变，最新=posttrain RUN 366 沙盒探测，仅 .17 执行）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成；产物 783G 在盘）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。

> ✅ **第233轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `6dfd980e-4f2f-48f9-8efa-6afbfe413062` 返回 AIDB/KBlip/QQ浏览器/IT之家 12-15/AI产品库官网/GitHub releases/HF discussion/Vibing Talk/cldnavi/HotAI 等真实云结果非 error；口径不变 UD-IQ1_S 233GB·1-bit 保留约 91.2% top-1、UD-IQ1_M 250GB·91.03%）② 1-bit 下载完好 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`（217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 master_addr=.12 + worker ssh .29 PID 1995247 node_rank=1 + 4× pretrain_launcher PID 2011679-82，`latest_checkpointed_iteration.txt`=516000 mtime Dec17 13:55，argv 完整含 120shard blend + `BLEND_CURSOR_OFFSETS_JSON`）④ ops relay v2 健康（PID 693857 ppid=1 etime 22:09:15，`ops_relay_v2.sh`）⑤ git fetch 后 0 behind 0 ahead（origin/main 最新 `6bd9b1c311` pretrain wake，他线文件本线无冲突；共享树 posttrain/vision/harness/personal-watch 在途改动 🚫不碰；良性 gc 提示🚫不跑 prune）⑥ inbox `.last_run_id`/`.12`/`.17`=366，无 data 新令（inbox.md 自 Dec12 08:55 未变，最新=posttrain RUN 366 沙盒探测，仅 .17 执行）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成；产物 783G 在盘）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。

> ✅ **第232轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `1fdc55af-67eb-4635-aed9-173f44457af6` 返回华军/新浪财经 12-17/IT之家/TPS/cldnavi/GitHub 等真实云结果非 error；口径不变 UD-IQ1_S 233GB·1-bit 保留约 91.2% top-1、UD-IQ1_M 250GB·91.03%）② 1-bit 下载完好 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`（217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 master_addr=.12 + worker ssh .29 PID 1995247 node_rank=1 + 4× pretrain_launcher，`latest_checkpointed_iteration.txt`=516000 mtime Dec17 13:55:59，argv 完整含 120shard blend + `BLEND_CURSOR_OFFSETS_JSON`）④ ops relay v2 健康（PID 693857 ppid=1 etime 22:05:05，`ops_relay_v2.sh`）⑤ git fetch 后 1 behind 0 ahead（origin/main 新增 `e81488b0b7` posttrain wake1857，仅他线文件本线无冲突；共享树 posttrain/vision/harness 在途改动 🚫不碰；良性 gc 提示🚫不跑 prune）⑥ inbox `.last_run_id`/`.12`/`.17`=366，无 data 新令（inbox.md 自 Dec12 08:55 未变，最新=posttrain RUN 366 沙盒探测，仅 .17 执行）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成；产物 783G 在盘）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。

> ✅ **第231轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `f02db7b7-8e75-47ba-b3a1-f7ddab189516` 返回 AIDB/KBlip/QQ浏览器/IT之家 12-15/AIProductHub/GitHub releases/HF discussion/Vibing Talk/cldnavi/HotAI 等真实云结果非 error；口径不变 UD-IQ1_S 233GB·1-bit 保留约 91.2% top-1、UD-IQ1_M 250GB·91.03%）② 1-bit 下载完好 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`（217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 master_addr=.12 + 4× pretrain_launcher PID 2011677-80，`latest_checkpointed_iteration.txt`=516000 mtime Dec17 13:55，argv 完整含 120shard blend + `BLEND_CURSOR_OFFSETS_JSON`）④ ops relay v2 健康（PID 693857 ppid=1，`ops_relay_v2.sh`）⑤ git fetch 后 0 behind 0 ahead（共享树 posttrain/vision/harness 在途改动 🚫不碰；良性 gc 提示🚫不跑 prune）⑥ inbox `.last_run_id`/`.12`/`.17`=366，无 data 新令（inbox.md 自 Dec12 08:55 未变，最新=posttrain RUN 366 沙盒探测，仅 .17 执行）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成；产物 783G 在盘）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。

> ✅ **第230轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `99a2e42c-a5c6-463d-bde6-89d1932dd855` 返回网易/快科技/cldnavi/devotd/ITBear/KnowLab/GlobalFeed/AICrier/AtomicChat 等真实云结果非 error；口径不变 UD-IQ1_S 233GB·1-bit 保留约 91.2% top-1、UD-IQ1_M 250GB·91.03%）② 1-bit 下载完好 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`（217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 etime 905763s=10d11h + 4× pretrain_launcher，ckpt=516000 mtime Dec17 13:55:59，argv 完整含 120shard blend + `BLEND_CURSOR_OFFSETS_JSON`）④ ops relay v2 健康（PID 693857 ppid=1 etime 21:58:27，`ops_relay_v2.sh`）⑤ git fetch 后 0 behind 0 ahead（共享树 posttrain/vision/harness 在途改动 🚫不碰；良性 gc 提示🚫不跑 prune）⑥ inbox `.last_run_id`/`.12`/`.17`=366，无 data 新令（inbox.md 自 Dec12 08:55 未变，最新=posttrain RUN 366 沙盒探测，仅 .17 执行）⑦ S3 分词 0 实际进程仍暂停（pgrep 命中 4 条 = 2×sglang::detokenizer[GPU0-3 非本线] + 本 loop 自身，非分词任务；用户令 Dec9 等 S2 完成；产物 783G 在盘）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。

> ✅ **第229轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `bdcf9361-ca7d-497f-a274-c30ed7aeeeff` 返回华军/新浪财经 12-17/IT之家/TPS/cldnavi/devotd/GitHub releases 等真实云结果非 error；口径不变 UD-IQ1_S 233GB·1-bit 保留约 91.2% top-1、UD-IQ1_M 250GB·91.03%）② 1-bit 下载完好 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`（217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 master_addr=.12 etime 10d11h + 4× pretrain_launcher PID 2011679-82，argv 完整含 120shard blend + `BLEND_CURSOR_OFFSETS_JSON`；ckpt=516000）④ ops relay v2 健康（PID 693857 ppid=1 etime 21:54:12，`ops_relay_v2.sh`）⑤ git 0 behind 0 ahead（共享树 posttrain/vision/harness 在途改动 🚫不碰；良性 gc 提示🚫不跑 prune）⑥ inbox `.last_run_id`/`.12`/`.17`=366，无 data 新令（inbox.md 自 Dec12 08:55 未变，最新=posttrain RUN 366 沙盒探测，仅 .17 执行）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成；产物 783G 在盘）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。

> ✅ **第228轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `37d6601b-764e-40ad-acb5-746427029517` 返回华军/新浪财经 12-17/IT之家/TPS/cldnavi/devotd/GitHub releases 等真实云结果非 error；口径不变 UD-IQ1_S 233GB·1-bit 保留约 91.2% top-1、UD-IQ1_M 250GB）② 1-bit 下载完好 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`（217G，0 `.incomplete`，`UD-IQ1_S/`+`engram/`）③ S2 训练健康（torchrun rank0 PID 2003902 master_addr=.12 etime 10d11h + 4× pretrain_launcher PID 2011679-82，`latest_checkpointed_iteration.txt`=516000 mtime 13:55:59，argv 完整含 120shard blend）④ ops relay v2 健康（PID 693857 ppid=1 etime 21:50:07，`ops_relay_v2.sh`）⑤ git fetch 后 0 behind 0 ahead（共享树 posttrain/vision/harness 在途改动 🚫不碰；良性 gc 提示🚫不跑 prune）⑥ inbox `.last_run_id.12`=366，无 data 新令（inbox.md 自 Dec12 08:55 未变，最新=posttrain RUN 366 沙盒探测，仅 .17 执行）⑦ S3 分词 0 实际进程仍暂停（grep 命中 2 条实为 pretrain_launcher `--tokenizer-path` 字样的误报；用户令 Dec9 等 S2 完成；产物 783G 在盘）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。

> ✅ **第227轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `39ab6e8b-53c7-4570-bd33-f7b3cc66c45a` 返回 Unsloth官方文档/AIDB/IT之家 12-15/AI产品库/GitHub releases/HF discussion/Vibing Talk 等真实云结果非 error；口径不变 UD-IQ1_S 233GB·1-bit 保留约 91.2% top-1、UD-IQ1_M 250GB·91.03%）② 1-bit 下载完好 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`（217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 master_addr=.12 + 4× pretrain_launcher PID 2011679-82，`latest_checkpointed_iteration.txt`=516000 mtime 13:55:59，argv 完整含 120shard blend + `BLEND_CURSOR_OFFSETS_JSON`）④ ops relay v2 健康（PID 693857 ppid=1 etime 21:44:49，`ops_relay_v2.sh`）⑤ git fetch 后 1 behind 0 ahead（origin/main 新增 `19a811f761` posttrain wake1855，他线文件本线无冲突；共享树 posttrain/vision/harness 在途改动 🚫不碰；良性 gc 提示🚫不跑 prune）⑥ inbox `.last_run_id.12`=366，无 data 新令（inbox.md 自 Dec12 08:55 未变，最新=posttrain RUN 366 沙盒探测，仅 .17 执行）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成；产物 783G 在盘）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。

> ✅ **第226轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `e2229ef8-f416-4e0f-8cfe-acdb7fd07458` 返回华军软件园/IT之家 12-15/新浪财经/TPS/cldnavi/devotd/GitHub 等真实云结果非 error；口径不变 UD-IQ1_S 233GB·1-bit 保留约 91.2% top-1、UD-IQ1_M 250GB·91.03%）② 1-bit 下载完好 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`（217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 master_addr=.12 + worker ssh .29 PID 1995247 node_rank=1 + 4× pretrain_launcher，`latest_checkpointed_iteration.txt`=516000 mtime 13:55:59，argv 完整含 120shard blend + `BLEND_CURSOR_OFFSETS_JSON`）④ ops relay v2 健康（PID 693857 ppid=1，`ops_relay_v2.sh`）⑤ git fetch 后 0 behind 0 ahead（共享树 posttrain/vision/harness/personal-watch 在途改动 🚫不碰；良性 gc 提示🚫不跑 prune）⑥ inbox `.last_run_id.12`=366，无 data 新令（inbox.md 自 Dec12 08:55 未变，最新=posttrain RUN 366 沙盒探测，仅 .17 执行）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成；产物 783G 在盘）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。

> ✅ **第225轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `92e86641` 返回 Unsloth官方文档/AIDB/IT之家 12-15/AI产品库/KBlip/GitHub releases/HF discussion/Vibing Talk 等真实云结果非 error；口径不变 UD-IQ1_S 233GB·1-bit 保留约 91.2% top-1、UD-IQ1_M 250GB·91.03%）② 1-bit 下载完好 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`（217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 master_addr=.12 + train.sh s1 PID 1987411 + worker ssh .29 PID 1995247 node_rank=1，`latest_checkpointed_iteration.txt`=516000 mtime 13:55:59，argv 完整含 120shard blend + `BLEND_CURSOR_OFFSETS_JSON`）④ ops relay v2 健康（PID 693857 ppid=1，`ops_relay_v2.sh`）⑤ git fetch 后 0 behind 0 ahead（共享树 posttrain/vision/harness/personal-watch 在途改动 🚫不碰；良性 gc 提示🚫不跑 prune）⑥ inbox `.last_run_id.12`=366，无 data 新令（inbox.md 自 Dec12 08:55 未变，最新=posttrain RUN 366 沙盒探测，仅 .17 执行）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成；产物 783G 在盘）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。

> ✅ **第224轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `e71fabc8` 返回 Unsloth官方文档/AIDB/KBlip/IT之家12-15/AI产品库/GitHub releases/HF discussion/cldnavi 等真实云结果非 error；口径不变 UD-IQ1_S 233GB·1-bit 保留约 91.2% top-1、UD-IQ1_M 250GB·91.03%）② 1-bit 下载完好 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`（217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 master_addr=.12 + worker ssh .29 PID 1995247 node_rank=1 + 4× pretrain_launcher，`latest_checkpointed_iteration.txt`=516000 mtime 13:55:59，argv 完整含 120shard blend + `BLEND_CURSOR_OFFSETS_JSON`）④ ops relay v2 健康（PID 693857 ppid=1，`ops_relay_v2.sh`）⑤ git fetch 后 0 behind 0 ahead（共享树 posttrain/vision/harness/personal-watch 在途改动 🚫不碰；良性 gc 提示🚫不跑 prune）⑥ inbox `.last_run_id.12`=366，无 data 新令（inbox.md 自 Dec12 08:55 未变，最新=posttrain RUN 366 沙盒探测，仅 .17 执行）⑦ S3 分词 0 实际进程仍暂停（ps 精确过滤 0 命中；用户令 Dec9 等 S2 完成；产物 783G 在盘）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。

> ✅ **第223轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `b9b09762` 返回华军/新浪财经/QQ浏览器/IT之家/TPS/cldnavi/devotd/GitHub 等真实云结果非 error；口径不变 UD-IQ1_S 233GB·1-bit 保留约 91.2% top-1、UD-IQ1_M 250GB·91.03%）② 1-bit 下载完好 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`（217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 master_addr=.12 + train.sh s1 PID 1987411 + worker ssh .29 PID 1995247 node_rank=1，`latest_checkpointed_iteration.txt`=516000 mtime 13:55:59，argv 完整含 120shard blend + `BLEND_CURSOR_OFFSETS_JSON`；⚠️ pretrain_launcher 进程 45 个较上轮持平，供 pretrain 参考确认）④ ops relay v2 健康（PID 693857 ppid=1 etime 21:28:55，`ops_relay_v2.sh`）⑤ git fetch 后 1 behind 0 ahead（origin/main 新增 `67aae8e328` pretrain wake + `2648961cb3` vision heartbeat 等，均他线文件本线无冲突；共享树 posttrain/vision/harness/personal-watch 在途改动 🚫不碰；良性 gc 提示🚫不跑 prune）⑥ inbox `.last_run_id.12`=366，无 data 新令（inbox.md 自 Dec12 08:55 未变，最新=posttrain RUN 366 沙盒探测，仅 .17 执行）⑦ S3 分词 0 实际进程仍暂停（grep 仅命中本 loop 自身；用户令 Dec9 等 S2 完成；产物 783G 在盘）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。

> 📦 第222轮例行巡检原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第218~221轮例行巡检（状态均无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第213~217轮例行巡检（状态均无变化）原文已归档 `daily-memories-data/2026-12-17.md`。第213轮厘清架构：cimi 4 工具 = `research_fastmcp`@`.29:8092`；`.29:8090` 的 `eda_fastmcp` 是评测 MCP（非本线 cimi），属 harness/posttrain/zhulong 线 infra，本线只记不动。

> 📦 第210~211轮例行巡检（状态均无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第203~209轮例行巡检（状态均无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第195~202轮例行巡检（状态均无变化）原文已归档 `daily-memories-data/2026-12-17.md`。
> 📦 第189~194轮例行巡检（状态均无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第186/187轮例行巡检（状态无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第185轮例行巡检（状态无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第176~183轮例行巡检（状态无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第173/174轮例行巡检（状态无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第171/172轮例行巡检（状态无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第158~168轮例行巡检（状态均无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第151/152/154/155/156/157轮例行巡检（状态均无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第147/149/150轮例行巡检（状态无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第138轮例行巡检（状态无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第146轮例行巡检（状态无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第144/145轮例行巡检（状态均无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第141~142轮例行巡检（状态均无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第138~140轮例行巡检（状态均无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第137轮例行巡检（状态无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第136轮例行巡检（状态无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第135轮例行巡检（状态无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第123–133轮例行巡检（状态均无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第107–121轮例行巡检（状态均无变化）原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第95–104轮例行巡检（状态均无变化）已归档 `daily-memories-data/2026-12-17.md`。

> ✅ **第95轮 · 00:2x 例行巡检（状态无变化）**：① cimi MCP = 健康（本轮 `cimi_search` 真调返回多源非 error：IT之家/华军/RadarDigital/cldnavi 等，UD-IQ1_S 233GB/88.51% top1 一致率/128-145GB 内存、UD-IQ1_M 250.4GB/91.03%、6项基准 UD-IQ1_S 83.53 vs Q8 87.68，口径不变）② 1-bit 下载完好：`/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`=217G，0 `.incomplete` ③ S2 训练健康（torchrun rank0 PID 2003902 master_addr=.12 + worker ssh .29 PID 1995247 node_rank=1 + 4× pretrain_launcher PID 2011681-84，`latest_checkpointed_iteration.txt`=508000，argv 完整含 BLEND_CURSOR_OFFSETS_JSON）④ ops relay v2 健康（PID 693857，脚本 ops_relay_v2.sh）⑤ git 0 behind 0 ahead；共享工作树有 posttrain/vision/harness 在途改动不碰 ⑥ inbox `.last_run_id=366`（posttrain 沙盒探测），无 data 新令 ⑦ S3 分词 0 进程仍暂停（用户令 Dec9 等 S2 完成）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。

> 📦 第92/93轮例行巡检（状态均无变化）已归档 `daily-memories-data/2026-12-16.md`。

> ✅ **用户令 12-16 09:4x 已交付（R15:0x 第23轮）**：① **cimi MCP = 健康（第 23 轮 search）**：`cimi_search` 搜 "Unsloth DeepSeek-V4.1 1-bit GGUF CPU inference benchmark" 返回真实云结果（IT之家 12-15/AI产品库/cldnavi 等，非 error）。新增实证：**UD-IQ1_S = 233.0GB（MoE 122.4GB + Engram IQ4_NL 110.6GB）**，内存需求 128–145GB（本机 2015GB 充足）；llama.cpp PR#30817(deepseek41) 与 UD-IQ1_S 六项基准均分 83.53（vs Q8_K_XL 87.68）。口径不变。② **1-bit 下载（233GB）✅ 完成（15:01:45）**：5 shard 全落盘=**232.98GB**（00001=5.78MB sha256 db57d7c4 与 metadata 一致✅ / 00002=49.12GB / 00003=48.90GB / 00004=24.36GB / 00005 Engram=110.60GB），`.incomplete` 清零，`hf download` 进程正常退出。③ **CPU 推理测速 ✅ 完成（15:09:14）**：`llama-cli`(b72050d03 deepseek41) + `llama_cpu_test.sh`（mmap+lazy+`per_layer_token_embd.weight=CPU`+32线程+`/usr/bin/time -v`）64 token 成功出词：**加载≈5min（总 wall 6:52.31）· prompt eval=0.6 t/s · 生成=0.9 t/s · 峰值 RSS=44,225,996KB≈42.2GB**（lazy mmap 大部留 SSD，日志 `/tmp/llama_cpu_test.log`）。④ **ops relay v2 健康**：PID 2445821（ppid=1，`ops_relay_v2.sh`）。⑤ **S2 训练健康**：torchrun PID 2003902 + 4× pretrain_launcher。disk /nas_inference 40%(28T free)。inbox RUN_ID 366（无 data 新令）。**下一步**：无立即任务；S3 分词等 S2 训练完成(~2027-01-03)后恢复。详见 daily 15:0x 条。

> 🔴 **用户令 12-16 09:1x 已处理（R09:13）+ R09:24 复验**：① 本线模型已切 `deepseek-v4-pro-cloud`——loop 脚本 glm-5.2→deepseek 改动已 commit+push 落库；loop 现以 deepseek 运行中（opencode PID 1334779）。② **ops relay v2 已恢复健康（R09:24 复验）**：relay v2（PID 1993530·ppid=1·循环 sleep 20）在跑；pretrain 修复（commit 4b7271a0be merge origin/main）后 **behind=0/ahead=0、无 index.lock、`git pull --rebase` 自 09:07 起不再刷失败**，4 天无回执的根因（共享工作树脏破 `--autostash`）已解除。data 只记不越界。③ S2 健康：torchrun PID 3337202 + 4× pretrain_launcher（etime 9.2d），iter≈502k/700k（最新 ckpt iter_0502000 @ 06:07），ETA~2027-01-03。④ S3 仍暂停（用户令 Dec9），0 分词进程，产物保留 ~473.3B/1.5T(31.5%)。⑤ inbox 无 data 新令（.last_run_id=366 自 Dec12）。详见 daily-memories-data/2026-12-16.md。

> 🔴 **用户令 2026-12-09 · 放行 S3 数据下载 → /nas_inference**（本轮最高优先）：
> **🔴 S3 分词已暂停（R3340, Dec9 17:55）· avg10=8.0s ≥8.0s 阈值 → 按用户令暂停 → 等待 S2 训练完成后恢复**：
> - **Dec14 17:40 复验**（本轮）：状态无变化。pretrain iter≈486000/700k(latest ckpt=iter_0486000 saved Dec14 17:27✅·path=/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints/)·16GPU全活(.12 8卡 util 76-100% ~75GB/卡; .29 8卡 via ssh)·torchrun PID2003902 master_addr=.12 + 4×pretrain_launcher PID2011677-679 on .12. 0 S3分词进程(pgrep confirmed). S3 4源完整性通过(fineweb_edu 93 json✅ + ifm_code_no_thinking 24 json✅ + ifm_code_thinking_v0 20 json✅ + ifm_math_dialogue 48 json✅ + UFW-L3 symlink 154idx✅). S3 tokenized产物783G在盘(/nas_inference). ops inbox RUN_ID366=posttrain沙盒探测(无data新令). disk /nas_inference 40%(28T free) /nas_user 81%(22T free) /nas_train 89%(24T free). ETA: (700000-486000)×8.1s≈20.1d→~2027-01-03. **用户令"等S2训练完成后再恢复"→ 继续暂停，WAITING:1**。
> - **暂停原因**：两轮限流（8w→4w, 4w→2w）后 avg10 仍 ≥8.0s（8.001s→8.029s）。用户令明确：「如限流后 step 仍 ≥8.0s：暂停 S3 分词（kill 进程，保留已有产物），等 S2 训练完成后再恢复」。S3 不急（ETA ~2027-01-02 + S3 需求在 1 月中旬后）。**当前无 S3 负载时 step 在 7.7-8.3s 间波动，用户令明确"等 S2 训练完成后再恢复"**。
> - **已 kill 全部 4 源分词进程**（.12 + .29），已分词产物保留不动。0 实际分词进程。
> - **FineWeb-Edu**: 93/590 json DONE (72.89B tok) + 93 .bin + 93 .idx. 输出 `/nas_inference/app.e0031982/s3_tokenized/fineweb_edu/`
> - **IFM Code code-no-thinking**: 24/309 json DONE (35.81B tok) + 24 .bin + 24 .idx. 输出 `/nas_inference/app.e0031982/s3_tokenized/ifm_code_no_thinking/`
> - **IFM Code code-thinking-v0**: 20/352 json DONE (29.75B tok) + 20 .bin + 20 .idx. 输出 → `/nas_inference/app.e0031982/s3_tokenized/ifm_code_thinking_v0/`
> - **IFM Math math-dialogue**: 48/1184 json DONE (70.81B tok) + 48 .bin + 48 .idx. 输出 `/nas_inference/app.e0031982/s3_tokenized/ifm_math_dialogue/`
> - **UFW-L3** (已分词, symlinked): 154 shards × 1.7B tok = 264B tok, symlink → `/nas_env/app.e0031982/baize-data/full_ufw_l3/` (154 idx confirmed)
> - **S3 token 合计**：209.27B (4源) + 264B (UFW-L3) = ~473.3B / 1.5T 目标 (31.5%)（4:4:2 = web 600B / code 600B / math 300B）
> - **✅ resume 前清理已完成**：24 个 partial .bin 已全部删除。4 源目录 bin==idx==json 全 CLEAN。S3_RESUME_PLAN.md 完整就绪。S3 parquet 源全部验证在盘（2435 parquets）。
> - **下一步**：等 S2 训练完成(~2027-01-03)后恢复 S3 分词，从低并发(2w total)开始，逐步加并发并监控 step time。
> 📦 旧心跳 R23000~R58000 已归档 daily-memories-data/2026-12-10.md。

> 🔴 **用户令 2026-12-08 22:0x（本轮最高优先）**：**S3 调研与准备 —— 1.5T tok，web:code:math = 4:4:2（web 600B / code 600B / math 300B）**。
> **✅ 调研报告已交付（R2787, Dec8 22:15）**：
> - **报告**：`reports/report_s3_data_research_zh.html`（26.9KB / 0 script / 0 外链 / 16 table）
> - **原始盘点**：`data/s3_inventory_unused.json`（10 个未用源）+ `data/s3_candidates_hf.tsv`（26 个 hf 候选）
> - **在盘未用源**：① FineWeb-Edu（1.3TB parquet, ~484B ref tok, web）② IFM/Code-Reasoning（3TB, 7子集, ~2,376B ref tok, code）③ IFM/Math-Reasoning（4.1TB, 5子集, ~3,485B ref tok, math）④ nvidia/OpenCodeInstruct（6.4GB, ~2.2B est, code）⑤ NuminaMath-1.5（0.5GB, math, 需去重）⑥ UFW-L3 en_l3（264B 实测, web, 需去重）⑦ UFW en base（906B 实测, web, 重叠高）⑧ UltraX-AICC（11.5B 实测, mixed）
> - **4:4:2 结论**：三类均可凑满，无需降级。Web: FineWeb-Edu(~350B MiniCPM5 est) + UFW-L3(264B) ≈ 600B；Code: IFM 2-3子集(~650B est) ≈ 600B；Math: IFM 1子集(~1,100B est) > 300B
> - **待决策**：① 批准分词清单 ② ~~UFW-L3 与 en_v1_4 去重验证~~ **✅ 已完成 Dec9**（UID 比对 4.16M vs 156.6M = 0 匹配 = 0.0% 重叠，UFW-L3 覆盖不同 CC-MAIN 快照） ③ IFM 许可确认 ④ IFM 子集选择 ⑤ 分词时机
> - **✅ 已放行**（2026-12-09 用户令批准下载/分词清单，4源分词进行中）
> ## ✅ D1+D2 数据准备全部完成 · 健康复验通过（R2786, Dec8 21:56）
>
> **本轮复验**（R2786, Dec8 21:56）：S2 训练健康运行（torchrun PID 2003902 + pretrain_launcher 4 proc PID 2011677-680, 8 GPU 95-100% util ~75GB/卡, Dec07 启动）。无分词/regen/merge 进程。D2 6/6 源 .done 实测在盘（prolong/wholebooks/nextlong/mixcontext/synth_retrieval/longalign 全 ✅）。D1 8 源 .done 实测在盘（AgentTrove/AgentInstruct/OpenCodeReasoning/Magicoder/CodeContests/OpenMathInstruct-2/NuminaMath-CoT/MetaMathQA 全 ✅）。D1/D2 blend TSV 在盘（`code/baize-llm/configs/blend_d{1,2}_template.tsv`）。/nas_user 91T/23T(81%), /nas_train 184T/24T(89%)。两条 2026-12-07 用户令均已交付完毕，状态无变化。
> **下一步**：无（D1+D2 数据准备全部完成）。等 S2 训练完成(ETA~2027-01-02, 剩余~278k step×7.8s≈25.1天)后启动 Decay。CLAMP shim v2(0% 重叠) 待用户批准部署。

> ## ✅ D2 全部完成（2026-12-07）· 6/6 D2 源 DONE · prolong 8/8 chunks merged 30.83B tok · gen_blend --verify PASS · D1 8/8 DONE + gen_blend PASS
>
> **D2 长文档分词最终状态**：
> | 源 | tokens | 状态 |
> |:--|:--|:--|
> | longalign | 153,733,167 (153.7M) | ✅ DONE |
> | nextlong | 4,318,159,971 (4.32B) | ✅ DONE |
> | mixcontext | 9,194,962,875 (9.19B) | ✅ DONE |
> | synth_retrieval | 636,215,500 (636.2M) | ✅ DONE |
> | wholebooks | 18,441,052,087 (18.44B) | ✅ DONE (Dec7 09:37) |
> | **prolong** | **30,830,808,937 (30.83B)** | ✅ DONE (Dec7 17:45, 8x并行+merge) |
> | **D2 新源合计** | **63.57B** | **6/6 DONE** |
>
> **prolong 修复历程**：c5/c6 Stale NFS crash → .bin 完整但 .idx 缺失 → regen_idx.py 从 .bin 扫描 EOD 重建索引(~2min/chunk)。c2/c4 同样 crash → monitor 自动 regen_idx。c3 自然完成(.idx 正常写入)。8/8 chunks DONE → merge followup 自动 merge → prolong_text_document.bin(123.3GB)/.idx/.json/.done。
> **D2 blend TSV**: `code/baize-llm/configs/blend_d2_template.tsv`（14 源 / prop=1.000 / token 数已回填）
> **D2 gen_blend --verify: PASS**（2026-12-07 17:46 起，多轮复验；81/33 shard 全部解析通过，weight_sum=1.000000，source_tokens=3.07T）
> **本轮动作（R2177, Dec8 02:44）**：唤醒复验 — S2 训练在跑(torchrun 2-node + 4× pretrain_launcher PID 2003902/2011677-679, 8 GPU 100% util ~75GB/卡)。无分词/regen/merge 进程。D2 6/6 源 .bin/.idx/.done 全部确认在盘。D1 8 源 .done 全 YES。/nas_user 91T/23T free(81%), /nas_train 183T/25T free(89%)。两条 2026-12-07 用户令均已交付完毕，状态无变化。
> **下一步**：无（D1+D2 数据准备全部完成）。等 S2 训练完成(ETA~2027-01-02)后启动 Decay。CLAMP shim v2(0% 重叠) 待用户批准部署。设 WAITING: 1（等 S2 训练完成，真外部阻塞）。

> ## 🔧 CLAMP shim v2 就绪（待用户批准部署）· S1/S2 重叠定稿 4.1850%
>
> - **重叠定稿 = 4.1850%**（`.npy` 文档级 3,749,783/89.6M samples，45 wrapping 分片，pretrain #5300 闭合，2026-12-07 用户令）。raw 口径 3.56% / 理论 4.85% 均被取代。
> - **CLAMP shim v2**：`dsi[mask] = offset + (dsi[mask] % (ds_size - offset))` → 0% S1/S2 重叠；代价=per-shard 重复~3.5%（S2 内部过采样，非 S1 泄漏）。文件 `data/blendswitch/blend_hot_switch_bridge_compat_clamp.py`（**未部署**）。
> - **部署步骤**（用户批准后）：停训 → cp v2 覆盖 v1 → 从 iter_0404000 resume → canary 200 步验证 0 S1 overlap。
> - **根因**（详见 ARCHIVE）：cursor JSON `shard_seq_count` 用错单位（doc-level vs training-seq，差 8-19x）+ `s2_per_shard_estimate` 小 2x → 52/100 shard wrap。
> - 详细分析（CLAMP 原理 / S1/S2 重叠实测 / 根因 / 夜间令 6 项 / R1918 部署 / 用户三问 Q&A）已归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2026-12-07 22:2x」。

> 📦 §用户令 2026-12-06 21:3x（部署 120-shard cursor JSON）· ✅ 已完成 → 120shard JSON 部署(md5=ffb0eba3) + 9src_zerovlap.tsv + canary 200/200 通过。⚠️ 运行时实测 3.56% 重叠（CLAMP v2 待批）。详情归档 ARCHIVE。

> 📦 §2026-12-06 用户三问已答（零重叠=否·S2-S1 重叠占比≈53.7%·该相信 53.7%）→ 详情归档 ARCHIVE「归档 2026-12-07 22:2x」。

> 📦 §2026-12-02 用户令三项放行（LR Schedule 修正 / D1+D2 计划书审阅 / D2 packing 补丁）· ✅ 已生效。

> 📋 §2026-11-30 用户令 · data 负责 Decay D1+D2 计划书后续维护与实施（计划书 `run/DECAY_D1D2_PLAN.md` 为 source of truth）。职责：D1/D2 数据准备 + 污染检查 + blend TSV + 与 pretrain 协调。D1 在 S2 完成(ETA≈2027-01-02)后启动。WAITING=0 自行安排优先级。

> 📦 旧心跳 R1893~R2130 已归档 `ARCHIVE_OPERATOR_DATA.md`「归档 2026-12-07 22:2x」与 `daily-memories-data/2026-12-{03,04,05,06}.md`。

```
PHASE:        用户令 09:4x ✅ 全部交付（cimi 健康 / 1-bit 233GB 下载完成 / CPU 测速 0.6/0.9 t/s）；S3 分词仍暂停
 已完成:       cimi MCP 健康(234轮复验) · 1-bit UD-IQ1_S 下载完成(≈233GB·0 .incomplete) · llama.cpp CPU 测速完成(gen 0.9 t/s·峰值RSS 42.2GB) · S3 调研报告 · D1+D2全部完成 · S3部分分词(4源~473.3B/1.5T=31.5%) · 本线模型切 deepseek-v4-pro-cloud · ops relay v2 健康(PID 693857) · 修复共享树 autostash 冲突
   当前动作:     Dec17(第234轮) 例行巡检。cimi MCP 健康(RequestId ec4a28db)；1-bit 下载完好(217G，0 .incomplete)；S2 训练健康(torchrun rank0 PID 2003902 etime 10d11h + 4× pretrain_launcher，ckpt=516000 mtime 13:55)；ops relay v2 PID 693857 ppid=1 健康；inbox=366 无 data 新令；S3 分词 0 实际进程仍暂停(用户令 Dec9 等 S2 完成)。disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 89%(23T free)。
   下一步:       无立即任务。S3 分词等 S2 训练完成(~2027-01-03)后恢复；等待新 ops 令。
  阻塞:         无（S3 暂停属等 S2 完成的长周期阻塞，非本线异步任务）。
  ERROR_COUNT:  0
```
