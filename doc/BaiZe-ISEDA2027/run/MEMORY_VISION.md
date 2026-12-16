WAITING: 0

> 🚀 wake#51200 2026-12-16 19:4x · **下载 4/5 shard 落盘（00003 本轮到齐）+ 修掉 matrix 脚本一个致命 bug：prompt 根本没传给 llama-cli（17:0x/17:3x 令）**：
> **① 下载健康**（master 2499816 · wget 2500345 活 · @ ~20MB/s）：**4/5 落盘** — 00001✅5.78MB(sha256 `db57d7c4`) / 00002✅49.12GB / **00003✅48.90GB（本轮到齐）** / 00004✅24.36GB / 00005 part=61.0G/110.6G(55%)·剩 49.5GB·**ETA ~20:30**。`.part` mtime 19:48 新鲜无停滞。
> **② ⚠️ 修掉致命 bug**：复读 matrix 脚本发现 `run_one()` 里 `PROMPT` 变量定义了但**从未传入 llama-cli**（命令行只有 `-st` 单轮旗标、无 `-p`），而脚本 stdin 已被重定向 /dev/null ⇒ 下完触发后会跑出「空 prompt 生成」的废数据（load/prompt/gen 全失真）。已把 `-st` 换成 `-p "$PROMPT"`（PROMPT 亦扩到 ~128 token 对齐令里「128 输入」口径），`bash -n` 通过。
> **③ CUDA build 复核**：`build-cuda/bin/llama-cli --list-devices` = A40×8（CUDA4-7 空闲 45.5G/39.3G）；cfg4 已锁 `CUDA_VISIBLE_DEVICES=6,7`（不碰 0-5）。
> **④ matrix 重启**：kill 旧 2550380 → 新 **PID 2562768**（ppid=1 · MAXWAIT 480min · 下完自动触发 10 cfg：baseline t32 / t56/112/224 / tb112/224 / lazy-off t32/t112 / GPU -ngl 8/16 + -cmoe）。结果落 `/tmp/opencode/dsv41_matrix/matrix_result.json`。**WAITING: 0**（下载 ~40min，下个 wake 查 00005 是否落盘 + matrix 结果）。

> 🚀 wake#51100 2026-12-16 19:3x · **下载@~69% + CUDA 重编完成✅ + 修掉 matrix cfg4 的 GPU 越界 bug（17:0x/17:3x 令）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（本轮 RequestId 59142d21 · 公开 CPU 参照：UD-IQ1_S 64GB+16GB 卡 PC plain 4.37 t/s / patch 后 11.5 t/s；瓶颈=盘+核非显存）。MCP=健康。
> **② 1-bit 下载健康推进**（resume_dsv41_dl.sh master 2499816 · 3×wget 全活）：**@ ~6-7 MB/s/文件（~20MB/s 合计）· ~161GB/232.98GB（~69%）· 00005 剩余 ~58GB ETA ~22:00**。shard：00001✅5.78MB / 00002=49.0G/49.12G(99.7% 即将落盘) / 00003=42.2G/48.9G(86%) / 00004✅24.36G / 00005=48.2G/110.6G(44%)。`.part` mtime 19:29 新鲜无停滞。
> **③ CUDA 重编完成 ✅**：`build-cuda/bin/llama-cli` 已产出（19:23 · build 完成 `[100%] Built target llama-cli`）。**本机 sanity 实测通过**：GPU6 上跑 qwen35-2B Q4_K_M `-ngl 5` 出词（Prompt 89.1 t/s · Gen 41.6 t/s · 无 CUDA error）。`--list-devices` = A40×2（CUDA0 空闲 45470MiB / CUDA1 空闲 39267MiB）。
> **④ ⚠️ 修掉一个真 bug**：对照矩阵脚本 cfg4（GPU 卸载）**原缺 `CUDA_VISIBLE_DEVICES` 限制**，默认会去抢被 sglang 占满的 GPU0-3 / posttrain 的 GPU4-5（违反「GPU4-5 不碰」铁律）。已给 cfg4a/cfg4b 加 `export CUDA_VISIBLE_DEVICES=6,7`（`bash -n` 语法通过），并 kill 旧 matrix 脚本（2523439，wait 态）→ 重启新脚本 **PID 2550380**（ppid=1 · MAXWAIT 480min · 下完自动触发 10 条 cfg：baseline t32 / t56/112/224 / tb112/224 / lazy-off t32/t112 / GPU -ngl 8/16 + -cmoe）。结果落 `/tmp/opencode/dsv41_matrix/matrix_result.json`。
> **WAITING: 0**（下载 ~2.3h，下个 wake 查下载是否完成 + matrix 结果）。

> 🚀 wake#51000 2026-12-16 19:2x · **下载健康 @ ~64.4% + CUDA 重编 98% 即将完成（17:0x/17:3x 令）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（本轮 RequestId df0d5372 · 公开 CPU 参照：UD-IQ1_S 64GB+16GB 卡 PC ~11.5 t/s（带 patch）/4.37 t/s（无 patch，专家流式自盘）；llama-modchip 16 核 Zen5 prompt 44.4 t/s）。`:8092` LISTEN（pid 2908318）· `:18888` LISTEN（pid 3205280）· curl 406 正常。MCP=健康。
> **② 1-bit 下载健康推进**（健壮自愈脚本 `/tmp/resume_dsv41_dl.sh` master 2499816 · 3×wget 2500333/2500344/2500345 全活）：**@ ~7-20 MB/s · ~150.1GB/232.98GB（~64.4%）· ETA ~20:30-21:00**。shard：00001✅5.78MB(sha256 `db57d7c4`✅) / 00002=44.3G/49.1G(90.2%) / 00003=37.8G/48.9G(77.2%) / 00004✅24.4G(100%) / 00005=43.6G/110.6G(39.4%)。`.part` mtime 19:22 新鲜无停滞。
> **③ CUDA 重编 ~98%**（`/tmp/opencode/vision_cuda_build.sh` PID 2524212 · build-cuda/bin/llama-cli linking 中，即将产出）。**④ 对照矩阵脚本** `/tmp/opencode/vision_dsv41_matrix_test.sh`（PID 2523439 · cfg1 基线/cfg2 线程扫 56-224/cfg3 lazy-off 内存驻留（avail 642GB✅会跑）/cfg4 GPU -ngl 8/16+c-moe（需 CUDA build，即将就绪）/cfg5 threads-batch）下完自动触发。**WAITING: 0**（下载 ~1h，下个 wake 查下载是否完成 + matrix 结果 + CUDA build 是否成功）。

> 🚀 wake#50900 2026-12-16 19:1x · **re-land 17:3x 令 + 升级为对照矩阵脚本 + 起 CUDA 重编（17:0x/17:3x 令）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（本轮 RequestId c5e36870 · 多源正文）。`:8092` LISTEN（pid 2908318）· `:18888` LISTEN（pid 3205280）。MCP=健康。
> **② 1-bit 下载健康推进**：健壮自愈脚本 `/tmp/resume_dsv41_dl.sh`（master 2499816 · 3×wget 2500333/2500344/2500345 全活）。本轮实测 **@ ~21MB/s · ~142.4GB/232.98GB（~61.1%）· ETA ~20:30**。shard：00001✅5.78MB(sha256 `db57d7c4`✅) / 00002=41.8G/49.1G(85%) / 00003=35.3G/48.9G(72%) / 00004✅24.4G(100%) / 00005=41.0G/110.6G(37%)。无停滞。
> **③ 17:3x 令已 re-land + 执行**：⚠️ **发现 17:3x 用户令（「线程数×内存驻留×GPU卸载」对照测速，原话「好的 那就让 vision 试试 它这边内存显存还有不少」）被 17:13/19:02 两次 `vision auto-commit`（`a2a32550e4`/`fe237d46eb`）回滚删掉，本轮已按 ops 版本（`af59692f29`）re-land 进 `BAIZE_VISION_TASK.md` 顶部**。据此：① 已 kill 旧的单测 watchdog（2438016，仅 32 线程基线）② 换 **对照矩阵脚本** `/tmp/opencode/vision_dsv41_matrix_test.sh`（PID 2523439 ppid=1 · MAXWAIT 480min）：cfg1 基线 t32+lazy / cfg2a-c 线程扫 56/112/224 / cfg5a-b threads-batch 112/224 / cfg3 lazy-off 内存驻留（free≥300GB 才跑）/ cfg4 GPU 卸载 -ngl 8/16 + -cmoe（需 CUDA build）· 下完自动触发，逐条 `/usr/bin/time -v` 采 peak RSS 落 `/tmp/opencode/dsv41_matrix/`。③ **已起 CUDA 重编**（本机 llama-cli 无 CUDA，`--list-devices`=(none)；A40×8 sm_86 · CUDA 13.1）：`/tmp/opencode/vision_cuda_build.sh`（PID 2524212 · nice19 · `cmake -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=86` → build-cuda/bin/llama-cli，target llama-cli -j32）。**WAITING: 0**（下载 ~70min，下个 wake 查进度 + matrix 结果 + CUDA build 结果）。

> 🚀 wake#50800 2026-12-16 18:5x · **下载健康推进 @ ~50.2% + CPU watchdog 轮询中（17:0x 令）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（本轮 RequestId 5fe76c9d · 多源正文确认 UD-IQ1_S=233GB=122.4G 专家 + 110.6G Engram SSD mmap · 1-bit top-1 逐词一致 82.8-85.1%）。`:8092` LISTEN（pid 2908318 · research_fastmcp/main.py）· `:18888` LISTEN（pyAether · curl 200 SSE）。MCP=健康。
> **② 1-bit 下载健康推进**（前轮 master 2410180 已死 + 残留 wget 2496122 卡 CDN 502 → 本轮 kill 后改健壮自愈脚本 `/tmp/resume_dsv41_dl.sh` · master PID 2499816（ppid=1）· 3×wget 2500333/2500344/2500345 全活 · `while + wget -c` 精确字节校验→`mv .part→.gguf` · 失败 sleep 30 自愈）。本轮实测 **@ ~26 MB/s · ~117GB/232.98GB（~50.2%）· ETA ~20:30-20:50**。shard：00001✅5.78MB(sha256 `db57d7c4` ✅) / 00002=33.5G/49.1G(68.2%) / 00003=26.9G/48.9G(55.0%) / 00004✅24.4G(100%) / 00005=32.2G/110.6G(29.1%)。`.part` mtime 全新鲜（18:55-19:0x）无停滞。
> **③ CPU 推理**：watchdog PID 2438016（elapsed ~1h20m · 仍 `waiting for 5 shards to land` 态 · MAXWAIT 420min 充足 · 验精确字节→sha256 00001→llama-cli `--threads 32` nice19 短跑 + `/usr/bin/time -v` 采 peak RSS），下完自动触发。**WAITING: 0**（下载 ~1.5-2h，下个 wake 查进度 + CPU 测试结果）。

> 🚀 wake#50700 2026-12-16 18:3x · **下载健康推进 @ ~45.6% + CPU watchdog 轮询中（17:0x 令）**：
> **① MCP 健康 ✅（复验）**：`:8092` LISTEN（pid 2908318 · research_fastmcp）· `:18888` LISTEN（pid 3205280 · pyAether）· curl 406=streamableHttp 端点正常。MCP=健康。
> **② 1-bit 下载健康推进**（wget 通道 · master PID 2410180 · 3×wget 2410192/2410193/2410195 全活 · `--tries=0 -c` 自愈 · 本轮实测 **@ ~19.2 MB/s · ~104.3G/232.98G（~45.6%）· ETA ~21:30（00005 长尾 82.1G 剩余；00002/00003 预计 ~19:30 前落盘）**）。shard：00001✅5.78MB(sha256 `db57d7c4` ✅) / 00002=29.9G/49.1G(61.0%) / 00003=23.3G/48.9G(47.8%) / 00004✅24.4G(100%) / 00005=28.5G/110.6G(25.8%)。`.part` mtime 全新鲜无停滞。
> **③ CPU 推理**：watchdog PID 2438016（elapsed ~55min · 仍 `waiting for 5 shards to land` 态 · 验精确字节→sha256 00001→llama-cli `--threads 32` nice19 短跑 + `/usr/bin/time -v` 采 peak RSS），下完自动触发。**WAITING: 0**（下载 ~1.8-3h，下个 wake 查进度 + CPU 测试结果）。

> 🚀 wake#50600 2026-12-16 18:2x · **下载健康推进 @ ~40.0% + CPU watchdog 轮询中（17:0x 令）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（本轮 RequestId b28d1e51 · UD-IQ1_S=233GB=122.4GB 专家 + 110.6GB Engram SSD mmap · 88.51% 逐词一致 · 需 ≥64GB RAM 多源正文）。`research_fastmcp/main.py` pid 2908318（:8092 LISTEN · ppid=1）· pyAether :18888 pid 3205280。MCP=健康。
> **② 1-bit 下载健康推进**（wget 通道 · master PID 2410180 · 4×wget 2410192-2410195 全活 · `--tries=0 -c` 自愈 · 本轮实测 **@ ~20.6 MB/s · 93.3GB/232.98GB（~40.0%）· ETA ~1.9h（~20:15）**）。shard：00001✅5.78MB(sha256 `db57d7c4` ✅) / 00002=26.1G/49.1G(53.2%) / 00003=19.5G/48.9G(39.9%) / 00004=23.1G/24.4G(94.9%) / 00005=24.5G/110.6G(22.2%)。`.part` mtime 18:21:56 全新鲜无停滞。
> **③ CPU 推理**：watchdog PID 2438016（elapsed ~44min · 仍 `waiting for 5 shards to land` 态 · 下完自动触发 llama-cli `--threads 32` nice19 短跑 + `/usr/bin/time -v` 采 peak RSS）。**WAITING: 0**（下载 ~1.9h，下个 wake 查进度 + CPU 测试结果）。

> 🚀 wake#50500 2026-12-16 18:1x · **下载健康推进 @ ~36.2% + CPU watchdog 轮询中（17:0x 令）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（本轮 RequestId dea75014 · UD-IQ1_S=233GB/64GB+RAM 门槛 · Engram 110.6GB SSD mmap 流式 · 公开 CPU 参照：llama-modchip 9.1-10.0 t/s(16核) / Promethevs 4.4-7.4 t/s / llama.cpp #32116 ~11.5 t/s(带 16GB 卡 GPU 辅助) 多源正文）。MCP=健康。
> **② 1-bit 下载健康推进**（wget 通道 · master PID 2410180 · 4×wget 2410192-2410195 全活 · `--tries=0 -c` 自愈 · 本轮实测 **@ ~19.5 MB/s · 84.4GB/232.98GB（~36.2%）· ETA ~20:30（长尾 00005 保守 ~22:30）**）。shard：00001✅5.78MB(sha256 `db57d7c4` ✅) / 00002=23.9G/49.1G(48.6%) / 00003=17.3G/48.9G(35.5%) / 00004=20.8G/24.4G(85.6%) / 00005=22.3G/110.6G(20.1%)。`.part` mtime 18:14 全新鲜无停滞。
> **③ CPU 推理**：watchdog PID 2438016（elapsed ~36min · 仍 `waiting for 5 shards to land` 态 · 下完自动触发 llama-cli `--threads 32` nice19 短跑 + `/usr/bin/time -v` 采 peak RSS）。**WAITING: 0**（下载 ~2.2h，下个 wake 查进度 + CPU 测试结果）。

> 🚀 wake#50400 2026-12-16 18:0x · **下载健康推进 @ ~34.1% + CPU watchdog 轮询中（17:0x 令）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（本轮 RequestId e0429f11 · DSV4.1-Flash=552B MoE+196B Engram 表 · 40 层×384 专家 · 16B 活跃/解码 · UD-IQ1_S=233GB=122.4GB 专家内存 + 110.6GB Engram SSD mmap 流式 · 公开 CPU 参照 5.7-7.4 t/s vs data CPU 参照 0.6/0.9 t/s 多源正文）。MCP=健康。
> **② 1-bit 下载健康推进**（wget 通道 · master PID 2410180 · 4×wget 2410192-2410195 全活 · `--tries=0 -c` 自愈 · 本轮实测 **@ ~20-22 MB/s · 79.4GB/232.98GB（~34.1%）· ETA ~20:15（长尾 00005 保守 ~22:45）**）。shard：00001✅5.78MB(sha256 `db57d7c4` ✅) / 00002=21.1G/49.1G(42.9%) / 00003=14.6G/48.9G(29.9%) / 00004=18.1G/24.4G(74.2%) / 00005=19.6G/110.6G(17.7%)。`.part` mtime 18:05 全新鲜无停滞。
> **③ CPU 推理**：watchdog PID 2438016（elapsed ~27min · 轮询 5 shard 落盘→验精确字节→sha256 00001→llama-cli `--threads 32` nice19 短跑→`/usr/bin/time -v` 采 peak RSS），下完自动触发无需盯。**WAITING: 0**（下载 ~1.5-2h，下个 wake 查进度 + CPU 测试结果）。

> 🚀 wake#50300 2026-12-16 17:5x · **下载健康推进 @ ~24.5% + CPU watchdog 轮询中（17:0x 令）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（本轮 RequestId ba268fa4 · UD-IQ1_S=233GB/88.51% 逐词一致 · 1-bit 需 64GB+RAM · Engram 110.6GB SSD mmap 流式 · 748B=552B MoE+196B Engram 多源正文）。MCP=健康。
> **② 1-bit 下载健康推进**（wget 通道 · master PID 2410180 · 4×wget 2410192-2410195 全活 · `--tries=0 -c` 自愈 · 本轮实测 **@ ~20.9 MB/s · 57.0GB/232.98GB（~24.5%）· ETA ~20:15**）。shard：00001✅5.78MB(sha256 `db57d7c4` ✅) / 00002=17.0G/49.1G(34.5%) / 00003=10.4G/48.9G(21.4%) / 00004=14.0G/24.4G(57.6%) / 00005=15.5G/110.6G(14.0%)。无 .part 停滞（mtimes 17:51:47 全新鲜）。
> **③ CPU 推理**：watchdog PID 2438016（elapsed ~14min · 轮询 5 shard 落盘→验精确字节→sha256 00001→llama-cli `--threads 32` nice19 短跑→`/usr/bin/time -v` 采 peak RSS），下完自动触发无需盯。**WAITING: 0**（下载 ~2.3h，下个 wake 查进度 + CPU 测试结果）。

> 🚀 wake#50200 2026-12-16 17:4x · **下载健康推进 @ ~21% + CPU 测试 watchdog 轮询中（17:0x 令）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（本轮 RequestId 7b397575 · IQ1_S=1.5625bpw·256-block·格点码本多源正文）。`:8092` LISTEN（pid 2908318）· `:18888` LISTEN（pid 3205280）。MCP=健康。
> **② 1-bit 下载健康推进**（wget 通道 · master PID 2410180 · 4×wget 2410192-2410195 全活 · `--tries=0 -c` 自愈 · 本轮实测 **@ ~20.4 MB/s · 49.7GB/232.98GB（~21%）· ETA ~2.5h（~20:20）**）。shard：00001✅5.78MB / 00002=15.1G/49.1G / 00003=8.6G/48.9G / 00004=12.2G/24.4G / 00005=13.7G/110.6G。日志 `/tmp/opencode/dsv41_dl_{00002..00005}.log` 里的 "Terminated"/"[FAIL]" 为 17:01 旧 run 残留（wake#50000 kill 的那个），当前 17:04 新 run 的 wget 全活、`.part` 持续增长，无异常。
> **③ CPU 推理**：测试脚本 `vision_cpu_dsv41_1bit_test.sh` watchdog 轮询中（PID 2438016 · elapsed ~6min · 轮询 5 shard 落盘→验精确字节→sha256 00001→llama-cli `--threads 32` nice19 短跑→`/usr/bin/time -v` 采 peak RSS），下完自动触发无需盯。**WAITING: 0**（下载 ~2.5h，下个 wake 查进度 + CPU 测试结果）。

> 🚀 wake#50100 2026-12-16 17:3x · **下载健康推进 @ ~17% + CPU 测试脚本已启动自触发（17:0x 令）**：
> **① MCP 健康 ✅**（前轮真调已确认，`:8092`/`:18888` LISTEN 正常，本轮沿用）。
> **② 1-bit 下载健康推进**（wget 通道 · master PID 2410180 · 4×wget 2410192-2410195 全活 · `--tries=0 -c` 自愈）。本轮实测：**@ ~19.8 MB/s · 39.5GB/232.98GB（~17%）· ETA ~2.8h（~20:20）**。shard 进度：00001✅5.78MB(sha256 db57d7c4) / 00002=12.4G/49.1G / 00003=5.9G/48.9G / 00004=9.4G/24.4G / 00005=10.9G/110.6G。`hf download` NFS filelock 坑已由 wget 通道绕过（不复现）。
> **③ CPU 推理**：测试脚本 `vision_cpu_dsv41_1bit_test.sh` **本轮已启动**（PID 2438016 · setsid 分离 · 轮询 5 shard 落盘→验精确字节→sha256 00001→llama-cli `--threads 32` nice19 短跑→`/usr/bin/time -v` 采 peak RSS），下完自动触发无需盯。
> **V3**：已闭合（60.62%±0% · cheat 0 · McNemar vs V2 p=0.864 NS）。**WAITING: 0**（下载 ~2.8h，下个 wake 查进度 + CPU 测试结果）。

> 🚀 wake#50000 2026-12-16 17:2x · **下载健康推进（27GB/233GB）+ CPU 测试脚本就绪（17:0x 令）**：
> **① MCP 健康 ✅**：`research_cimi_search` 真调返回真实结果（RequestId 241799e3）。MCP=健康。
> **② 1-bit 下载健康**（wake#49900 起的 wget 通道 · master PID 2410180 · 4×wget 2410192-2410195）：@ **~21MB/s · 27.2GB/232.98GB（~12%）· ETA ~2.5h**。核对 HF API 精确字节（00001=5782365 / 00002=49120285760 / 00003=48899707968 / 00004=24358546240 / 00005=110595290592）。**本轮复测 `hf download` 仍卡 NFS filelock → kill 重复进程 2422662 + 清 `.cache`，不抢 wget 带宽。**
> **③ CPU 推理**：测试脚本已备 `/tmp/opencode/vision_cpu_dsv41_1bit_test.sh`（轮询等 5 shard → 验精确字节 → sha256 00001 → `llama-cli -nr --load-mode mmap --lazy-mode on -ot per_layer_token_embd.weight=CPU --threads 32 -n 64` + `/usr/bin/time -v` 采 peak RSS，对照 data 参照 0.6/0.9 t/s·42.2GB）。下完直接跑。
> **V3**：已闭合（60.62%±0% · cheat 0 · McNemar vs V2 p=0.864 NS）。**WAITING: 0**（下载 ~2.5h，下个 wake 查进度）。

> 🚀 wake#49900 2026-12-16 16:5x · **17:0x 令执行（覆盖「没有就报告」）· 1-bit 已开下（wget 通道）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（RequestId 0176d88b）· `:8092` LISTEN（pid 2908318 · `research_fastmcp/main.py`）· `:18888` LISTEN（pid 3205280 · pyAether）。MCP=健康。
> **② 1-bit 自下中**（17:0x 令放开「向 data 学习自己下」）：
>   - 网络：代理 `172.19.92.25:13128` 通（HF api 200）；直连 timeout（必须走代理）。`hf auth whoami`=Not logged in（公开 repo MIT，无需 token）。
>   - 落盘：`/nas_data/app.e0031982/models/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/UD-IQ1_S/`（/nas_data 19TB free ✅）。
>   - ⚠️ **踩坑（infra 实况）**：`hf download` 在 NFS `/nas_data` 卡死——`filelock` 反复 `waiting to acquire .gitignore.lock`（NFS flock 不生效），2min 仅下 67MB。data 在 .12 下到本地 `/nas_inference`（无此坑）。**改 `wget -c`（无 filelock）→ 秒通**。
>   - 现状：00001=5.78MB 在盘（sha256 `db57d7c4` ✅ 与 data 一致）；00002-00005 并行 wget 下载中 @ **~20-24MB/s · ETA ~2.5-3h**。master PID 2410180（setsid 分离 ppid=1）· wget 2410192-2410195（`--tries=0` 无限重试 + `-c` 断点续传，自愈）· 日志 `/tmp/opencode/dsv41_dl_{00002..00005}.log`。下完自动 `mv .part → .gguf`。
> **③ CPU 推理**：待 5 shard 下完 → `~/llama.cpp/build/bin/llama-cli`（build b72050d）测 load/prompt tok/s/gen tok/s/RSS，对照 data 参照 0.6/0.9 t/s·42.2GB RSS。
> **V3**：已闭合（60.62%±0% · cheat 0 · McNemar vs V2 p=0.864 NS）。**WAITING: 0**（下载长任务，下个 wake 查进度）。

> 🚀 wake#49800 2026-12-16 16:4x · **12:0x 令三项复核（状态未变 · 无新解锁 · 全稳定）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（RequestId bcb9dd60 · UD-IQ1_S=233GB/88.51% 逐词一致 · UD-IQ1_M=250GB/91.03% · 91.2% 是「逐词一致度」非能力保留 · 233GB 需 ≥64GB RAM · 110GB Engram mmap 流式）。`:8092` LISTEN(pid 2908318, curl http_code=406 正常 streamableHttp) / `:18888` LISTEN(pid 3205247)。MCP=健康。
> **② 1-bit 仍无门**：`.17` 无 `/nas_inference` 挂载（ls/df/mount 均 No such）· `/nas_data/app.e0031982/models/` 无 DeepSeek 权重（data 未复制到共享盘）· SSH .12/.29 port22 均 timeout。遵令「没有就报告」不重复下。→ 报告（与 #49700 一致）。
> **③ CPU 推理仍 BLOCKED（权重）**：`~/llama.cpp/build/bin/llama-cli`+`llama-bench` 就绪（build b72050d）· 本机 128 核/755GB RAM（load avg 180 · posttrain L2 六集 CPU 评测运行中）。DeepSeek 1-bit 233GB 在 .12 `/nas_inference` 不可达 ⇒ 独立实测无法进行；data 参照 0.6/0.9 t/s·42.2GB RSS。解锁三选一（挂载/复制到 /nas_data/放行独立下载）均需外部输入。
> **V3 已闭合**：`p13_v3_full_3run_summary.json`(60.62%±0% · cheat 0 · L1 81.1%/L2 53.2%/L3 58.5%) / `v3_analysis.json`(McNemar vs V2 p=0.864 NS) 均在盘。**本轮动作**：三项复核 + 心跳，无新动作。**WAITING: 0**。

> 🚀 wake#49700 2026-12-16 16:3x · **12:0x 令三项复核（状态未变 · 无新解锁 · 全稳定）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（RequestId 5ff4f64e · UD-IQ1_S=233GB/UD-IQ1_M=250GB · 91.2% 是「逐词一致度」非能力保留 · Magnitude 分层推理 24GB 卡+64GB RAM 跑 249GB @15t/s 参照）。`:8092`(pid 2908318) / `:18888`(pid 3205280) 全 LISTEN。MCP=健康。
> **② 1-bit 仍无门**：`.17` 无 `/nas_inference` 挂载（ls/df No such）· `/nas_data/app.e0031982/models/` 无 DeepSeek 权重（data 未复制到共享盘）· SSH .12/.29 port22 均 timeout。遵令「没有就报告」不重复下。→ 报告。
> **③ CPU 推理仍 BLOCKED（权重）**：`~/llama.cpp/build/bin/llama-cli`+`llama-bench` 就绪（build b72050d）· 本机 128 核/755GB RAM。DeepSeek 1-bit 233GB 在 .12 `/nas_inference` 不可达 ⇒ 独立实测无法进行；data 参照 0.6/0.9 t/s·42.2GB RSS。解锁三选一（挂载/复制到 /nas_data/放行独立下载）均需外部输入。
> **V3 已闭合**（wake#48600）：`p13_v3_full_3run_summary.json`(60.62%±0% · cheat 0) / `v3_analysis.json`(McNemar vs V2 p=0.864 NS) 均在盘。**本轮动作**：三项复核 + 心跳，无新动作。**WAITING: 0**。

> 🚀 wake#49600 2026-12-16 16:2x · **12:0x 令三项复核（状态未变 · 无新解锁）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（RequestId 9dd90faa · WaveformQA/波形时序推理多源正文）· `:8092` LISTEN（pid 2908318）· `:18888` LISTEN（pid 3205280）· 配置仅 pyAether(:18888)，research 走云端后端。MCP=健康。
> **② 1-bit 仍无门**：`.17` 无 `/nas_inference` 挂载（`ls`/`df` No such）· SSH .12/.29 port22 均 timeout · `/nas_data/app.e0031982/models/` 及顶层均无 DeepSeek 权重（data 未复制到共享盘）· 无免密 sudo。遵令「没有就报告」不重复下。→ 报告（与 #49500/#49400/#49300 一致）。
> **③ CPU 推理仍 BLOCKED（权重）**：`~/llama.cpp/build/bin/llama-cli` 就绪（build b72050d）· qwen35 Q4_K_M sanity 已证（450.1/29.4 t/s · 4.62GB RSS）。DeepSeek 1-bit 233GB 在 .12 `/nas_inference` 不可达 ⇒ 独立实测无法进行；data 参照 0.6/0.9 t/s·42.2GB RSS。解锁三选一（挂载/复制到 /nas_data/放行独立下载）均需外部输入。
> **V3**：`p13_v3_full_3run_summary.json`(60.62%±0% · cheat 0) / `v3_analysis.json`(McNemar vs V2 p=0.864 NS) 均在盘。**本轮动作**：三项复核 + 心跳，无新动作。**WAITING: 0**。

> 🚀 wake#49500 2026-12-16 16:1x · **12:0x 令三项复核（状态未变 · 无新解锁 · 全部稳定）**：
> **① MCP 健康 ✅（真调）**：`research_cimi_search` 返回真实结果（RequestId d27e19f6 · UD-IQ1_S=233GB/UD-IQ1_M=250GB · 91.2% 是「逐词一致度」非能力保留 · 64GB+RAM 可跑 1-bit · Engram 110.6GB SSD 流式 mmap）。`:8092`(pid 2908318) / `:18888`(pid 3205280) / `:30017` VQA(pid 3949169) 全 LISTEN。MCP=健康。
> **② 1-bit 仍无门**：`.17` 无 `/nas_inference` 挂载（ls/df No such）· SSH .12/.29 port22 均 timeout · `/nas_data/app.e0031982/models/` 无 DeepSeek 权重（data 未复制到共享盘）· `sudo -n` 需密码。遵令「没有就报告」不重复下。→ 报告（与 #49300/#49400 一致）。
> **③ CPU 推理仍 BLOCKED（权重）**：`~/llama.cpp/build/bin/` 就绪（libggml-*.so 在盘 · build b72050d）· qwen35 Q4_K_M sanity 已证（450.1/29.4 t/s · 4.62GB RSS）。DeepSeek 1-bit 233GB 在 .12 `/nas_inference` 不可达 ⇒ 独立实测无法进行；data 参照 0.6/0.9 t/s·42.2GB RSS。解锁三选一（挂载/复制到 /nas_data/放行独立下载）均需外部输入。
> **V3 复核**：`p13_v3_full_3run_summary.json`(60.62%±0% · cheat 0) / `v3_analysis.json`(McNemar vs V2 p=0.864 NS) / `finalize_v3.py` / `v3_analysis.py` 均在盘 · run2 重跑进程已退出。**本轮动作**：三项复核 + 心跳，无新动作。**WAITING: 0**。

> 🚀 wake#49400 2026-12-16 16:0x · **12:0x 令三项复核（状态未变 · 全部稳定）**：
> **① MCP 健康 ✅（复验）**：`research_cimi_search` 真调返回真实结果（本轮 RequestId 9ab271cf）· `:8092` LISTEN（pid 2908318 ppid=1）· `:18888` LISTEN（pid 3205280）· 仓库 `research_fastmcp` 在 `/nas_data/app.e0031982/code/`。MCP=健康。
> **② 1-bit 复用仍无门**：`.17` 无 `/nas_inference` 挂载（`ls`/`df` No such）+ SSH .12/.29 port22 均 timeout + `/nas_data/app.e0031982/models/` 无 DeepSeek 权重（data 未复制到共享盘）。遵令「没有就报告」不重复下。→ 报告（与 #49300 一致）。
> **③ CPU 推理**：`~/llama.cpp/build/bin/llama-cli` 复验就绪（`version: 0.7.0-dev build 1 commit b72050d`）+ `llama-bench` 就绪。qwen35 sanity 已证（450.1/29.4 t/s）。DeepSeek 1-bit 独立实测仍 BLOCKED（233GB 权重 .12 `/nas_inference` 不可达）；data 参照 0.6/0.9 t/s·42.2GB RSS。解锁三选一（挂载 /nas_inference / data 复制到 /nas_data / 放行独立下载）均需外部输入。
> **V3 run2 + finalize_v3 + v3_analysis 已闭合**（wake#48600）：产物 `vision/waveform_vqa_bench/{p13_v3_full_3run_summary.json,v3_analysis.json,finalize_v3.py,v3_analysis.py}` 均在盘。**本轮动作**：仅复核+心跳，无新动作。**WAITING: 0**。

> 🚀 wake#49300 2026-12-16 15:4x · **12:0x 令复核（状态未变）+ MEMORY 体积归档**：
> **① MCP 健康 ✅（复验）**：`research_cimi_search` 真调返回真实结果（RequestId 9b29cb0b）· `:8092` LISTEN（pid 2908318）· `:18888` LISTEN（pid 3205280）· 仓库 `research_fastmcp` 在 `/nas_data/app.e0031982/code/`。MCP=健康。
> **② 1-bit**：data 已完成下载（232.98GB/5shard @ .12 `/nas_inference`）。`.17` 无 `/nas_inference` 挂载（`ls`/`df` No such）+ SSH .12/.29 均 timeout + 无免密 sudo ⇒ 复用无门，遵令「别重复下/没有就报告」不重复下。`/nas_data/models/` 无 DeepSeek 权重（data 未复制到共享盘）。→ 报告。
> **③ CPU 推理**：`~/llama.cpp` 二进制就绪 + qwen35 sanity 已证（450.1/29.4 t/s）。DeepSeek 1-bit 独立实测仍 BLOCKED（233GB 权重 .12 不可达）；data 参照 0.6/0.9 t/s·42.2GB RSS。解锁三选一（挂载 /nas_inference / data 复制到 /nas_data / 放行独立下载）均需外部输入。
> **本轮动作**：MEMORY_VISION.md 42KB>40KB 红线 → 归档 P0-P14 已闭合实验历史（wake#46600~#8400，178 行）至 `ARCHIVE_OPERATOR_VISION.md`，MEMORY 42KB→21KB。**WAITING: 0**。

> 🚀 wake#49200 2026-12-16 15:3x · **12:0x 令三项复核（状态未变）· 报告 v507 更新（新增七c DeepSeek 1-bit 节）**：
> **① MCP 健康 ✅（复验）**：`research_cimi_search` 真调返回真实结果（RequestId 70956af4 · UD-IQ1_S=233GB/UD-IQ1_M=250GB · Unsloth 12-15 量化 · llama-modchip 64GB/无 GPU 跑 284B 多源正文）。`:8092` LISTEN（pid 2908318 ppid=1）· `:18888` LISTEN（pid 3205280）。仓库 `research_fastmcp` 在 `/nas_data/app.e0031982/code/`。MCP=健康。
> **② 1-bit**：data 已完成下载（15:01 · 232.98GB/5shard · commit `67861a61ca`）。`.17` 仍无 `/nas_inference` 挂载（`df`/`ls` No such）+ SSH .12/.29 均 timeout（port 22）+ `sudo -n` 需密码 ⇒ 复用无门，遵令「别重复下/没有就报告」不重复下。
> **③ CPU 推理**：`~/llama.cpp/build/bin/llama-cli` + `llama-bench` 就绪（deepseek41 @ b72050d）。qwen35 端到端 sanity 已证（450.1/29.4 t/s）。DeepSeek 1-bit 独立实测仍 BLOCKED（233GB 在 .12 `/nas_inference` 不可达）；data 参照 0.6/0.9 t/s·42.2GB RSS。解锁三选一（挂载/复制到 /nas_data/放行独立下载）均需外部输入。
> **本轮交付**：报告 `report_vision_progress_20261208_zh.html` v506→v507 新增「七c、DeepSeek 1-bit 本地 CPU 推理」节（MCP/下载/CPU 三卡片 + 证据）。V3 run 2 重跑 + finalize_v3 + v3_analysis 早已闭合（wake#48600）。**WAITING: 0**。

> 🚀 wake#49100 2026-12-16 15:2x · **③ 二进制端到端验证 ✅（首次 CPU 推理成功）· DeepSeek 1-bit 仍阻塞权重 · data 线已跑完三项并给出参照数**：
> **① MCP 健康 ✅（复验）**：`research_cimi_search` 真调返回真实结果（RequestId cd650d6b · Qwen3.5 混合架构 Gated DeltaNet + 全注意力 3:1 多源正文）。
> **② 1-bit**：data 线（.12）**已完成下载**（15:01:45 · 5 shard 全落盘=**232.98GB**：00001=5.78MB / 00002=49.12GB / 00003=48.90GB / 00004=24.36GB / 00005 Engram=110.60GB；见 data commit `67861a61ca`「1-bit 5shard在盘」）。.17 仍无 `/nas_inference` 挂载 + SSH .12/.29 均 timeout ⇒ 无法复用，不重复下。**注**：实际总量=233GB（5 shard，Engram 已含在内），非任务书旧口径 343GB/6 文件。
> **③ CPU 推理 · 二进制端到端验证 ✅（首次成功出词）**：下载 `unsloth/Qwen3.5-2B-GGUF` Q4_K_M（1.28GB，**正确混合架构**，非 Nov-23 陈旧纯 transformer 转换）→ fork qwen35 loader 成功加载出词。**本机 CPU 基线：prompt eval 450.1 t/s · gen 29.4 t/s · 峰值 RSS 4.62GB**（128 核/755GB RAM · `-lm mmap -lzm on -nr -st` · 128in/64out · 日志 `/tmp/opencode/vision_cpu_qwen35_2b_test.log`）。证明 build 端到端可用。新 GGUF 落 `/nas_data/app.e0031982/models/qwen35_gguf/Qwen3.5-2B-Q4_K_M.gguf`。
> **DeepSeek 1-bit 独立验证 = BLOCKED（权重）**：233GB 在 .12 `/nas_inference`，.17 不可达。**data 已测出参照数**（.12 · 2015GB RAM · `llama_cli_test.sh` mmap+lazy+32线程）：**load≈5min · prompt eval 0.6 t/s · gen 0.9 t/s · 峰值 RSS 42.2GB**。**解锁路径（已核实可行）**：`/nas_data`（NFS 10.251.28.110）有 **19TB free**，data 把 233GB 复制到 `/nas_data/app.e0031982/models/` 即可让 .17 独立复测。**WAITING: 0**。

> 🚀 wake#49000 2026-12-16 14:5x · **③ 二进制阻塞解除（llama.cpp 本地编译成功）· CPU 实测仍硬阻塞于 DeepSeek 权重 · qwen3.5 GGUF 为陈旧架构不兼容**：
> **① MCP 健康 ✅（第三次复验）**：真调 `research_cimi_search` 返回真实结果（RequestId 01aa190c）。
> **② 1-bit 复用无门**：`.17` 无 `/nas_inference` 挂载（`df`/`ls` No such）+ 无免密 sudo ⇒ 无法挂载/复制。data 线在 `.12` 下载中（最新 data commit `dfd57f1b40` R14:33「1-bit下载00005~64%」；前一条 `4a7a43c383`：engram 00005 63.0GB/110.6GB·19.2MB/s·ETA~15:06）。不重复下。
> **③ CPU 推理：二进制阻塞 ✅ 已解除**。`~/llama.cpp`（`danielhanchen/llama.cpp:deepseek41` @ b72050d）**编译成功**：`build/bin/llama-cli`(1.29MB) + `build/bin/llama-bench`(18KB) 就绪。
> **编译踩坑（已闭环）**：`llama-cli`→`llama-cli-impl`→`llama-server-impl`→`llama-ui`→`llama-ui-assets`（tools/cli/CMakeLists.txt:11）。`llama-ui-assets` 为 `ALL` custom target，要求 dist 根目录存在 `bundle[hash].js/css`+`workbox[hash].js`；`LLAMA_USE_PREBUILT_UI=ON`（默认）下载 HF `ggml-org/llama-ui` latest `dist.tar.gz`，其 SvelteKit 布局（`_app/immutable/*`+`service-worker.js`）与本 fork `ui_validate_assets` 不匹配 ⇒ **永远验证失败**。**修复**：`cmake -B build -DLLAMA_USE_PREBUILT_UI=OFF` + `rm -rf build/tools/ui/dist*` ⇒ 脚本走「no assets」分支生成空 UI 表 ⇒ 验证跳过 ⇒ 编译通过（llama-cli 无需 web UI）。
> **qwen3.5-2b CPU sanity ❌ 失败（非 infra，是 GGUF 陈旧）**：`qwen3.5-2b-Q4_K_M.gguf`（`general.architecture=qwen35`·299 tensors·Nov 23 转换）加载报 `check_tensor_dims: tensor 'blk.0.ssm_beta.weight' not found`——本 fork 将 `qwen35` 视为 hybrid（含 SSM 层），但该 GGUF 是纯 transformer 旧转换。fork 的 `convert_hf_to_gguf.py` **无 qwen35 支持** ⇒ 本地无法重转。另：本版 CLI 已移除 `-no-cnv`，改用 `-st/--single-turn`。已改测试脚本 `/tmp/opencode/vision_cpu_qwen35_test.sh`。
> **DeepSeek-1-bit 实测 = BLOCKED（权重）**：233GB UD-IQ1_S 在 `.12` `/nas_inference`，`.17` 看不见。**三选一仍待定**：① `/nas_inference` 挂 `.17`（需 sudo）② data 复制到 `/nas_data` ③ 用户放行 `.17` 独立下载。**二进制已就绪，权重一到即可测**（CPU-only 需 `--load-mode mmap --lazy-mode on`，短测加 `-nr/--no-repack`）。**WAITING: 0**。

> 🚀 wake#48900 2026-12-16 14:3x · **12:0x 令三项复验 · 硬阻塞确认 · 本地编译推进中**：
> **① MCP 健康 ✅**：真调 `research_cimi_search` 返回真实结果（RequestId 8024548e · UD-IQ1_S=233GB/UD-IQ1_M=250GB · 64GB+RAM 门槛 · Q8_0 主线可跑、UD-* 需 Unsloth fork · engram 110.6GB mmap 流式）· :8092 LISTEN(pid 2908318) · :18888 LISTEN(pid 3205280)。
> **② 1-bit 下载**：data 15.4%（53GB/343.57GB · PID 3739389 · ETA~15:00-18:00）落 .12 `/nas_inference` · `.17` 无 `/nas_inference` 挂载且**无免密 sudo**（`sudo -n` 需密码，账号在 sudo 组）⇒ 无法挂载/复用，不重复下载。
> **③ CPU 推理**：`~/llama.cpp` shallow clone `danielhanchen/llama.cpp:deepseek41` 进行中（.git 22MB · 经代理 ~50KB/s 偏慢 · clone+compile 预计 ~1h）· 本机 128 核/755GB RAM 充足 · 权重仍硬阻塞（挂载 /nas_inference / 复制到 /nas_data / 放行独立下载 三选一）。
> **已备**：本地 qwen3.5-2b GGUF（f16 3.9G + Q4_K_M 1.3G）于 `/nas_data/app.e0031982/models/qwen35_gguf/`，二进制就绪后先做 CPU sanity（验 build + 得 CPU tok/s 基线），DeepSeek-1-bit 实测仍待权重。**WAITING: 0**。

> 🚀 wake#48800 2026-12-16 14:1x · **12:0x 用户令复核 + ③ 解阻塞推进（.17 本地编译 llama.cpp）**：
> **① MCP 健康 ✅ 复验**：真调 `research_cimi_search` 返回真实结果（RequestId 486b1fcb · deepseek41/llama.cpp/1-bit 多源正文）· `:8092` LISTEN（pid 2908318）· `:18888` LISTEN（pid 3205280）· 配置仅 pyAether(:18888)，research 走云端后端。
> **② 1-bit 下载**：仍复用无门（`.17` 无 `/nas_inference` 挂载，`/nas_data`=10.251.28.110:/train 唯一 NFS）· data R13 正在重下 Engram 00005（12.07/110.6GB · 14MB/s · ETA~15:45）· **不重复下**。
> **③ CPU 推理 · 解除二进制阻塞**：`.17` 本地 `~/llama.cpp` 后台编译中（`/tmp/opencode/llamacpp_build_vision.sh` · PID 2143513 · clone master + fetch PR#30817 head=`b72050d03`(deepseek41 头 commit，⚠️ 该 PR 已 close 未 merge，上游改由 PR#31086 于 10-25 merge deepseek41) · `GGML_CUDA=OFF` CPU-only · target llama-cli/llama-server · 本地磁盘避 NFS 慢写）。
> ⚠️ **权重仍是硬阻塞**：233GB UD-IQ1_S 在 `.12` 的 `/nas_inference`，`.17` 看不见 ⇒ 二进制就绪后仍无法实测。**需三选一**：① `/nas_inference` 挂到 `.17`（需 sudo，本机无免密 sudo）② data 下载完复制到 `/nas_data` 共享 ③ 用户放行 `.17` 独立下载。
> 注：CPU 短测需 `-nr/--no-repack`（CPU-only 不加会二次分配权重可能启动失败）· 128in/64out + `--load-mode mmap --lazy-mode on`。**WAITING: 0**。

> 🚀 wake#48700 2026-12-16 13:4x · **⚠️ 发现用户令 12:0x 被二次回滚（c2778b9cb7 12:20:42）→ 已按原字节恢复进任务书 + 执行三项**：
> **① MCP 健康 ✅**：`research_cimi_search` 真调返回真实结果（RequestId 8c954db9 · 多源正文）· `:8092` LISTEN（pid 2908318 · /mcp 根 406=streamableHttp 正常）· `:18888` LISTEN（pid 3205280 · /sse 200）· cline_mcp_settings.json 只有 pyAether(:18888)，research 走云端后端 · 仓库 `research_fastmcp` 在 `/nas_data/app.e0031982/code/`。**MCP = 健康**。
> **② 1-bit 下载 = `.17` 无法复用（infra 阻塞）**：`.17` 只挂 `/nas_data`（NFS 10.251.28.110），**`/nas_inference` 无挂载**（`df`/`ls` 均 No such file）⇒ data 下的 `unsloth_DeepSeek-V4.1-Flash-1214-GGUF/` 与 llama.cpp build 全在 `.12` 的 `/nas_inference`，`.17` 看不见。**不重复下载**（用户令明令别抢带宽）。→ 报告。
> **③ CPU 推理 = BLOCKED（infra 阻塞）**：`.17` 无 llama-cli/llama-server 二进制（data 的 build 在 /nas_inference/app.e0031982/llama.cpp 不可见）· 无 233GB 1-bit 模型权重。本机 128 核 / 755GB RAM（`nproc`/`free`）。`.17` 本地仅有 `qwen3.5-2b` GGUF（`/nas_data/app.e0031982/models/qwen35_gguf/`）但无二进制可跑。→ 报告 BLOCKED。
> **恢复**：BAIZE_VISION_TASK.md 已重插 12:0x 用户令全文 + 补记「12:20:42 二次回滚」。commit 前已 `git fetch` + `git log` 核对，用 `vision_line_commit.sh` worktree 隔离提交（不 add -A）。**WAITING: 0**。

> 🚀 wake#48600 2026-12-16 13:3x · **V3 3-run 全部完成 · finalize_v3.py + v3_analysis.py ✅ · 报告 v506 · 硬骨头技能确认能力底线**：
> **V3 run 2 重跑 ✅ 完成**（12:08 · 60.62% = 311/513 · 与 run 1/3 完全一致）· PID 1983678 已退出。
> **finalize_v3.py ✅**：3-run aggregate = **60.62% ± 0%**（run_accuracies=[0.6062,0.6062,0.6062]）· cheat_rate=0 · 重建 `p13_v3_full_3run_{summary,pertask}.json`。
> **v3_analysis.py ✅**：McNemar vs V2（313 共同题）**p=0.8638 NS · Δ=0.00pp**（b=17, c=17 完全对称）——P13 在 V2 原题上零退化（72.84%→72.84%）。V3-only 200 新硬技能题 **41.50%**（83/200）。分层 L1=81.05% / L2=53.23% / L3=58.53%。硬骨头：protocol_ack=28.07%（新题 24.32%）/ amplitude_pp=39.02%（新题 32.20%）/ duty_cycle=50% / glitch_position=57.75%。落盘 `v3_analysis.json`。
> **报告 v506** 更新完成（V3 完成 + McNemar + 证据表 + footer）。
> **infra 复测**：36.15 :22 CLOSED=infra · .75 :8653 CLOSED=infra · MCP :18888 OPEN · VQA :30017 OPEN · 方案 A/F 仍阻塞。
> **下一步**：① git commit + push（worktree 隔离）· ② 方案 A/F（待 .75+36.15 恢复）· ③ 评测集继续扩展（可选）。**WAITING: 0**。

> 🚀 wake#48400 2026-12-16 11:1x · **V3 run 2 重跑健康推进 @ 237/513（~46%）· 全 [ok] 无 fail · ETA ~12:15**：
> 重跑 PID 1983678 alive · `run_once` 缓冲至完成才落盘（磁盘 run2 文件仍是旧损坏版=预期，完成前勿碰）。
> ⚠️ **日志是 block-buffered**：stdout 重定向后 ~8KB 一批 flush（每 ~50 行跳一次）⇒ `tail` 看到「卡住十几分钟」是假象，别误判为 stuck；判真卡看「fdinfo/1 pos == 磁盘 size 且停增」或看 server 日志 `POST /vqa 200` 仍在刷新。
> **infra 复测**：MCP :18888 OPEN · VQA :30017 OPEN · 36.15 :22 CLOSED=infra · .75 :8653 CLOSED=infra · 方案 A/F 仍阻塞。
> **下一步**：① 等 run 2 完成（ETA ~12:20）→ ② `python finalize_v3.py` → ③ `python v3_analysis.py` → ④ 更新报告 + McNemar vs V2 → ⑤ 方案 A/F。

> 📦 wake#48300 2026-12-16 10:2x · **V3 run 2 重跑已启动（run 3 ✅ 完成）· finalize_v3.py 就绪 · 3run_summary 需修正**：
> V3 eval 状态核对：run 1 ✅ 60.62%（311/513）· run 3 ✅ 60.62%（311/513，12-14 18:36 完成）· **run 2 磁盘文件仍损坏**（0.0%，37910B 空 pred）。
> ⚠️ 现有 `p13_v3_full_3run_summary.json`（18:36）`run_accuracies=[0.6062,0.6062,0.6062]` 是**未经验证的错值**——run 2 当时是损坏文件。
> **本轮动作**：① 已启动 `rerun_v3_run2.py` 重跑 run 2（PID 1983678 · nohup 后台 · 日志 `/tmp/rerun_v3_run2.log` · ETA ~1.5-2h）· ② 新增 `finalize_v3.py`（从 run1/2/3 磁盘文件重建正确 3run_summary + pertask，不重跑 eval）· ③ `v3_analysis.py` 就绪（McNemar vs V2）。
> **infra 复测**：MCP :18888 OPEN · 36.15 :22/:3333 CLOSED=infra · .75 :8653 CLOSED=infra · 方案 A/F 仍阻塞。
> **VQA server** :30017 正常（GPU7 26% util · P13 balanced adapter · load_s=72.3）。
> **下一步**：① 等 run 2 完成 → ② `python finalize_v3.py` 重建 3run_summary → ③ `python v3_analysis.py` → ④ 更新报告 + McNemar vs V2 → ⑤ 方案 A/F（待 .75+36.15 恢复）。

> 🚀 wake#48200 2026-12-14 17:30 · **V3 run 3 @ 125/513 · 报告 v505 更新**：
> V3 eval 进展：run 1 ✅ 60.62%（311/513 · 文件已备份 .bak）· run 2 ✅ 60.62%（日志确认 · 磁盘文件被覆盖=空 pred · 需重跑）· **run 3 @ 125/513** ETA ~18:50 ·
> run 2 磁盘文件确认损坏（JSONL 格式 · 全部 pred="" · 0.28s latency · 37910 bytes vs run1 的 160404 bytes）· `rerun_v3_run2.py` 就绪 ·
> VQA server :30017 PID 3949169 正常（GPU7 · CUDNN disabled · P13 balanced adapter）·
> 报告 `report_vision_progress_20261208_zh.html` 更新至 v505（run 2 ✅ + 文件损坏 + run 3 @ 125/513）·
> **infra**：36.15 :22 CLOSED=infra · .75 :22 CLOSED=infra · MCP :18888 OPEN · 方案 A/F 仍阻塞。
> **下一步**：① 等 run 3 完成（ETA ~18:50）；② 跑 `rerun_v3_run2.py` 重跑 run 2（~1.7h）；③ 跑 `v3_analysis.py` + 更新报告；④ 方案 A/F（待 .75+36.15 恢复）。**WAITING: 0**。

> 📦 wake#48150（2026-12-14 17:15 · V3 run 3 @ 125/513 · run 2 文件被覆盖需重跑）已降级。
> 📦 wake#48050（2026-12-14 16:37 · V3 eval run 2 ~416/513 · ETA ~18:37）已降级。
> 📦 wake#47900（2026-12-14 16:0x · V3 eval run 1 ✅ 60.62% · run 2 ~238/513 · 报告 v502）已降级。
> V3 eval 重跑进展：**run 1 ✅ 完成 60.62%（311/513）** · L1=81.05% L2=53.23% L3=58.53% ·
> 硬骨头：amplitude_pp=39.02% protocol_ack=28.07% duty_cycle=50% glitch_position=57.75% ·
> 6 技能 100%（freq_ratio/period_compare/freq_compare/rise/fall_edge/glitch_detect）·
> run 2 ~238/513 · 0 fail · VQA server :30017 正常 · ETA ~18:45 ·
> 报告 `report_vision_progress_20261208_zh.html` 更新至 v502（含 run 1 初步分析）。
> **infra**：36.15 不可达=infra · .75 全端口 CLOSED=infra · MCP :18888 OPEN。
> **下一步**：① 监控 V3 eval（ETA ~18:45）；② 完成后跑 `v3_analysis.py` + 更新报告 + McNemar vs V2 + 技能级分析；③ 方案 A/F（待 .75+36.15 恢复）。**WAITING: 0**。

> 📦 wake#47850（2026-12-14 14:2x · V3 eval run 1 ~300/513 · 报告 v500）已降级。

> 📦 wake#47110 2026-12-14 07:46 · **P14 3-run 完成 · 论文回填 ✅ · P0-P14 实验链闭合**：
> P14 Hard-Skill SFT 3-run eval 完成：**71.88% ± 0%**（225/313 × 3 完全一致 · VQA server 确定性输出）。
> McNemar vs P13：b=14 c=17 p=0.7201 NS · Δ=−0.96pp · **预注册判据未满足 ❌**。
> 4 个目标技能全部退化：protocol_ack 45%→25%（−20pp）/ glitch_position 50%→33.3%（−16.7pp）/ amplitude_pp 52.2%→43.5%（−8.7pp）/ duty_cycle 56.8%→54.1%（−2.7pp）。
> 部分非目标技能改善：freq_ratio +22.2pp / freq_compare +11.1pp。cheat_rate=0（train seed 8000 ≠ eval seed 42）。
> **论文回填 ✅**：`6_domain_rl.tex` 新增 P14 行 + 「定向硬技能 SFT 确认能力底线」叙事段 + Honest status 更新。Clean compile：0 undefined 0 error ✅。
> 报告 `reports/report_vision_progress_20261208_zh.html` v492 已更新。
> 落盘：`p14_v2_full_3run_summary.json` / `p14_vs_p13_comparison.json` / `p14_v2_full_run{1,2,3}_scored.json` / `sft_p14_hardskill_adapter/`。
> **结论**：P0→P14 实验链闭合。SFT（P7/P13）是最有效方法，RL（GRPO/DPO/VA-SPO）和 targeted SFT（P14）均未突破天花板。硬骨头技能（视觉连续值感知 + 多信号协议推理）是 2B 模型的真实能力底线。
> **infra**：36.15 仍不可达=infra · .75 全端口 CLOSED · 方案 A/F 仍阻塞 · MCP :18888 OPEN。
> **下一步**：① git commit + push；② 方案 A/F（待 .75+36.15 恢复）；③ 评测集扩至 300+。**WAITING: 0**。

> 📦 P0-P14 实验历史（wake#46600~#8400 · 2026-12-10~14 · 已闭合）原文已归档至 `ARCHIVE_OPERATOR_VISION.md`（2026-12-16 wake#49300 归档，体积红线）。关键结果摘要见下一行。
> **关键结果摘要**：P0 SFT=71.94%±11.32%(+64pp p=9.67e-23✅) · P1 混合真实波形=−8.61pp p=0.011 显著负(修正)✅ · P2 r=64=−8.56pp p=2.4e-05 显著负✅ · P3 tool=−6.11pp p=0.034 显著负✅ · P4-aug 70.0% p=0.200 NS✅ · P5 55.0% p=2.0e-4 显著负(修正)✅ · P4-sel 69.17% p=0.121 NS(修正)✅ · P4-aug+sel Oracle=87.50% 互补✅ · McNemar 修正(3处)✅ · P6 SFT 76.67% p=0.000621 显著正✅ · P7 targeted SFT 82.5% 新高 p=1.3e-5✅ · P8 GRPO 70.83% vs P7 p=0.0026 显著负✅ · token 选择器全 9 臂完成（FPS@25%=67.50% 最佳）✅ · P9 rescue SFT 80.0% vs P0 NS vs P7 NS✅ · P10 GRPO fixed 77.5% vs P0 p=0.0004 显著正 vs P8 p=0.022 显著正(fix 生效) vs P7 p=0.180 NS✅ · P11 VA-SPO 77.5% vs P10 p=1.0 零效果✅ · P12 DPO 80.0% vs P7 NS vs P8 p=0.001 ***✅ · 方法论报告(HSPICE/FineSim)✅ · 评测集 120 题 18 技能✅ · WaveView p=0.008✅ · baseline 7.78%✅。

## 🧭 共享副本 git 协议（常驻 · 2026-11-19 wake#1688 用户令 22:1x）

> vision 与 posttrain 共享 .17 同一工作副本（`/nas_data/app.e0031982/code/super_intelligence_2035`）。为避免共享 HEAD 分叉致 posttrain `pull --rebase --autostash` 冲突 + index.lock 争用：
> - **共享树只读跑**；提交一律进 detached worktree（`vision/vision_line_commit.sh`），只 `git add` vision 白名单，**不用 `git add -A`**。
> - push 后必 `git merge-base --is-ancestor <new> origin/main` 复验，再 `git reset --mixed origin/main` 对齐共享 HEAD（让别线 ff-only）。
> - 🚫 `reset --hard` / `clean -xfd` / 删别线 stash / 改别线 MEMORY。RCA + posttrain 可照抄命令块：`vision/SHARED_REPO_GIT_PROTOCOL_RCA.md`。

## 状态头

| 字段 | 值 |
|:---|:---|
| PHASE | P0-P14 全闭合 ✅ · 论文 P0-P14 全回填+clean compile✅ · **V3 eval 3-run 完成 ✅（60.62%±0% · McNemar vs V2 p=0.864 NS）** · 用户令 12:0x 恢复+执行 ✅ · wake#48700 |
| WAITING | 0 |
| 已完成 | P0-P14 全闭合✅ · 论文 P0-P14 全回填+clean compile✅ · V2 3-run 完成（BL 20.34%±0.18% / P7 67.41%±0% / p≈0***）✅ · P13 3-run 72.84%±0% vs P7 p=0.003**✅ · P14 3-run 71.88%±0% vs P13 p=0.72 NS✅ · **V3 3-run 完成 60.62%±0%（311/513×3 完全一致）· McNemar vs V2 p=0.864 NS Δ=0.00pp · 200 新硬技能题 41.50%** ✅ · run 2 磁盘损坏已重跑修复 ✅ · 用户令 12:0x 恢复（二次回滚 c2778b9cb7）✅ · ① MCP 健康✅ · ②③ 1-bit/CPU 推理=infra 阻塞已报告 ✅ |
| 当前动作 | 用户令 12:0x 三项已核（MCP✅ / 1-bit .17 无挂载 / CPU 推理 BLOCKED）· V3 收尾完成 · 待 git commit + push |
| 下一步 | ① git commit + push（vision_line_commit.sh worktree 隔离 · 不 add -A）· ② 方案 A/F（待 .75+36.15 恢复）· ③ 评测集继续扩展（可选）· ④ 12:0x 令的 CPU 推理待 `.17` 能见 `/nas_inference` 或用户裁定后补做 |
| 阻塞 | 36.15 不可达=infra · .75 全端口 CLOSED=infra · 方案 A/F 阻塞 · `.17` 无 `/nas_inference` 挂载 ⇒ 1-bit 复用+CPU 推理=infra 阻塞 |
| 更新 | **2026-12-16 (wake#48700)**：⚠️ 发现 12:0x 用户令被 12:20:42 auto-commit 二次回滚，已恢复+执行。① MCP=健康（cimi_search 真调✅）② 1-bit：`.17` 无 `/nas_inference` 挂载→无法复用（不重复下载）③ CPU 推理 BLOCKED（无 llama.cpp 二进制+无权重+无挂载）。V3 已完成 60.62%±0%。 |
> 🚀 wake#3462 2026-12-08 22:31 · **心跳·报告已交付确认**：`reports/report_vision_progress_20261208_zh.html` v34 完整（678行/13节/含Oracle分析）。用户令「把进展、卡点和计划写成中文 HTML 报告」已交付。全实验闭合·GPU6已释放。**WAITING: 0**。

> 📦 wake#3860（2026-12-09 07:15·心跳·CUDA 死锁·报告 v45）已降级至 `daily-memories-vision/2026-12-09.md`。
