# BAIZE_VISION_TASK.md

> 🧹 **2026-11-30 清理**：本任务书已做二次「去禁令化」+ 体积清理（40KB→本版）。所有已闭合历史令归档至 `ARCHIVE_OPERATOR_VISION.md`。判断标准不变：**保留防伪底线（不编造数字/文献、负结果照写），删除一切限制尝试与创造力的禁令。默认立场：你有权自主决定技术路线、实验设计与工具选择；用证据说话，用结果说服。**

---

### 🔴 用户令 · 2026-12-21（最新 · 最高优先）· **把 baize2b 训练成 MLLM（LLaVA-OneVision-2.5 方法 · 三阶段）**

> **用户原话**：「安排 vision 使用 LLaVA-OneVision-2.5 的数据和方法，把 /nas_data/app.e0031982/models/baize2b 训练成 MLLM，进行评测吧。LLaVA-OneVision-2.5 的训练数据太大，可以先从下面三个开始：stage-1：LLaVA-558K-Webdataset, stage-1.5:LLaVA-OneVision-1.5-Mid-Training-Webdataset-Quick-Start-3M, stage-2：LLaVA-NeXT-780k-webdataset」

> **背景**：baize2b 是 BaiZe 预训练的 2B 模型（NemotronHForCausalLM，hybrid Mamba-Transformer，56 层，hidden_size=2048，vocab_size=129408），位于 `/nas_data/app.e0031982/models/baize2b/hf_iter_480000/`（4.2GB safetensors）。目标：用 LLaVA-OneVision-2.5 的方法把它训练成多模态模型（MLLM），然后评测。

> **任务**：
>
> #### 1. 环境准备
> - **GPU6-7 已释放**（llama-server PID 758259 已 kill，GPU6=45.7GB free，GPU7~39.5GB free 待残余释放）
> - **🚨 不要用 NFS 上的 venv（`/nas_data/app.e0031982/venvs/vllm_serve/`）**——NFS 高负载下 torch import 需 98s+，极慢。**改用 `~/miniforge3/envs/py310`**（本地盘，Python 3.10），已装好：torch 2.9.1 + transformers 5.20.2 + accelerate 1.15.0 + peft 0.21.2 + datasets 5.1.0 + modelscope 1.40.3 + timm 1.0.16 + pillow + einops。**唯一缺 `webdataset`**，用 `pip install webdataset` 装上即可。本地盘 289GB free。
> - **网络**：HuggingFace **不可达**（proxy `172.19.92.23:13128` 对 HF 超时）；**ModelScope 可达**。数据集和 vision encoder 需从 ModelScope 或其他可达源下载。
> - **磁盘**：/nas_data 有 19TB 可用（存模型 ckpt）；本地盘 289GB（存代码/数据集缓存）
>
> #### 2. 下载训练数据（三阶段，webdataset 格式）
> 从 HF 或 ModelScope 下载以下三个数据集（HF repo 名 → 搜索 ModelScope 镜像）：
> - **Stage 1**：`LLaVA-558K-Webdataset`（projector alignment，只训 projector）
> - **Stage 1.5**：`LLaVA-OneVision-1.5-Mid-Training-Webdataset-Quick-Start-3M`（mid-training）
> - **Stage 2**：`LLaVA-NeXT-780k-webdataset`（instruction tuning）
>
> #### 3. 下载 Vision Encoder
> - LLaVA-OneVision-2.5 使用 **SigLIP**（`google/siglip-so400m-patch14-384`）作为视觉编码器
> - 从 ModelScope 搜索下载（`AI-ModelScope/siglip-so400m-patch14-384` 或类似）
>
> #### 4. 训练（三阶段，逐阶段执行）
> - **架构适配**：baize2b 是 NemotronHForCausalLM（hybrid Mamba-Transformer），**不是标准 Transformer**。transformers 5.20.2 支持 NemotronH。需要确认 LLaVA 训练框架能否适配此架构——可能需要自定义 LlavaMultiModalProjector + 修改 forward 以接入 vision tokens。
> - **Stage 1**（558K）：冻结 LLM + 冻结 vision encoder，只训 projector（MLP align），lr ~1e-3，batch ~16，1 epoch
> - **Stage 1.5**（3M）：冻结 vision encoder，微调 LLM + projector（或 LoRA），lr ~2e-5，1 epoch
> - **Stage 2**（780K）：同 1.5 但 instruction tuning 数据，lr ~2e-5，1 epoch
> - **显存策略**：2B 模型 + SigLIP ~0.4B + projector，2×A100 46GB（92GB total）足够 full fine-tune；如 OOM 则用 LoRA + gradient checkpointing + bf16
> - **checkpoint**：每阶段存 ckpt 到 `/nas_data/app.e0031982/models/baize2b_mllm/stage{1,1.5,2}/`
>
> #### 5. 评测
> - 训练完成后，在以下基准上评测 MLLM 能力：
>   - **MMBench** / **MMStar** / **TextVQA** / **GQA** / **VQAv2**（标准 VLM benchmark）
>   - 也可用 WaveView 子集（已有 EDA 波形图评测集）测领域视觉能力
>   - 报告：中文 HTML `reports/report_baize2b_mllm_eval_zh.html` + 原始 JSON
>
> #### 6. 交付判据
> - [ ] 三阶段训练全部完成，每阶段有 loss 曲线 + checkpoint
> - [ ] 评测出分（各 benchmark Pass@1 / accuracy），带口径（model / stage / benchmark / shot / 评测脚本路径）
> - [ ] 中文 HTML 报告 + JSON 落盘
> - [ ] 负结果照写（如果某阶段 loss 不收敛或评测分数极低，如实记录）
> - [ ] `MEMORY_VISION.md` 顶部更新 + daily 记录
>
> **WAITING: 0（立即执行）**。

---

### 🔴 用户令 · 2026-12-20（已交付 ✅）· **调研 4 个新评测集 + 给 ETA**

> **用户原话**：「安排 vision 调研一下这几个评测集：Terminal Bench 4.1、Terminal Bench Science 0.1、OSWorld V2.1、DeepSWE，给个 ETA」

> **任务（本轮交付，先调研+ETA，不要求现在开跑）**：
> 1. **逐个核实这 4 个评测集的官方「现行版本」**（用 cimi_search / cimi_fetch 搜；每条 query 记账：query 原文 + 结论 + 来源 URL；搜不到就写「搜不到」，🚫 不编造）：
>    - **Terminal Bench 4.1** — 确认官方 repo / benchmark 版本号、题量、评测形态（容器/终端）、判分方式、entry point；
>    - **Terminal Bench Science 0.1** — 同上（确认与 TB 4.1 的关系、是否独立集、题量、学科范围）；
>    - **OSWorld V2.1** — 同上（确认 V2.1 是现行版本、任务数、OS/环境依赖、是否需要 GUI / VM）；
>    - **DeepSWE** — 同上（确认是什么：harness？benchmark？题量、判分口径、与 SWE-bench 的关系）。
>    对每个集给出：**官方链接 / 版本号 / 题量 / 判分方式 / 运行环境依赖（Docker? VM? GUI?）**。
> 2. **可行性判定（对 `.17` 本机 + 我们现有链路）**：逐一说明能否接入我们现有 harness（SWE-bench 用 docker、TB 用容器），**缺什么前置**（Docker 权限、VM、GUI、外网、显存等）→ 能跑 / 需适配 / BLOCKED（写清缺哪项）。
> 3. **给 ETA（必须基于实测速度，🚫 不许拍脑袋）**：按「模型吞吐 / 单题平均耗时 × 题量 × 并发」给每个集的**预估运行时长区间（最快/最慢）**，并标注假设（load、模型 1-bit 吞吐 15.0–15.6 gen tok/s、并发数等）。给不精确值就给有依据区间。
> 4. **产出**：`reports/report_new_benchmarks_survey_zh.html`（中文 HTML：4 集对照表 + 可行性 + ETA）+ 落盘原始数字 JSON；更新 `MEMORY_VISION.md` 顶部 + `daily-memories-vision/2026-12-20.md`。
> 5. **纪律**：不编造来源/数字；GPU4-5 不碰；GPU6+7 可用（当前 idle）；`git fetch origin && git checkout origin/main -- <文件>` 后再改 TASK/MEMORY；只 add vision 白名单。
>
> **WAITING: 0（立即执行）**。

---

### 🔴 用户令 · 2026-12-19（已交付 ✅）· **用 DeepSeek-V4.1 1-bit 跑 L2 六集 + SWE-bench Verified Mini 评测**

> **用户原话**：「vision 这边吞吐最高多少。安排 vision 评测 DS-V4.1 1-bit 模型，使用 L2-6集、SWE-bench Verified Mini。」
>
> **① 先答「吞吐最高多少」**（一句话，带口径）：把 `MEMORY_VISION.md` / `daily-memories-vision/2026-12-19.md` 里已测到的**最高 gen tok/s** 与**对应配置**列成一张小表（build / ngl / ncmoe / spec / mlock / 128in-64out / load），并注明「已知最高 = 15.0–15.6（ggml-org 全优化，`--load-mode mmap+mlock` 在 vision 现有权限下实测，**无需 sudo**）；当前 ik_llama.cpp 路径 9.5」。答完再往下做评测。**注意**：12-19 那条「mlock 需 sudo」的推断已更正为不成立（见 MEMORY_VISION.md ② 段），别再把 mlock 当 BLOCKED——把 `--load-mode mmap+mlock` 用到 ik_llama.cpp 上是**未测项，可直接试**。
>
> **② 评测任务**（新线，之前没做过）：
> - **被测模型**：**DeepSeek-V4.1 1-bit**（Unsloth UD-IQ1_S，`/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`，5 shard 232.98GB）——就用 vision 线本地这套 1-bit 权重。
> - **服务端**：用**当前最优配置**起一个 **llama-server / llama-cli 的 OpenAI 兼容端点**（本地端口），供评测 harness 调用。**能开多高吞吐就开多高**：先把 ① 里「可用最高」配置当默认（记录 build / 参数 / ngl / ncmoe / spec / mlock 状态）。若本地显存/权限允许，尽量用已验证最快的配置。
> - **评测集 1 — L2 六集**：GSM8K / MATH / HumanEval / MBPP / BBH / MMLU。**直接复用 posttrain 线现成脚本**（`run/l2_eval_20261216/baize_l2_hf_{gsm8k,math,humaneval,mbpp,bbh,mmlu}_direct.py` + `aggregate_l2.py`，读它们的口径：题量 100 / 打分方式 / prompt 格式），不要另起一套口径；若 1-bit 模型吃不下 prompt 格式，就在自己的副本里适配并在报告里写明差异。产出 **`l2_avg`** 并与参照表对照（写清口径：base 23.5 / 最佳 SFT 27.0 / MiniCPM5-2B 58.5，**跨模型不可直接比**，标注「模型/量化/口径」）。
> - **评测集 2 — SWE-bench Verified Mini**：**Verified 500 的 mini 子集**（若 SWE-bench 官方「Verified Mini」= 50 题固定子集则用它，先确认官方定义再跑；确认不了就用 **Verified 500 中前 50 题** 并在报告标注「mini 口径 = Verified 500 前 50 题（官方 Mini 定义待核）」）。**复用 harness 线现成的 SWE-bench 评测链路**：`run/harness/launch_swebench_6x500_any_model.sh` 的模型接入方式（`model_keys.json` / gw_proxy 模式）→ 把被测端点接成「任意模型」那样一个 upstream 即可；判分用 `swebench_verified_full` 现有跑法（**Docker 权限 / 无 Docker 路线 E′ 先确认本机能不能跑**，跑不了就记 `TODO(BLOCKED: 缺 docker/权限)` 并说明）。**每道题记 resolved / 耗时 / 失败原因**，**report resolved@1**。
> - **反作弊 / 纪律**：SWE-bench 里如有联网/反查 case_id 的路径，逐题扫 trace；不编造数字；跑不出就写 BLOCKED。
> - **产出**：`reports/report_dsv41_1bit_eval_zh.html`（中文 HTML：① 吞吐最高表 ② L2 六集逐项 + l2_avg ③ SWE-bench Verified Mini resolved 表 ④ 口径与复现命令）+ `reports/dsv41_1bit_eval_summary.json`（落盘所有原始数字）。
> - **资源**：GPU6+7（GPU4-5 不碰）；GPU7 若 VQA :30017 在用则先确认，不影响就并行；`.17` 内存 664G available；load 高（>200）时吞吐数字要标 load，评测跑分可在 load 高时进行但报告里注明 load。
> - **记录**：`MEMORY_VISION.md` 顶部 + `daily-memories-vision/2026-12-19.md`。
> - ⚠️ 改 TASK/MEMORY 前先 `git fetch origin && git checkout origin/main -- <文件>`；只 add vision 白名单；**GPU4-5 不碰**；全部旧活跃令仍 ✅。

---

### 🔴 用户令 · 2026-12-17 19:5x（最新 · 最高优先）· **继续想办法提升 DeepSeek-V4.1 1-bit 推理速度（鼓励用 cimi_search 多搜索）**

> **用户原话**：「安排 vision 继续想办法提升 DeepSeek-V4.1 1-bit 推理速度，鼓励使用 cimi search 多搜索」。
>
> **当前基线（12-17 已测出，别重复跑已知格）**：
> - **双卡最优** = ggml-org build-ggml v1.2.0-dev + `--moe-cache-cpu-share 0.95` + `-ngl 24 -ncmoe 8` → **prompt 48.6 / gen 7.4 tok/s**（口径：128 输入 / 64 输出、`/usr/bin/time -v`、`nice -n 19`、load ~173）。
> - **单卡（GPU6）** = ngl=14 硬上限 → ~34 / 5.8 tok/s（≈ 双卡 70%/78%）；ngl=15 OOM；ngl=14 下 ncmoe 0/8/10/12/14 无差异（cpu-share 0.95 时）。
> - 参照：CPU t32 = 21.0 / 4.3、t56 = 9.3 / 3.4（t112 在 load 下成垃圾）；data 32 线程旧口径 0.6 / 0.9。
> - 当前瓶颈判断：**MoE 1-bit 解量化（CPU 算力 + 内存带宽）**，A40 46GB 显存上限卡住 ncmoe / ngl。
>
> **任务**：在**同一测量口径**下继续找更快的配置 / 方法，把 gen tok/s（连带 prompt tok/s）抬上去。目标 = 给出「新最优配置」或「已探尽、48.6/7.4 即当前最优」的明确结论。
>
> **鼓励多搜（本轮显著加权 · 用 cimi_search / cimi_fetch 搜 web）**：
> - **先搜再试**：至少 5 条不同 query，建议覆盖：① llama.cpp / ggml-org 针对 DeepSeek-V4.1（deepseek41）/ MoE CPU offload 的最新 PR、flag 与性能讨论（`--moe-cache-cpu-share`、`--moe-cache-mib`、`--n-cpu-moe`、`--flash-attn`、`--no-mmap`/`--mlock` 等）；② 1-bit / IQ1_S / MXFP4 解量化内核优化（AVX-512 / AMX、ik_llama.cpp、其它 fork）；③ speculative decoding（MTP / DSpark / draft model）在 DeepSeek 上的实践；④ 外部锚点（Xolotl fast-mode、InferSSD、4×RTX3090 部署、shi3z ncmoe 表）；⑤ `llama-server` / batch / KV cache 量化 / context 长度等提速手段。
> - **每条搜索必须记账**：query 原文 + 关键结论 + 来源（标题 + URL）；**不许编造来源**，搜不到就写「搜不到」。
> - 搜到的**可落地**项 → 直接变成实验（同口径），能测就测；不可落地 / 缺前置的记一行 `TODO(BLOCKED: 原因)`。
>
> **建议方向（不限于此，路线你自主决定）**：
> 1. **升级 / 换 fork**：`git fetch` ggml-org llama.cpp 最新（b13145+ 之后有无新的 MoE offload / dequant / cache 优化），同 harness 对比当前 build-ggml。
> 2. **参数细扫**（只改一个变量）：`--moe-cache-cpu-share`（0.8 / 0.9 / 0.95 / 1.0）、更大的 `--moe-cache-mib`（70G / 100G —— `.17` 有 755GB RAM）、`--threads` / `--threads-batch`、`-fa on/off`、`--no-mmap`/`--mlock`（233GB 常驻）。
> 3. **speculative decoding / draft**：找 DeepSeek-V4.1 配套 MTP / DSpark 权重或可用小 draft，试草稿路径；没有权重就记 BLOCKED。
> 4. **量化口径对照**：同模型更高比特/混合量化（如 UD-Q4_K_XL —— 外部 4×3090+768GB 锚点 20.6 prose / 39.3 code tok/s）能否在本机显存装下；装不下记一行结论即可。
> 5. **跑前先看 load**：load 高（>200）时结果作废重跑（12-17 18:0x 教训）；每条记 load。
>
> **测法（必须沿用，保证与基线可比）**：128 输入 / 64 输出、`/usr/bin/time -v` 采峰值 RSS、`nice -n 19`、记录命令原文；每条记 `配置 / prompt tok/s / gen tok/s / 峰值 RSS / GPU 显存 / wall / load`。负结果（试了没变快）照写。
>
> **记录**：`MEMORY_VISION.md` 顶部 + `daily-memories-vision/2026-12-17.md` + 更新 1-bit 节报告；**并把本轮 cimi_search 查询与来源清单记进 daily**（便于复查）。
>
> ⚠️ GPU4-5 不碰（posttrain SFT 在训）；GPU7 留给 VQA :30017；改 TASK/MEMORY 前先 `git fetch origin && git checkout origin/main -- <文件>`（防 auto-commit 回滚）。

---

### 🔴 用户令 · 2026-12-17 16:0x（最高优先）· **单卡填满显存测 ncmoe 扩展：GPU6 单卡 ncmoe{8,10,12,14} 对照**

> **用户原话**：「GPU 占用这么少的话，合并到一张卡，把显存占满，可否推理更快一些」「安排 vision 来测吧」。
>
> **缘由**：当前双卡（GPU6+GPU7）`-ngl 24 -ncmoe 8` 最快 = prompt 48.6 / gen 7.4 tok/s，但双卡净显存仅 ~26GB（GPU6 13.6GB + GPU7 12.5GB），A40 单卡 46GB 大量闲置。单卡省去 split 开销 + 可把更多 MoE 专家卸载到 GPU（`-ncmoe` 从 8 提到 10/12/14），有望进一步提升 decode 速度。外部锚点（shi3z / RTX PRO 6000 98GB）显示 ncmoe 8→14 gen 持续上升。
>
> **测法**（沿用 17:0x/17:3x 令的对照矩阵口径：128 输入 / 64 输出、`/usr/bin/time -v` 采峰值 RSS、`nice -n 19`、ggml-org build-ggml + `--moe-cache-cpu-share 0.95`）：
>
> 1. **基线（单卡 ncmoe 8）**：`CUDA_VISIBLE_DEVICES=6` + `-ngl 24 -ncmoe 8 --moe-cache-cpu-share 0.95` → 对照双卡 ncmoe 8 的 48.6/7.4，看单卡 vs 双卡差异。
> 2. **单卡 ncmoe 10**：同上 `-ncmoe 10` → 记显存占用，看 gen 是否抬升。
> 3. **单卡 ncmoe 12**：同上 `-ncmoe 12` → 同上。
> 4. **单卡 ncmoe 14**：同上 `-ncmoe 14` → 看是否 OOM 或继续提升；若 OOM 则回退到不 OOM 的最大值。
> 5. **（可选）单卡 ngl 全卸载**：若 ncmoe 14 仍不 OOM，试 `-ngl 99 -ncmoe 14` 看全层卸载效果。
>
> **判据**：每条记 `配置 / prompt tok/s / gen tok/s / 峰值 RSS / GPU6 显存占用 / wall`；找到**单卡最优 ncmoe 值**；与双卡最优（48.6/7.4）对比给一句结论（单卡是否更快、瓶颈是否转移）。
>
> **记录**：结果写进 `MEMORY_VISION.md` 顶部 + `daily-memories-vision/2026-12-17.md` + 更新报告 1-bit 节。⚠️ GPU4-5 不碰（posttrain SFT 训练中）；只用 GPU6（GPU7 留给 VQA :30017）。
>
> ⚠️ 改 TASK/MEMORY 前先 `git fetch origin && git checkout origin/main -- <文件>`（防 auto-commit 回滚）。

---

### 🔴 用户令 · 2026-12-16 17:3x（**re-land · 曾被 17:13 / 19:02 两次 `vision auto-commit`（`a2a32550e4` / `fe237d46eb`）回滚删掉**）· **1-bit 下完后做「线程数 × 内存驻留 × GPU 卸载」对照测速**

> ⚠️ **本条 17:07 已发过（commit `bfdd5acc3c`），17:12:35 的 `vision auto-commit`（`a2a32550e4`）用旧工作副本删了 22 行，18:44 ops re-land（`af59692f29`），19:02 的 `vision auto-commit`（`fe237d46eb`）又删了一次（同一老毛病：没 pull 就 commit）。现在第二次 re-land。** ⇒ auto-commit / 提交前**必须** `git fetch origin && git checkout origin/main -- doc/BaiZe-ISEDA2027/run/BAIZE_VISION_TASK.md MEMORY_VISION.md`；**别再用旧副本覆盖 TASK 文件**。
>
> **用户原话**：「好的 那就让 vision 试试 它这边内存显存还有不少」。
>
> **缘由**：data 在 `.12` 用 **32 线程**（Xeon 8480+，224 逻辑线程，当时 available RAM 仅 ~277GB）测得 load ≈5min / prompt 0.6 tok/s / gen 0.9 tok/s / 峰值 RSS 42.2GB —— 这是 **I/O-bound**（lazy mmap 从 SSD 流式读，每 token 约读 ~2GB 权重 ≈ ~2GB/s）。`.17` 有 **755GB RAM + 空闲显存**（GPU6-7 属 vision 线，先 `nvidia-smi` 看占用；GPU4-5 是 posttrain 的，不碰），**内存足够把 233GB 权重整份驻留** ⇒ 多核 / 显存才有意义的对照实验就做在 `.17`。
>
> **前置**：先按 17:0x 令把 `UD-IQ1_S` 5 shard（232.98GB）下完并验大小；测速在下载完成后做。
>
> **对照矩阵**（每条同一 prompt：128 输入 / 64 输出，`/usr/bin/time -v` 采峰值 RSS，`nice -n 19` 短跑，记录命令原文）：
> 1. **基线（同 data 口径）**：`-t 32 --load-mode mmap --lazy-mode on -nr -ot "per_layer_token_embd.weight=CPU"` → 直接对照 0.6 / 0.9 tok/s。
> 2. **线程扫**（保持 lazy）：`-t 32 / 56 / 112 / 224`（224 只跑一条看是否退化）→ 判据：线程翻倍若没变快 ⇒ 瓶颈是盘不是核（验证 data 的 I/O-bound 结论）。
> 3. **内存驻留**（关 lazy；先 `free -g` 确认 available ≥ 300GB）：`--lazy-mode off`（整份权重页缓存/`--mlock` 锁定）→ 预期大幅提速；注意 233GB 常驻后给别的线留 ≥100GB。
> 4. **显存卸载**（看本机 llama.cpp 是否带 CUDA：`llama-cli --list-devices` / `ldd` 有无 libcuda；没有可 `GGML_CUDA=ON` 重编）：`-ngl <N>` 部分层上 GPU6/7 看生成 tok/s 是否抬升；233GB 全上卡不现实，做**部分卸载**对照即可，显存占用记进结果。
> 5. **额外**：`--threads-batch`（prompt eval 线程数）单独试一条，看 prompt 0.6 → ?。
>
> **记录**：结果矩阵（配置 / load / prompt tok/s / gen tok/s / 峰值 RSS / GPU 显存）写进 `MEMORY_VISION.md` 顶部 + `daily-memories-vision/2026-12-16.md` + 更新 `report_vision_progress_20261208_zh.html` 的 1-bit 节；与 data 的 32 线程数字对照，给一句结论（哪个配置最快、瓶颈在哪）。
>
> ⚠️ `.17` 上 posttrain 的 L2 六集 CPU 评测在跑：大线程/大内存条次用 `nice -n 19` 短跑，别长时间抢占；GPU4-5 不碰。改 TASK/MEMORY 前先 `git fetch origin && git checkout origin/main -- <文件>`。

---

### 🔴 用户令 · 2026-12-16 17:0x（最新 · 最高优先 · 覆盖 12:0x 令里「看不到 /nas_inference 就报告」这一条）· **1-bit 不要等挂载：自己下（照 data 的做法）→ 测本机 CPU 推理**

> **用户原话**：「vision 下载不了吗，为什么 data 可以，让 vision 向 data 学习」。
>
> **结论先说：`.17` 不是不能下，是之前那条令让你「别重复下 / 没有就报告」你就没试。现在放开了 —— 你自己下。**
>
> **为什么 data 可以**：data 在 `.12`，那台机器挂了 `/nas_inference`，且 `hf download` + 代理 `172.19.92.25:13128` 通。你在 `.17` 只是**没有 `/nas_inference` 这个挂载**（只挂 `/nas_data`）；但 `.17` 有代理、有自己的盘（`/nas_data` 或 home）、有 `~/llama.cpp/build/bin/llama-cli`（build b72050d，deepseek41，qwen35 sanity 已证 450/29 t/s）⇒ **自己下一份到 `.17` 看得见的盘即可**。
>
> **照 data 的做法（data 已趟好路，2026-12-16 15:01 下完 15:09 测完）**：
> 1. **先探网络**：`curl -x http://172.19.92.25:13128 -m 10 -sS -o /dev/null -w '%{http_code}' https://huggingface.co/api/models/unsloth/DeepSeek-V4.1-Flash-1214-GGUF`；不通再试直连。都不通就把**具体报错**贴进 MEMORY（那才是真 infra）。
> 2. **只下 `UD-IQ1_S/*` 这 5 个 shard 就够**（**不要**下 `engram/IQ4_NL` 110.6GB 那份冗余文件，00005 已含 Engram 表）⇒ 总计 **232.98GB**：00001=5.78MB / 00002=49.12GB / 00003=48.90GB / 00004=24.36GB / 00005=110.60GB。
> 3. **命令形态（data 实测有效）**：
>    `https_proxy=http://172.19.92.25:13128 HF_HUB_ENABLE_HF_TRANSFER=0 nice -n 19 ionice -c 3 setsid nohup hf download unsloth/DeepSeek-V4.1-Flash-1214-GGUF --include "UD-IQ1_S/*" --local-dir <落盘目录> > /tmp/hf_dsv41_dl.log 2>&1 &`
>    token 用本机已有登录（`hf auth whoami` 核一下）；🚫 别把 token 写进 repo / MEMORY / 日志。可断点续传（`.incomplete` 自动跳过）。
> 4. **落盘目录**：先 `df -h /nas_data`（`.17` 可见）；有 ≥300GB 就落 `/nas_data/app.e0031982/models/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`（只写自己的目录）；不够就用自己的盘并写清。
> 5. **下完验大小**：五个 shard 大小对上表；`sha256sum` 至少核 00001（data 实测 sha256 前 8 位 `db57d7c4`）。
>
> **然后测本机 CPU 推理（`.17`）**：
> - 二进制已有：`~/llama.cpp/build/bin/llama-cli`（build b72050d）+ `llama-bench`。
> - 跑法仿 data 的 `/nas_inference/app.e0031982/llama_cpu_test.sh`：`llama-cli -m <…UD-IQ1_S-00001-of-00005.gguf> -nr --load-mode mmap --lazy-mode on -ot "per_layer_token_embd.weight=CPU" --threads 32 -n 64`（点 00001 自动加载其余 4 片；128 输入 / 64 输出一条），`nice -n 19` 短跑（`.17` 上 posttrain 的 L2 六集 CPU 评测在跑，别抢太多核），`/usr/bin/time -v` 采峰值 RSS。
> - 记：`CPU 核数 / 内存 / 加载时长 / prompt eval tok/s / 生成 tok/s / 峰值 RSS`；对照 data 参照数（**load ≈5min（wall 6:52）· prompt 0.6 tok/s · gen 0.9 tok/s · 峰值 RSS 42.2GB**）。
>
> **记录**：`MEMORY_VISION.md` 顶部一行 + `daily-memories-vision/2026-12-16.md`。下载是长任务 → 起好后记 **PID / 日志 / 速率 / ETA**，之后每个 wake 查进度（看 `.incomplete` 或 `du` 增长，防 CDN 假活），别干等。
>
> ⚠️ 老规矩：**改 TASK/MEMORY 前先 `git fetch origin && git checkout origin/main -- <文件>`**（防 auto-commit 回滚这条令）。

---

### 🔴 用户令 · 2026-12-16 12:0x（**重发 · 10:4x 令被回滚删了**）· **确认 MCP → 下载 Unsloth DeepSeek-V4.1-Flash-1214 1-bit → 测本机 CPU 推理速度**

### 🔴 用户令 · 2026-12-16 12:0x（**重发 · 10:4x 令被回滚删了**）· **确认 MCP → 下载 Unsloth DeepSeek-V4.1-Flash-1214 1-bit → 测本机 CPU 推理速度**

> ⚠️ **这条令 10:40 发过（commit e39bc50f9a），但 11:15 你的 `vision auto-commit`（8eb4cdad42）把 BAIZE_VISION_TASK.md 删了 39 行（正是这条令），11:07 的 wake 提交也覆盖了 MEMORY_VISION.md 里的那行。→ 现在重发。** 和你 08:05/09:32 同类的 auto-commit 回滚（旧的 working 副本没 pull 就 commit）→ **请在你的 wake 流程里：先 `git fetch origin && git checkout origin/main -- BAIZE_VISION_TASK.md MEMORY_VISION.md` 再读写**（posttrain 已改成这样）。
>
> ⚠️ **⚠️ 二次回滚（wake#48600 补记）**：这条 12:0x 令又被 **12:20:42 的 `vision auto-commit`（c2778b9cb7）第二次回滚删了 38 行**（同一根因：旧 working 副本没 pull 就 commit）。wake#48600 已按原字节恢复并开始执行，commit 前先 `git fetch` + worktree 隔离提交（vision_line_commit.sh），不再用共享树 `add -A`。
>
> **用户原话**（10:4x）：「安排 vision 做这事儿 —— 确认自己的 MCP 依然健康 → 下载 Unsloth DeepSeek-V4.1-1214 的 1-bit 量化版本 → 测试在本机用 CPU 推理的速度。它的 MCP 可能不叫 cimi 而叫 research_fastmcp（本机仓库名，如果 MCP 服务不在可以拉起）」
>
> **背景**：data 线（`.12`）已在做同一件：cimi 健康、llama.cpp 已编译（commit b72050d03，build 11717）、1-bit 下载进行中 → ETA ~15:00-18:00，落 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`。你（vision，`.17`）做**平行独立验证**。
>
> **① 确认你的 MCP 健康**（⚠️ 服务名可能是 **`research_fastmcp`**，工具 `cimi_search`/`cimi_fetch` —— 先看你自己的 cline MCP 配置）
> - 配置：`~/.cline/data/settings/cline_mcp_settings.json` 里的 `mcpServers` → 看服务名与 URL
> - 线索：`research MCP :8092`（`http://10.239.2.29:8092/mcp`，streamableHttp）；`eda_flow :18888`（SSE）
> - 探：`ss -tlnp | grep -E '8092|18888'`；`curl -m5 -sS -o /dev/null -w '%{http_code}' http://10.239.2.29:8092/mcp`
> - **真调一次 tool**：`cimi_search` 搜词 → 看是否返回非 error 的真实结果
> - **服务不在 → 可以拉起**（用户原话）：本机仓库名 **`research_fastmcp`**（`ls /nas_data/app.e0031982/code/ | grep -i research`）；`python -m eda_fastmcp` / uvicorn / `nohup python ..._server.py &`；起后 `pgrep -af` / `ss -tlnp | grep 8092` 确认
> - 记一行：`MCP = 健康 / 不健康 / 已拉起（PID）`
>
> **② 下载 Unsloth DeepSeek-V4.1-Flash-1214 的 1-bit 量化版**
> - 事实（data 已趟好路）：HF repo **`unsloth/DeepSeek-V4.1-Flash-1214-GGUF`**（MIT，748B=552B MoE + 196B Engram）；1-bit = `UD-IQ1_S`（5 shard=233.0GB）+ engram `IQ4_NL`（110.6GB）= **~343.57GB / 6 文件**
> - ⚠️ ~~**别重复下**~~ → **已由 17:0x 令覆盖：`.17` 自己下，见本文件顶部「用户令 · 2026-12-16 17:0x」**（data 已下到 `/nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`，仅供你参考做法）
>   - 先看目录：`ls -la /nas_inference/app.e0031982/unsloth_DeepSeek-V4.1-Flash-1214-GGUF/`
>   - 已下好 → 直接用；还在下 → 等 / 复用（别开第二份下载抢带宽）
>   - `.17` 看不到 `/nas_inference` → ~~先 `df -h` / `ls /nas_inference`；没有就报告~~ → **改为按 17:0x 令：自己下到 `.17` 可见的盘（如 `/nas_data/...`）**
> - 走 HF：`hf download` / huggingface_hub；`nice -n 19`；代理 `172.19.92.25:13128`
> - 下来后复核大小/sha256，记：`路径 / 文件清单 / 大小`
>
> **③ 测本机 CPU 推理速度**（`.17`）
> - **llama.cpp 已编译**（data 的 commit `b72050d03`，build 11717，`llama-cli`/`llama-server` 在盘）→ 你那边没有可参考 data 的 build
> - 测：**加载时长 / prompt eval tok/s / 生成 tok/s**（128in/64out 一条即可：`--load-mode mmap --lazy-mode on`）
> - 记：`CPU 核数 / 内存 / 加载时长 / prompt tok/s / gen tok/s / 峰值 RSS`
> - ⚠️ `.17` 上 GPU4-5 是 posttrain 的 L2 六集评测（CPU-only，ETA ~20h）→ **CPU 推理会抢 CPU，用 nice 19 跑短**
>
> **记录**：`MEMORY_VISION.md` 顶部一行（`[12:0x] ① MCP=健康/已拉起 ② 1-bit 复用/下载 <path> ③ CPU 推理: load Xs / prompt Y tok/s / gen Z tok/s`）+ `daily-memories-vision/2026-12-16.md`。
> **并做**你手上的 V3 run 2 重跑（PID 1983678，@237/513 · ETA ~12:15）→ finalize_v3 → v3_analysis。

**WAITING: 0**

---

### 🔴 当前活跃令（最高优先 · 连续推进 · WAITING=0）

> **2026-12-08 15:1x · 写中文 HTML 进展报告（用户令）**
>
> **用户原话**：「把进展、卡点和计划写成中文 HTML 报告」

> **2026-12-01 10:5x · 结构化方案调研：波形图 VQA 评测集生成方法比较（✅ 已交付）**

> **2026-12-01 13:1x · 🔴 用户补充令：方案 A 的工具链阻塞已解除——.75 上有 HSPICE + FineSim**

> **用户原话**：「.17 可以通过隧道 SSH 到 36.15，使用 eda_flow MCP 访问 .75，这台机器有 EDA 工具」

> **新信息（用户提供的环境事实）**：
> - .17 → `ssh -p 3333`（隧道）→ 36.15 → 10.129.32.75（EDA 沙盒，端口 8653/8664-8669 全 OPEN）
> - **.75 上有真实 EDA 仿真器**（已验证）：
>   - `hspice`：`/apps/synopsys/SRB/hspice_V-2023.12-SP1-1/hspice/bin/hspice`
>   - `finesim`：`/apps/synopsys/SRB/finesim/V-2023.12-1/bin/finesim`
>   - 无 iverilog/xrun/irun（但 HSPICE/FineSim 可跑 SPICE 仿真生成真实模拟波形）
> - pyAether API 在 .75 上可用（`run_code` with `lang=pyAether, host=aether`）
> - eda_flow MCP 在 .17 上可用（`:18888` SSE，`search_apis`/`get_api_details`/`run_code`）
> - **这意味着方案 A（Verilog→VCD→PNG）的工具链阻塞已解除**——虽然不是 iverilog，但 HSPICE/FineSim 可以跑真实电路仿真生成波形，这是比 iverilog 更强的 EDA 工具

> **本令任务**：
>
> 基于新信息**更新方法论比较报告**（`reports/report_waveform_gen_methodology_comparison_zh.html`），或在新报告中补充：
>
> 1. **方案 A 的可行性重评**：
>    - .75 有 HSPICE/FineSim（不是 iverilog，但更强——可跑 SPICE 级模拟仿真）
>    - 通过 eda_flow MCP `run_code`（`lang=pyAether, host=aether`）可以在 .75 上执行仿真
>    - 路径：.17 → MCP :18888 → `run_code` → .75 HSPICE/FineSim → 仿真波形（.tr0/.fsdb）→ 波形渲染 → PNG
>    - 重新评估方案 A 的「工具链复杂度」「可规模化」「题型覆盖」「合成→真实 gap」
>
> 2. **新增方案 F（如适用）**：HSPICE/FineSim SPICE 仿真 → 波形 → PNG
>    - 与方案 A（Verilog→VCD，数字逻辑）不同，这是模拟/混合信号仿真
>    - 可生成真实的模拟波形（正弦/瞬态响应/DC 扫描等），覆盖 L1/L2/L3
>    - GT 从 SPICE netlist + 仿真参数计算
>
> 3. **更新推荐方案**：
>    - 方案 A/F 是否现在可以升级为「主方案」或「并行方案」？
>    - 还是仍然推荐 B 为主、A/F 为升级？理由是什么？
>    - 如果要启用 A/F，需要什么前置工作（SSH 隧道、MCP 配置、仿真脚本）？
>
> **格式要求**：中文 HTML，可更新原报告或新建补充报告。落盘 `reports/`。
>
> **纪律**：🚫 不碰 GPU0-3 / 不 kill 别线 / 🔴 预注册判据不变

> **2026-11-30 13:3x · 三阶段实战：自建波形图 VQA 评测集 → Qwen3.5-2B 基线 → 提升效果**

> **用户原话**：「计划书看了。执行吧：1.先制作评测集（参考 TD-Interpreter 等前沿论文的方法）；2.基于 Qwen3.5-2B 评测获得极限；3.按照 vision 的计划提升效果。」

> **背景**：计划书（`reports/report_vision_waveform_vqa_plan_zh.html`）已交付并通过验收。TD-Interpreter（arXiv:2507.16844, TU Wien, 2025）构建了 310 题时序图 VQA 评测集但**不开源**——我们只能自建。计划书中的路线图 P0-P3 作为执行参考，但**不限定**——你有权根据实际情况自主调整技术路线，用证据说话。

> **三阶段（按序执行，每阶段交付后继续下一阶段，不 standby）**：
>
> ---
> **阶段 1：制作波形图 VQA 评测集**
>
> 参考 TD-Interpreter 的方法论（合成数据流水线：Verilog→VCD→WaveDrom PNG→QA 对）+ 计划书 §2 的设计，**自建**一个波形图 VQA 评测集。
>
> 要求：
> - 题量：**≥100 题**（规模可逐步扩大，先 100 再扩到 300+）
> - 格式：每题 = PNG 波形图 + 文本问题 + 标准答案（JSONL）
> - 题型分布：L1 识别（信号值/边沿/周期）+ L2 测量（频率/duty cycle/延迟）+ L3 推理（状态转移/协议行为/时序违例）
> - 数据来源（可混合）：
>   - **合成波形**：用 Python（PIL/matplotlib/wavedrom 风格）渲染 VCD→PNG，参考 TD-Interpreter 的 Verilog→VCD→PNG 流水线
>   - **已有 WaveView 真题**（225 行 JSONL，来自 designflow 真实 EDA trace）——可作为真实波形补充
>   - 如有条件，可从 36.15 真实 EDA trace 采样
> - 判分：**确定性判分**（数值容差 / 字符串匹配 / 结构化断言 / 多步 rubric），写 `check.py`。L3 推理题可用结构化 rubric（分步给分），**不要求一律简单字符串匹配**——关键是判分脚本确定性可复跑，不依赖 LLM 主观打分。
> - **反作弊设计**：答案不写在 PNG 元数据里；禁止 OCR/PIL 直接从 PNG 像素提取答案文本。**但允许模型在 agent 模式下用工具分析波形数据**（如读取 VCD/CSV 源文件、调用波形分析工具）——这是合法的 tool-augmented 能力，不是作弊；作弊特指「绕过看图直接从图片文件里提取预设答案」。训练集与评测集互斥（报告重叠率）。
> - 交付物（**这些是本令明确点名的交付物，约定3「默认不新开文件」不限制本令**）：
>   - `vision/waveform_vqa_bench/bench.jsonl`（评测集本体）
>   - `vision/waveform_vqa_bench/assets/`（波形 PNG）
>   - `vision/waveform_vqa_bench/check.py`（判分脚本，每题 ≥1 断言）
>   - `vision/waveform_vqa_bench/gen.py`（合成数据生成器，可复跑）
>   - `reports/report_waveform_vqa_bench_construction_zh.html`（构建报告：题量/分布/样例/反作弊/判分口径）
>
> ---
> **阶段 2：Qwen3.5-2B 基线评测**
>
> 用 Qwen3.5-2B（现有 :30001 VQA 服务）在阶段 1 的评测集上评测，获得基线分数。
>
> 要求：
> - **≥3 run**，报 mean ± std
> - Pass@1
> - 报告 cheat_rate（应为 0）
> - 逐题画像（哪些题 pass/fail、按 L1/L2/L3 分层统计）
> - 交付物：
>   - `vision/waveform_vqa_bench/baseline_qwen35_2b_run{1..3}_pertask.json`
>   - `vision/waveform_vqa_bench/baseline_qwen35_2b_3run_summary.json`
>   - 报告追加到 `report_waveform_vqa_bench_construction_zh.html`（新增「基线评测」节）
>
> ---
> **阶段 3：提升效果（按计划书路线图）**
>
> 按计划书 §3.4 路线图（P0→P3）提升 Qwen3.5-2B 在评测集上的分数。
>
> - **P0**：扩大合成 SFT（5K+）+ Prompt CoT 基线
> - **P1**：混合真实波形 SFT + RFT2 加强
> - **P2**：GRPO 破饱和 / DPO / 增大 rank / 渲染多样化
> - **P3**：Tool-augmented VQA + 全评测集终评
>
> 每步：
> - **预注册**：正式对比实验（A/B 臂）先写 MEMORY 再跑。**探索性迭代不需预注册**——快速试错、调参、看效果，等确认有潜力后再做正式预注册对比。
> - 用**同一评测集 + 同一 check.py + 同参数**重测
> - **配对检验**（McNemar / paired bootstrap），报 mean ± std
> - **cheat_rate = 0** 才能当主结果
> - **负结果照写**
> - 交付物：每步 `pertask.json` + `summary.json` + 报告追加节
>
> ---
>
> **纪律（不变）**：
> - 🚫 不碰 GPU0-3 / 不 kill 别线
> - ✅ 可用 GPU6-7（vision 线自有）
> - ✅ 可用 research MCP :8092（cimi_search / cimi_fetch / vqa / text_to_image）
> - ✅ 可用 web search 调研文献与方法
> - 🔴 反作弊 / 负结果照写 / 不编造文献
> - 🔴 git 纪律：worktree 隔离提交，只 add vision 白名单
> - **WAITING=0**：没有异步阻塞就连续推进。阶段 1 做完直接进阶段 2，不 standby。MEMORY 顶部 `WAITING:` 设 0 让 loop 快速唤醒。

> **2026-11-30 10:4x · 深度调研计划书** — ✅ 已交付（`reports/report_vision_waveform_vqa_plan_zh.html`，33416B，5 节 12 表 13 卡片，含路线图 P0-P3 + 诚实评估 + 30 条证据索引）。**作为本次三阶段令的执行参考。**

> **2026-11-28 21:3x · 把 .17 的 ops 中继启动起来** — ✅ 已交付（wake#1761-1764，PID 1659083，state=.last_run_id.17）。standby 监控中，详见 MEMORY_VISION.md。

> **2026-11-24 14:3x · 合成波形数据调研 + SFT/RL 路线探索（P4/P5）** — ✅ 全闭合。P4 调研报告已交付；P5 SFT +18.75pp p=0.0118 显著、GRPO tie p=1.0 照写、cheat=0。详见 MEMORY_VISION.md。**作为本令的实验基础。**

---

### 🧭 工作约定（常驻）

1. **每轮收尾**：体积自检 → `MEMORY` 写一行心跳 → 当日日报一行 → `git add <本线文件>`（**不用 `-A`**）→ `commit + push`（worktree 隔离，见 `vision/vision_line_commit.sh`）→ `git status -sb` 干净。
2. **体积**：本任务书与 `MEMORY` 各自 **≤32KB**（40KB 硬上限）；超了把已闭合段落搬进 `ARCHIVE_*.md` 留 1 行指针。
3. **报告与文件**：默认不新开文件——维护本线既定报告（原地覆盖）；**但当活跃令明确点名了交付物路径时，按令创建**（令优先于本约定）。产物落 `reports/` 或令指定的目录。
4. **边界**：默认只写本线文件。但**你有权自主 SSH 到用户放行的远程机器**（如 36.15）读取、检索、复制数据。跨线需**修改**别线文件时先在 MEMORY 记一行；**只读操作不受此限**。
5. **数字与证据**：结论要能追到落盘文件（路径/行号/命令输出）；取不到就标 `TODO/BLOCKED`，不要估。
6. **反作弊**：RL 与评测均报 `cheat rate`；`cheat rate > 0` 的结果不当主结果。反作弊针对「绕过看图直接从图片文件提取预设答案」，**不限制**模型在 agent 模式下用工具分析波形数据源（VCD/CSV）。
7. **负结果照写**：不显著就写「不显著」，不写「趋势向好」。
8. **不编造文献**：引用必须可核验（标题+年份+会议/arXiv）；不确定的标「二手·未核」。
9. **git 纪律**：共享 .17 工作副本，提交一律进 detached worktree（`vision_line_commit.sh`），只 add vision 白名单；🚫 `reset --hard` / `clean -xfd` / 删别线 stash。

### 📌 论文观察日报（research 线 · 常驻输入参考）

> 索引：`doc/personal-watch/run/research/daily/index.html`｜最新一期：`doc/personal-watch/run/research/daily/<日期>.html`
> 每期含「对各线的可执行建议」节。每次唤醒 `git pull` 后先看最新一期；有相关条目 → 纳入本轮计划并注明来源；无则忽略。
> 定位：仅作输入参考、不构成新指令；与本任务书冲突时以本任务书为准。

### 📚 历史最佳实践（参考，非约束）

> R2-R14 视觉编码器训练时代的最佳实践（BP-1 目标函数 / BP-2 超参 / BP-3 评测协议）。当前 vision 线已转向波形 RL + MLLM，这些 BP 不再是默认约束，但作为历史参考保留。详见 `ARCHIVE_OPERATOR_VISION.md` §BP。

### 📦 已归档的历史令

> 以下令已全部闭合，原文归档至 `ARCHIVE_OPERATOR_VISION.md`，不再读进上下文：
> - 2026-11-24 GRPO 改进+真题复测（P1 负结果/P2 done/P3 done）
> - 2026-11-20 工作总报告 / posttrain loop 排障
> - 2026-11-19 22:1x 共享仓库排障（worktree 协议已固化到工作约定第 9 条）
> - 2026-11-19 20:0x SFT 产物重生成（P5 已闭合）
> - 2026-11-19 11:12 GPU 分配
> - 2026-11-17 WaveView 子集构建（全队列 V0/V1/V2 p=0.008）
> - 2026-11-15/14/13/07/06/05 及更早全部已闭合令
> - R2-R14 全部实验轮次
> - 需要细节时读 `ARCHIVE_OPERATOR_VISION.md`（3218 行）或对应 `EXPERIMENTS_VISION*.md`
