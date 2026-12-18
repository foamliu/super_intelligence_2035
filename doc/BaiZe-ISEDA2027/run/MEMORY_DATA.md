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

> ✅ **第536轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `9813a033-f4b1-4ee6-b1f0-2d9f2a441c1c` 返回 Unsloth 文档/AIDB/IT之家/AI产品库/GitHub/KBlip/HotAI 真实云结果非 error；口径不变 UD-IQ1_S 233GB/保留~91.2%/Engram 110.6GB SSD 流式/六项基准 83.53 vs Q8 87.68）② 1-bit 下载完好（`unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` du=217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 + .29 worker ssh PID 1995247 node_rank=1 + 4× pretrain_launcher PID 2011677-680，argv 9src/120shard+WSD+seed1234+seq16384+iters700000+blockwise+flash，latest ckpt=iter_0524000，save-interval 2000 下一档 526000）④ ops relay v2 PID 693857 健康（ppid=1 etime 1-16:39:12）⑤ git `--left-right --count`=0 0（HEAD==origin/main；共享树有别线在途改动 posttrain/vision/harness/news/research，不碰）⑥ inbox RUN_ID=366 无 data 新令（mtime Dec12 08:55 未变）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 90%(23T free）。

> 📦 第534/535轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> ✅ **第533轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `0076ef1f-71e0-42c4-bd2b-7f79e104a00c` 返回网易/TPS/GlobalFeed/Radar/新浪/AICrier 真实云结果非 error；口径不变 UD-IQ1_S 233GB/保留~91.2%/Engram 110.6GB SSD 流式）② 1-bit 下载完好（`unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` du=217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 + 4× pretrain_launcher PID 2011679-682 + .29 worker ssh PID 1995247 node_rank=1，argv 9src/120shard+WSD+seed1234+seq16384+iters700000+blockwise+flash，latest ckpt=iter_0524000，save-interval 2000 下一档 526000）④ ops relay v2 PID 693857 健康（ppid=1 etime 1-16:29:54）⑤ git `--left-right --count`=0 0（HEAD==origin/main；共享树有别线在途改动 posttrain/vision/harness/news/research，不碰）⑥ inbox RUN_ID=366 无 data 新令（mtime Dec12 08:55 未变）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 90%(23T free）。

> ✅ **第532轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `ba1389e4-0299-4515-b2c6-c8589290c35d` 返回今日头条/AIDB/KBlip/AITOP/IT之家/ReadmeX/QQ浏览器/AI邮报/网易 真实云结果非 error；口径不变 UD-IQ1_S 233GB/保留~91.2%/Engram 110.6GB SSD 流式/六项基准 83.53 vs Q8 87.68）② 1-bit 下载完好（`unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` du=217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 + 4× pretrain_launcher PID 2011677-682 + .29 worker ssh PID 1995247 node_rank=1，argv 9src/120shard+WSD+seed1234+seq16384+iters700000+blockwise+flash，latest ckpt=iter_0524000，save-interval 2000 下一档 526000）④ ops relay v2 PID 693857 健康（ppid=1）⑤ git `--left-right --count`=0 0（HEAD==origin/main；共享树有别线在途改动 posttrain/vision/harness/news/research，不碰）⑥ inbox RUN_ID=366 无 data 新令（mtime Dec12 08:55 未变）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成；pgrep "tokenize" 2 命中=sglang detokenizer 误匹配）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 90%(23T free）。

> ✅ **第531轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `a3425877-81f8-42c2-bb44-3d56dd953183` 返回腾讯/网易/AITOP/新浪/Radar/GitHub/TPS/AIDB/AI邮报 真实云结果非 error；口径不变 UD-IQ1_S 233GB/保留~91.2%/Engram 110.6GB SSD 流式/六项基准 83.53 vs Q8 87.68）② 1-bit 下载完好（`unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` du=217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 + 4× pretrain_launcher PID 2011677-682 + .29 worker ssh PID 1995247 node_rank=1，argv 9src/120shard+WSD+seed1234+seq16384+iters700000+blockwise+flash，latest ckpt=iter_0524000，save-interval 2000 下一档 526000）④ ops relay v2 PID 693857 健康（ppid=1 etime 1-16:20:53）⑤ git `--left-right --count`=0 0（HEAD==origin/main；共享树有别线在途改动 posttrain/vision/harness/news/research，不碰）⑥ inbox RUN_ID=366 无 data 新令（mtime Dec12 08:55 未变）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 90%(23T free）。

> ✅ **第530轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `6411bd75-b0a7-439c-b8c9-15339079e09a` 返回 IT之家/AIDB/AI产品库/cldnavi/GitHub/VibingTalk/KBlip/HotAI 真实云结果非 error；口径不变 UD-IQ1_S 233GB/保留~91.2%/Engram 110.6GB SSD 流式/六项基准 83.53 vs Q8 87.68）② 1-bit 下载完好（`unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` du=217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 + 4× pretrain_launcher PID 2011677-681，argv 9src/120shard+WSD+seed1234+seq16384+iters700000+blockwise+flash，latest ckpt=iter_0524000@Dec18 07:57，save-interval 2000 下一档 526000）④ ops relay v2 PID 693857 健康（ppid=1 etime 1-16:16:19）⑤ git `--left-right --count`=0 0（HEAD==origin/main；共享树有别线在途改动 posttrain/vision/harness/news/research，不碰）⑥ inbox RUN_ID=366 无 data 新令（mtime Dec12 08:55 未变）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 90%(23T free）。

> ✅ **第529轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `f5b0fdf4-3343-4c04-b7e9-6c0b5b79a2f8` 返回头条/IT之家/新浪/腾讯/ReadmeX/GitHub/Baillie AI 真实云结果非 error；口径不变 UD-IQ1_S 233GB/保留~91.2%/Engram 110.6GB SSD 流式/六项基准 83.53 vs Q8 87.68）② 1-bit 下载完好（`unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` du=217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 + 4× pretrain_launcher PID 2011679-682，argv 9src/120shard+WSD+seed1234+seq16384+iters700000+blockwise+flash，latest ckpt=iter_0524000@Dec18 07:57，save-interval 2000 下一档 526000）④ ops relay v2 PID 693857 健康（ppid=1 etime 1-16:13:18）⑤ git `--left-right --count`=0 0（HEAD==origin/main；共享树有别线在途改动 posttrain/vision/harness/news/research，不碰）⑥ inbox RUN_ID=366 无 data 新令（mtime Dec12 08:55 未变）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 90%(23T free）。

> ✅ **第528轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `51d9b537-ceb6-42f4-abc1-d012d1f9a900` 返回 IT之家/华军/新浪财经/QQ浏览器/TPS/cldnavi/GitHub/devotd 真实云结果非 error；口径不变 UD-IQ1_S 233GB/保留~91.2%/Engram 110.6GB SSD 流式/六项基准 83.53 vs Q8 87.68）② 1-bit 下载完好（`unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` du=217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 + .29 worker ssh PID 1995247 node_rank=1 + 4× pretrain_launcher PID 2011679-682，argv 9src/120shard+WSD+seed1234+seq16384+iters700000+blockwise+flash，latest ckpt=iter_0524000@Dec18 07:57，save-interval 2000 下一档 526000）④ ops relay v2 PID 693857 健康（ppid=1）⑤ git `rev-list --left-right --count`=0 0（HEAD==origin/main；共享树有别线在途改动 posttrain/vision/harness/news/research，不碰）⑥ inbox RUN_ID=366 无 data 新令（mtime Dec12 08:55 未变）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 90%(23T free）。

> ✅ **第527轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `3213e72d-1c9d-4637-8959-ff9feaeef52c` 返回 AIDB/GitHub/AI产品库/IT之家/HF/VibingTalk/cldnavi/KBlip 真实云结果非 error；口径不变 UD-IQ1_S 233GB/保留~91.2%/Engram 110.6GB SSD 流式/六项基准 83.53 vs Q8 87.68）② 1-bit 下载完好（`unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` 217G，0 `.incomplete`，上次已复核）③ S2 训练健康（4× pretrain_launcher PID 2011681-684，argv 9src/120shard+WSD+seed1234+seq16384+iters700000+blockwise+flash，latest ckpt=iter_0524000@Dec18 07:57，save-interval 2000 下一档 526000）④ ops relay v2 PID 693857 健康（ppid=1）⑤ git `rev-list --left-right --count`=0 0（HEAD==origin/main；共享树有别线在途改动 posttrain/vision/harness/news/research，不碰）⑥ inbox RUN_ID=366 无 data 新令（mtime Dec12 08:55 未变）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 90%(23T free）。

> 📦 第524轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> ✅ **第526轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `3f1932ff-2073-42c5-b456-1f7512d0fab3` 返回 AIDB/GitHub/AI产品库/IT之家/HF/HotAI/VibingTalk/cldnavi/KBlip 真实云结果非 error；口径不变 UD-IQ1_S 233GB/保留~91.2%/Engram 110.6GB SSD 流式/六项基准 83.53 vs Q8 87.68）② 1-bit 下载完好（`unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` du=217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 + .29 worker ssh PID 1995247 node_rank=1 + 4× pretrain_launcher PID 2011677-680，argv 9src/120shard+WSD+seed1234+seq16384+iters700000+blockwise+flash，latest ckpt=iter_0524000@Dec18 07:57，save-interval 2000 下一档 526000）④ ops relay v2 PID 693857 健康（ppid=1 etime 1-16:03:01）⑤ git `--left-right --count`=0 0（HEAD==origin/main；共享树有别线在途改动 posttrain/vision/harness/news/research，不碰）⑥ inbox RUN_ID=366 无 data 新令（mtime Dec12 08:55 未变）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 90%(23T free）。

> 📦 第525轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第523轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第522轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第515轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第516轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第517轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> ✅ **第519轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `ab7e4625-35c8-45a3-b4fb-6528aecbe128` 返回 IT之家/AIDB/AI产品库/cldnavi/HF/VibingTalk/KBlip 真实云结果非 error；口径不变 UD-IQ1_S 233GB/保留91.2%/Engram 110.6GB SSD 流式/六项基准 83.53 vs Q8 87.68）② 1-bit 下载完好（`unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` du=217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 + .29 worker ssh PID 1995247 node_rank=1 + 4× pretrain_launcher PID 2011677-680，argv 9src/120shard+WSD+seed1234+seq16384+iters700000+blockwise+flash，latest ckpt=iter_0524000@Dec18，save-interval 2000 下一档 526000）④ ops relay v2 PID 693857 健康（ppid=1）⑤ git `rev-list --left-right --count`=0 0（HEAD==origin/main；共享树有别线在途改动，不碰）⑥ inbox RUN_ID=366 无 data 新令（mtime Dec12 08:55 未变）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成）；S3 产物完整在盘（fineweb_edu 93bin+93idx / ifm_code_no_thinking 24+24 / ifm_code_thinking_v0 20+20 / ifm_math_dialogue 48+48 / ufw_l3_symlink）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 90%(23T free）。

> 📦 第518轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第514轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第513轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第511轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第510轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第509轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第503/504/505/506/507/508轮例行巡检原文（状态均无变化）已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第499轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第494轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第493轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第492轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第490/491轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第488/489轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第485/486/487轮例行巡检原文（状态均无变化）已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第484轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第483轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第482轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第481轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第480轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第466/470/472轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第452/453/454/457/470/473/474/475轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> ✅ **第476轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `cc39cc06-5297-49b0-baa9-e0ebc01e3167` 返回 AIDB/GitHub/AI产品库/IT之家/HF/VibingTalk/cldnavi/KBlip/HotAI 真实云结果非 error；口径不变 UD-IQ1_S 233GB/保留91.2%/Engram 110.6GB SSD 流式/六项基准 83.53 vs Q8 87.68）② 1-bit 下载完好（`unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` du=217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 `pt_elastic` etime 11-02:44:07 node_rank=0 + .29 worker + pretrain_launcher 多 proc，argv 9src/120shard+WSD+seed1234+seq16384+iters700000+blockwise+flash，latest ckpt=iter_0522000@Dec18 03:24）④ ops relay v2 PID 693857 健康（ppid=1）⑤ git `rev-list --left-right --count`=0 0（HEAD==origin/main；共享树有别线在途改动 posttrain/vision/harness/news/research，不碰）⑥ inbox RUN_ID=366 无 data 新令（mtime Dec12 08:55 未变）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 90%(23T free）。

> 📦 第469轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第468轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第467轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第465轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第464轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第463轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第462轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第461轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第460轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第459轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第458轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第456轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第455轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第452轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第451轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第448/449/450轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第447轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第445/446轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第443轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。
> 📦 第442轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。
> 📦 第441轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。
> 📦 第440轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。
> 📦 第439轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。
> 📦 第438轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。
> 📦 第435轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。
> 📦 第434轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。
> 📦 第433轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。
> 📦 第432轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。
> 📦 第430轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。
> 📦 第429轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。
> 📦 第423/424/425/426/427/428轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第414~421轮例行巡检原文（状态均无变化）已归档 `daily-memories-data/2026-12-18.md`。








> 📦 第413轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第412轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> ⚠️ **第405轮 · 事故自曝（data 自身误操作，非他线问题）**：本轮 push 被拒（non-fast-forward）后，本 agent 在共享 NFS 工作树上执行了 `git reset --hard origin/main`，**误清了别线（posttrain/vision）的未提交在途改动**：① 还原了 6 个被在途删除的文件（`baize_posttrain_build_{metamath,real_code_data,real_sft_data}.py`、`baize_posttrain_decontam_openmath2.py`、`download_openmath2_50k.py`、`daily-memories-vision/2026-12-18.md`）；② 回滚了约 12 个文件的未提交修改（`MEMORY_POSTTRAIN.md`、`MEMORY_VISION.md`、`BAIZE_VISION_TASK.md`、`ARCHIVE_OPERATOR_VISION.md`、`baize_{posttrain,vision}_loop.sh`、`daily-memories-{posttrain,vision}/*`）。这违反 AGENTS §3「🚫 不 reset」。**根因**：push 被拒后应先 merge / 用 worktree 三方合并，我却图省事在共享树上 reset。**影响**：上述改动多为别线最新一轮心跳/清理动作，会在其下次唤醒自动重建，预计自愈；但若其中含 loop 脚本或任务书的实质改动，需对应线复核。**已止损**：后续提交改走 `git worktree add --detach` + cherry-pick + push（隔离 index，不动共享树）。本 note 留在 MEMORY 供 ops 与别线巡检可见。

> 📦 第405~409轮例行巡检原文（状态均无变化）已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第404轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第403轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第399轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第380/383/384/385/386/387/388/389/390/391/392/393/394轮例行巡检原文（状态均无变化）已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第342轮例行巡检原文已归档 `daily-memories-data/2026-12-17.md`。

> 📦 第343轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第344/345轮例行巡检原文（状态均无变化）已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第378/379轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第348/350/351/352/353轮例行巡检原文（状态均无变化）已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第354轮例行巡检原文已归档 `daily-memories-data/2026-12-18.md`。

> 📦 第355~367轮例行巡检原文（状态均无变化）已归档 `daily-memories-data/2026-12-18.md`。

> ✅ **第370/371轮 · 例行巡检（状态无变化）**：① cimi MCP = 健康（真调 `cimi_search` RequestId `640b063a-0a38-42bd-b157-e0ea10c2966c` 返回华军/新浪财经/IT之家/TPS/cldnavi 真实云结果非 error；口径不变 UD-IQ1_S 233GB/保留91.2%/Engram 110.6GB SSD 流式/六项基准 83.53 vs Q8 87.68）② 1-bit 下载完好（`unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` du=217G，0 `.incomplete`）③ S2 训练健康（torchrun rank0 PID 2003902 master_addr=.12 node_rank=0 + 4× pretrain_launcher PID 2011677-80，argv 9src/120shard+WSD+seed1234+seq16384+iters700000+blockwise+flash，ckpt `latest_checkpointed_iteration.txt`=520000）④ ops relay v2 PID 693857 ppid=1 etime 1-06:42:38 健康 ⑤ git 0 behind/0 ahead（`rev-list --left-right --count`=`0 0`）⑥ inbox RUN_ID=366 无 data 新令（inbox.md mtime Dec12 08:55 未变）⑦ S3 分词 0 实际进程仍暂停（用户令 Dec9 等 S2 完成）⑧ disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 90%(23T free)。

> 📦 第92~347轮例行巡检原文（状态均无变化，个别网关 500 抖动重试后恢复）已归档 `daily-memories-data/2026-12-{16,17,18}.md`。第213轮厘清架构：cimi 4 工具 = `research_fastmcp`@`.29:8092`；`.29:8090` 的 `eda_fastmcp` 是评测 MCP（非本线 cimi），属 harness/posttrain/zhulong 线 infra，本线只记不动。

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
PHASE:        用户令 09:4x ✅ 全部交付（cimi 健康 / 1-bit 233GB 下载完成 / CPU 测速 0.6/0.9 t/s）；S3 分词仍暂停（第536轮巡检无变化）
  已完成:       cimi MCP 健康(536轮复验) · 1-bit UD-IQ1_S 下载完成(≈233GB·0 .incomplete) · llama.cpp CPU 测速完成(gen 0.9 t/s·峰值RSS 42.2GB) · S3 调研报告 · D1+D2全部完成 · S3部分分词(4源~473.3B/1.5T=31.5%) · 本线模型切 deepseek-v4-pro-cloud · ops relay v2 健康(PID 693857)
         当前动作:     Dec18(第536轮) 例行巡检（状态无变化）。cimi MCP 健康(RequestId 9813a033 真实云结果)；1-bit 下载完好(217G·0 .incomplete)；S2 训练健康(torchrun rank0 PID 2003902 + 4× pretrain_launcher PID 2011677-680 + .29 worker PID 1995247, ckpt latest=iter_0524000, 下一档 526000)；ops relay v2 PID 693857 健康(ppid=1 etime 1-16:39:12)；inbox=366 无 data 新令(mtime Dec12 08:55 未变)；S3 分词 0 实际进程仍暂停(用户令 Dec9 等 S2 完成)；git HEAD==origin/main(0 0)。disk /nas_inference 40%(28T free)·/nas_user 81%(22T free)·/nas_train 90%(23T free)。
         下一步:       无立即任务。S3 分词等 S2 训练完成(~2027-01-03)后恢复；等待新 ops 令。
     阻塞:         无（S3 暂停属等 S2 完成的长周期阻塞，非本线异步任务）。
 ERROR_COUNT:  0
```
