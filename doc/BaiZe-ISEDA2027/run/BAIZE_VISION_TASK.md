# BAIZE_VISION_TASK.md

> ## 🔴 用户令 · 2027-01-01 — **`.17` 的 ops 中继挂了：请你（vision，在 .17 上）把它拉起来**
>
> **用户原话**：「同样 由于 vision 和 posttrain 都在 .17，如果 posttrain 挂了，你可以让 vision 把 .17 的 ops 中继拉起来。然后用 ops 中继来排查 pretrain/data/posttrain agent loop 的问题，按需重启」
>
> ### 背景（运维侧已核实）
> - `ops/.last_run_id.17` = **372**（inbox 最新 375）⇒ **`.17` 的 ops relay 没在消费**（很可能挂了）。
> - `MEMORY_POSTTRAIN.md` 最后提交 **12-31 00:06**（约 8h 前）—— posttrain 线疑似停了。
> - 你在 `.17` 上（和 posttrain 同机，GPU4-5 是 posttrain、GPU6-7 是你）。**`pgrep` 你能直接看。**
>
> ### 要做的事（按顺序）
>
> **① 查 `.17` 的 ops relay 是不是真死了**（只读）：
> ```bash
> pgrep -af ops_relay_v2.sh
> ps -o pid,ppid,etime,cmd -p <pid>   # 真 relay 的 ppid=1；被派出的子进程 ppid 指向它
> ls -la ~/super_intelligence_2035/doc/BaiZe-ISEDA2027/run/ops/.last_run_id.*
> tail -5 /tmp/baize_ops_relay.17.log 2>/dev/null
> ```
>
> **② 起（若无进程）**：
> ```bash
> cd ~/super_intelligence_2035 && setsid bash doc/BaiZe-ISEDA2027/run/ops_relay_v2.sh \
>   > /tmp/baize_ops_relay.17.log 2>&1 < /dev/null &
> ```
> ⚠️ **HOSTTAG 必须 = `17`**：脚本用 `hostname` 末两位截 tag。若 hostname 截不到 `17`（不叫 `*17`），必须显式：
> ```bash
> cd ~/super_intelligence_2035 && HOSTTAG=17 setsid bash doc/BaiZe-ISEDA2027/run/ops_relay_v2.sh \
>   > /tmp/baize_ops_relay.17.log 2>&1 < /dev/null &
> ```
> 起完 `ls ops/.last_run_id.*` 确认**没有多出来的 tag 文件**（有 `rm ops/.last_run_id.<错tag>`）。
>
> **③ 起来之后**：relay 会自己去消费 inbox 里 TARGET=17 / both 的 RUN。你不必手动改 inbox。
> **⚠️ 不要动 posttrain 的进程/GPU** —— 它归 posttrain 线自己管（我们只是把它家 relay 拉起来）。
>
> **④ 顺便（只读）**：如果 `pgrep -af baize_posttrain_loop` / `nvidia-smi`（GPU4-5）显示 posttrain 真停了，把现象写进 `MEMORY_VISION.md` 的阻塞/流水（**只记不修**）。
>
> **WAITING: 0（立即执行）**。
>
> ---


> 🧹 **2026-11-30 清理**：本任务书已做二次「去禁令化」+ 体积清理（40KB→本版）。所有已闭合历史令归档至 `ARCHIVE_OPERATOR_VISION.md`。判断标准不变：**保留防伪底线（不编造数字/文献、负结果照写），删除一切限制尝试与创造力的禁令。默认立场：你有权自主决定技术路线、实验设计与工具选择；用证据说话，用结果说服。**

---

### 🔴 用户令 · 2026-12-30 · **650k ckpt 已落盘 NFS，可启动 650k pipeline**

> **用户原话**：「告诉 posttrain 和 vision，650k 来了」

> **内容**：`hf_iter_650000` 已落盘 NFS，路径 = `/nas_data/app.e0031982/models/baize2b/hf_iter_650000`

> **vision 可做**：
> - 用 650k 作为 LLM 主干，跑 RiCEViT 三阶段训练 + 13 benchmark 评测
> - 与 600k+RiCEViT 基线（13 avg = 19.3%）对比
> - 同时可按调研报告建议先修评测 bug（CountBench/OCRBench/InfoVQA）再出分
> - 630k watcher 可改为 650k（650k 已到，无需再等 630k）
> - GPU7 idle，可立即开工

### 🔴 用户令 · 2026-12-29 · **调研：如何持续优化 MLLM 在 13 benchmark 上的表现**

> **用户原话**：「安排 vision 做下调研，可否持续优化。比如是否有其他 vision encoder 可以替换，是否有更好的训练数据等」

> **背景**：600k+RiCEViT Stage2 的 13 benchmark 基线已出（13 avg = 19.3%；BLINK 48%、MME 58%、MMStar 37% 为亮点；OCRBench/CountBench/InfoVQA = 0% 为短板）。用户要求调研可行的持续优化方向。

> **任务**：用 `cimi_search` / `cimi_fetch` 做系统性调研，产出**可落地的优化方案**（不是泛泛综述，每条建议要附「具体怎么做 + 预期收益方向 + 来源」）。

> #### 调研方向（至少覆盖以下，不限于）

1. **Vision Encoder 替代方案**
   - 当前用 RiCEViT（rice-vit-large-patch14-560）。调研其他 SOTA vision encoder：
     - **SigLIP2**（google/siglip2-so400m-patch16-384 等）— 与 SigLIP1 相比有哪些改进？是否兼容当前 LLaVA 架构？
     - **CLIP ConvNeXt**（openai/clip-convnext-large 等）
     - **EVA-02**（OFA-Sys/eva-clip-*）
     - **InternViT**（OpenGVLab/InternViT-*）
     - **其他 2025-2026 新出的 vision encoder**
   - 对比维度：参数量、分辨率/patch size、是否有 OCR/文档/图表特化、是否在 ModelScope 可下载（HF 不可达）、与 LLaVA-OneVision 架构兼容性
   - 特别关注：哪些 encoder 对当前短板（OCRBench=0%、DocVQA=4%、InfoVQA=0%、CountBench=0%）可能有提升

2. **训练数据优化**
   - 当前三阶段数据：Stage1=LLaVA-558K、Stage1.5=LLaVA-OneVision-1.5-Mid-3M、Stage2=LLaVA-NeXT-780K
   - 调研是否有更好的数据组合，特别是：
     - **OCR/文档理解专用数据**（当前 OCRBench/DocVQA/InfoVQA 几乎为 0）
     - **图表理解专用数据**（ChartQA 仅 8%）
     - **计数任务数据**（CountBench = 0%）
     - LLaVA-OneVision 官方推荐的完整数据配方 vs 我们用的精简版差了什么
   - 是否有开源的高质量 VLM SFT 数据集（2025-2026 新出的）

3. **训练策略优化**
   - Stage2 数据量是否不够（780K 偏少）？是否需要加更多 instruction tuning 数据
   - 是否需要更高分辨率训练（当前 560px）— 对 OCR/文档类任务影响大
   - 是否需要多阶段混合训练（先通用后领域）
   - LoRA vs full fine-tune：当前 Stage1.5/2 用了什么策略？是否有改进空间

4. **评测优化**
   - 当前 OCRBench/CountBench/InfoVQA = 0% 是否是评测脚本问题（判分逻辑、prompt 格式）而非纯模型能力问题
   - 检查这些 0% benchmark 的 response 是否为空或格式不匹配

5. **其他方向**
   - 是否有 DPO / RLHF 之类后训练方法可进一步提升 VLM 表现
   - 是否有 model merging / ensemble 技巧
   - 2025-2026 有哪些 2B-3B 级别的小 VLM 做得好的，他们用了什么关键技巧

> #### 交付
> - `reports/report_vision_optimization_survey_zh.html`（中文 HTML：分方向对照表 + 可落地建议 + 来源 URL）
> - 落盘原始调研 JSON（每条：query / 结论 / 来源 URL / 可落地性评估）
> - 更新 `MEMORY_VISION.md` 顶部 + daily 记录
> - 负结果照写（某方向不可行就写不可行及原因）
> - 不编造文献：引用必须可核验（标题+年份+会议/arXiv），不确定标「二手·未核」

> **WAITING: 0（立即执行）**

---

### 🔴 用户令 · 2026-12-28 · **换评测集为 13 benchmark（12 通用 + WaveView）**

> **用户原话**：「vision这边用这12个benchmark+WaveView吧：AI2D, BLINK, ChartQA, CountBench, DocVQA (val), InfoVQA (val), MMMU (val), MMMU-Pro (standard), MMStar, OCRBench, RealWorldQA, MME」

> **任务**：
>
> #### 1. 评测集更换为 13 个 benchmark
> - **12 个通用 VLM benchmark**：AI2D、BLINK、ChartQA、CountBench、DocVQA (val)、InfoVQA (val)、MMMU (val)、MMMU-Pro (standard)、MMStar、OCRBench、RealWorldQA、MME
> - **+ WaveView**（领域波形 VQA，保留）
> - 替代上一轮的 6 benchmark 集（ChartQA/DocVQA/MMMU/MME/OCRBench/WaveView）
> - 口径沿用：每 benchmark 同采样/同 prompt/同判分，报告写明 model / stage / benchmark / n / 评测脚本路径
>
> #### 2. 适用范围
> - 当前 630k+RiCEViT pipeline（watcher 存活，等 hf_iter_630000 落盘 NFS）已更新为 13 benchmark
> - `eval_rice.py` 已新增 7 个 loader（ai2d/blink/countbench/infovqa/mmmu_pro/mmstar/realworldqa）
> - 后续所有新 ckpt 的 pipeline 均使用这 13 benchmark
>
> #### 3. 交付
> - [ ] 630k+RiCEViT 三阶段训练完成后，13 benchmark 评测出分
> - [ ] 与 600k+RiCEViT（6 benchmark）对比时，至少 6 个重叠 benchmark 可比；新增 7 个 benchmark 作为扩展基线
> - [ ] 中文 HTML 报告 + 原始 JSON 落盘
> - [ ] 负结果照写
> - [ ] `MEMORY_VISION.md` 顶部更新 + daily 记录
>
> **WAITING: 1**（630k HF ckpt 待落盘 · watcher PID 4086735 存活轮询中）

---

> **用户原话**：「把评测集从 TextVQA、MMBench、VQAv2 换成 ChartQA、DocVQA、MMMU、MME、OCRBench。用 600k 做主干，RiCEViT 做视觉编码器重新训练，再次对比。」

> **任务**：
>
> #### 1. 评测集更换（替换 TextVQA / MMBench / VQAv2）
> - **去掉**：TextVQA、MMBench、VQAv2
> - **改用**（5 个 OCR/文档/图表/多学科理解基准）：
>   - **ChartQA**（图表问答）
>   - **DocVQA**（文档问答）
>   - **MMMU**（多学科大学级多模态理解）
>   - **MME**（综合多模态评测）
>   - **OCRBench**（OCR 综合）
> - WaveView 领域评测保留（与上轮同协议，可继续对比）
> - 口径沿用上轮：每 benchmark 同采样/同 prompt/同判分，报告写明 model / stage / benchmark / n / 评测脚本路径

> #### 2. 视觉编码器换成 RiCEViT
> - 用 **RiCEViT** 作为视觉编码器（替代原 SigLIP）
> - 模型来源/下载/路径请 vision 自行搜索确认（你有 web search 能力；本机无 `/nas_train`，不要依赖他人给的路径）

> #### 3. LLM 主干 = hf_iter_600000
> - LLM 主干用 `/nas_data/app.e0031982/models/baize2b/hf_iter_600000`
> - 方法沿用 LLaVA-OneVision 三阶段（Stage 1 projector → Stage 1.5 → Stage 2，同前参数）
> - 训练完成后用 **新的 5 个评测集** 出分，与 **600k + SigLIP** 的上轮结果对比

> #### 4. 交付
> - [x] 三阶段训练完成，每阶段 loss 曲线 + ckpt
> - [x] 5 个新 benchmark 分数（ChartQA / DocVQA / MMMU / MME / OCRBench）+ WaveView
> - [x] 中文 HTML 报告 + 原始 JSON 落盘（与 600k+SigLIP 对比）
> - [x] 负结果照写
> - [x] `MEMORY_VISION.md` 顶部更新 + daily 记录

> **GPU/排期**：自行安排（有 610k pipeline 在跑就先收尾，再排本令）
>
> **WAITING: 1**（610k HF ckpt 待落盘 · watcher PID 3701396 存活轮询中）

---

### 🔴 用户令 · 2026-12-21（已交付 ✅）· **把 baize2b 训练成 MLLM（LLaVA-OneVision-2.5 方法 · 三阶段）**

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

### 📦 已归档的近期令（原文见 `ARCHIVE_OPERATOR_VISION.md`）

> 以下令均已交付 ✅，原文已归档，不再读进上下文：
> - **2026-12-20** · 调研 4 个新评测集（Terminal Bench 4.1 / Terminal Bench Science 0.1 / OSWorld V2.1 / DeepSWE）+ ETA → `reports/report_new_benchmarks_survey_zh.html` ✅
> - **2026-12-19** · DSV41 1-bit L2 六集 (l2_avg=61.2%) + SWE-bench Verified Mini (39/50=78%) 评测 → `reports/report_dsv41_1bit_eval_zh.html` ✅
> - **2026-12-17 19:5x** · 继续提升 DSV41 1-bit 推理速度（cimi_search 5+ query · ik_llama.cpp AVX-512 → gen 9.5 t/s · 已知最高 15.0-15.6 ggml-org 全优化）✅
> - **2026-12-17 16:0x** · GPU6 单卡 ncmoe{8,10,12,14} 对照测速 ✅
> - **2026-12-16 17:3x** · 1-bit 下完后线程×内存驻留×GPU卸载对照测速 ✅
> - **2026-12-16 17:0x** · 1-bit 自己下（照 data 做法）→ 测本机 CPU 推理 ✅
> - **2026-12-16 12:0x** · 确认 MCP → 下载 1-bit → 测 CPU 推理速度 ✅
> - **2026-12-08 15:1x** · 写中文 HTML 进展报告 → `reports/report_vision_progress_20261208_zh.html` ✅
> - **2026-12-01 13:1x** · 方案 A 工具链阻塞解除（.75 有 HSPICE+FineSim）→ 更新方法论比较报告 ✅
> - **2026-12-01 10:5x** · 结构化方案调研：波形图 VQA 评测集生成方法比较 ✅
> - **2026-11-30 13:3x** · 三阶段实战：自建波形 VQA 评测集 → Qwen3.5-2B 基线 → 提升效果（P0-P14+V3 全闭合）✅
> - **2026-11-30 10:4x** · 深度调研计划书 ✅
> - **2026-11-28 21:3x** · .17 ops 中继启动 ✅
> - **2026-11-24 14:3x** · 合成波形数据调研 + SFT/RL 路线探索（P4/P5）✅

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
