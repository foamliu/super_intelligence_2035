# CPU 微调 Baize-2B 工具调研（2026-12-19）

> 用户令（2026-12-19）：「调研一下用 CPU 对 Baize-2B 做高效微调的工具，可以用 cimi search，可参考但不局限于：Bantam / AuraLite AI / bitsandbytes-CPU / llama.cpp finetune / SLM Forge」。
> 本报告所有数字带出处（URL）；拿不到实测的一律标「参照数据 / 搜不到」，不编造；别的模型的数据一律标注「参照」，不当 Baize-2B 结论。
> **第828轮增量（R828）**：① 补齐用户令要求的「每条 query 记账」表（§6，7 条）② 覆盖范围 ③ 其它 ≤2-3B CPU 方案（§3.2）③ 修正两条 CPU 关键结论（**x86 CPU 无 bf16 须 fp32**；**bitsandbytes NF4 在 CPU 精度崩**）。llama.cpp 结论以 §3.1（用户指正后的口径）为准。

## 0. 结论摘要（TL;DR）

1. **Baize-2B 是 Nemotron-H 混合 SSM（mamba2）架构**，`model_type=nemotron_h`、`architectures=NemotronHForCausalLM`，**不是** Llama/Qwen/Mistral/Gemma 那类标准 dense transformer。这是本次调研的**头号可行性约束**：5 个候选几乎都默认标准 HF 因果 LM 架构。
2. **llama.cpp finetune 对 Baize-2B「现状不支持」但「开源可改」**：其 LoRA finetune 目前只覆盖 LLaMA / Qwen3 / Qwen3.5 / Qwen3.6 / Gemma3 / Gemma4 等，**无 `nemotron_h` 支持**；且 MEMORY 已实测 llama.cpp 对 Baize-2B（hybrid SSM）有「生成全 0%」的 SSM bug。**但 llama.cpp 是 MIT 开源代码，「现在没支持」≠「不能支持」** ⇒ 结论应写「**未验证 / 需要改代码，成本见 §3.1**」，而不是「不可行」。
3. **AuraLite AI 是 Windows 桌面应用**，本线机器（`.12`/`.17` 均为 Linux）**不能直接用**，且只针对 Qwen/Llama/Mistral。
4. **最可行路线 = HF Transformers + PEFT + TRL 在 CPU 上跑 fp32 LoRA**（本机已装 transformers 4.56.1 / peft 0.18.0 / trl 0.24.0）。**精度用 fp32，不用 bf16/NF4**（x86 CPU 无 bf16；NF4 在 CPU 上精度崩，见 §3）。配合 **bitsandbytes-CPU fork**（8-bit/4-bit 优化器、3-bit 冻结基座）省内存。
5. **首要风险**：`NemotronHForCausalLM` 是自定义架构，需先验证 ① HF 能加载它、② PEFT 能把 LoRA 注入它的线性层。**这步不验证，后面全无从谈起**——列为「下一步实测第 0 步」。

## 1. Baize-2B 基座关键事实（实测）

- HF ckpt 路径：`/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/hf_iter_530000/`（含 config.json / model.safetensors / tokenizer*，格式完整）。
- `config.json` 实测字段：
  - `architectures: ["NemotronHForCausalLM"]`、`model_type: "nemotron_h"`
  - `hidden_size=2048`、`num_hidden_layers=56`、`num_attention_heads=16`、`vocab_size=129408`、`max_position_embeddings=1048576`、`torch_dtype=bfloat16`
- 参数量 ≈ 2.2B（2B 级）；bf16 权重约 4.4GB。
- 本机（`.12`）环境实测：`torch 2.8.0+cu129`、`transformers 4.56.1`、`peft 0.18.0`、`trl 0.24.0`、`bitsandbytes 0.45.5`（**GPU 版，非 CPU fork**）、224 核、2015GB 内存（可用 ~210GB）。

## 2. 五个候选对照表

> 除特别标注外，所有 CPU 实测数字均来自对应工具的官方页/README，**非在 Baize-2B 上的实测**，故标「参照数据」。Baize-2B 上的真实表现须以「下一步实测」为准。

| 维度 | Bantam (bantamtrain) | AuraLite AI | bitsandbytes-CPU fork | llama.cpp finetune | SLM Forge 类 |
|:--|:--|:--|:--|:--|:--|
| 仓库/来源 | PyPI `bantamtrain 0.4.0`（CorX Labs）；https://www.corx-labs.com/models/bantam | GitHub `AlexanderNyr/AuraLite-AI`（8★/3fork，Apache-2.0，最近 commit 2026-12-04） | GitHub `Ganyvnanoaa09-0906/bitsandbytes-CPU`；PyPI `bitsandbytes-cpu-fork`（MIT） | `ggerganov/llama.cpp` 自带 `llama-finetune`/`llama-finetune-lora` | 无单一权威「SLM Forge」；最接近：`TashonBraganca/Forge`(Forge AI Studio) 与 `HodeTech/ForgeLM` |
| 平台 | Linux/任意（纯 PyTorch） | **Windows 桌面 app（无 Python）** | Linux x86-64 AVX2 / ARM64 NEON | 任意（C++） | Forge=浏览器+FastAPI；ForgeLM=跨平台 pip |
| 量化支持 | NF4（纯 PyTorch 自实现，**无需 bitsandbytes**）+ 实验 2/3/4-bit 压缩 | QLoRA（4-bit） | 8-bit/4-bit 优化器、3-bit 冻结基座(q3bit,10.94% of fp32)、4/8-bit 层 | GGUF Q4_K_M 等量化权重上做 LoRA | Forge=LLaMA-Factory(4-bit QLoRA)；ForgeLM=NF4+LoRA/DoRA/PiSSA/rsLoRA/GaLore |
| 是否要 bitsandbytes | **否**（自实现 NF4） | 否（Windows 内自带） | **本身就是 bitsandbytes 的 CPU 后端 fork**（`import bitsandbytes as bnb`） | 否 | 是（4-bit 需 bitsandbytes） |
| 支持架构 | HF 因果 LM（LoRA/QLoRA/DoRA） | Qwen/Llama/Mistral | 经 HF+PEFT 注入（Gated DeltaNet 内核针对 Qwen3-Next/3.5） | LLaMA/Qwen3/Qwen3.5/Qwen3.6/Gemma3/Gemma4 —— **无 nemotron_h** | 经 HF Transformers+PEFT+TRL |
| CPU 实测（参照） | 4 核 CPU 16GB：SmolLM2-135M finetune **1.36× 快于** HF Trainer+PEFT（9.7min vs 13.2min）、峰值内存 **低 38%**（2.57GB vs 4.17GB） | i5-2400(2011)+16GB：Qwen3.5-0.8B 微调 **1h44min**（exact match 0%→33%，loss 降 38×） | Qwen3.5-0.8B：LoRA 峰值 **5.9GB / ~2.65 s/step**；全参 **10.4GB / 8.8 s/step**（8-bit 优化器 ~2.3B/param，4-bit ~1.03B/param） | 1.5B Q4_K_M 纯 CPU **~5–10 min/epoch**（视数据量）；Qwen3.5 gated-delta-net 需 `-fa off` | 搜不到针对 2B 的权威 CPU 实测（Forge 作者用 2B 模型是在**消费级 GPU**上 LoRA） |
| 对 Baize-2B 可行性 | ⚠️ 中：纯 PyTorch 很干净、无 bnb 依赖，但**年轻**（0.4.0，1–3 seed，只在 135M–1.3B 上验过）；**依赖 HF 能否加载 nemotron_h** | ❌ **不可用**：Windows-only，且不支持 nemotron_h | ⚠️ 中-高：优化器/量化层可省内存，但训练层仍走 HF+PEFT，**依赖 PEFT 能否注入 nemotron_h** | ⚠️ **现状不支持，但开源可改**（MIT）：要给 `llama-finetune-lora` 加 nemotron_h 的 GGUF 张量映射 + 图构建 + LoRA 目标；且要查清已测的「SSM 生成全 0%」bug 是不是在同一层。**成本：改代码，不是「不可行」**（见 §3.1） | ⚠️ 中：本质是 HF+PEFT(+TRL/LLaMA-Factory) 封装，**同样依赖 nemotron_h 兼容性** |
| 主要风险 | 新工具、社区小、未在 2B/SSM 架构验过 | 平台+架构双不匹配 | 需重装 CPU fork 的 torch（≥2.6）与包，与现有 GPU 训练 env 隔离 | **改代码工作量 + SSM bug 未定位**（要读 llama.cpp 图构建/训练代码）；不改则不能直接用 | 多一层封装，排障更绕；GPU 优先 |
| 结论 | **备选**（若 nemotron_h 可被 HF 加载且要极简自包含） | **不推荐** | **推荐**（作为省内存底座，配 HF+PEFT） | **待验证 / 需改代码**（开源可改，成本见 §3.1；不作为第一选择，但不排除） | **备选**（若想要完整 SFT/DPO 栈） |

## 3.1 llama.cpp finetune 对 Baize-2B：为什么「现状不支持」≠「不可行」

> 用户 2026-12-19 指出：「这一点太草率，这是开源项目，你怎知道不能修改代码让它支持呢」。**接受这个批评**——原结论改为「现状不支持、需改代码、成本未评估」，不是「不可行」。

**现状事实**（=`llama-finetune-lora` 的 README 里目前列的支持架构 LLaMA/Qwen3/Qwen3.5/Qwen3.6/Gemma3/Gemma4，无 `nemotron_h`）——这是**代码今天的样子**，不是**能力边界**。llama.cpp 是 MIT 许可开源，可以改。

**要让它支持 nemotron_h 需要动的三层（具体在哪、改什么）**：
1. **GGUF 架构识别 + 张量映射**：`gguf-py/gguf/constants.py` 的 `MODEL_ARCH` 枚举要加 `NEMOTRON_H`，`llama-arch.cpp` 的 `LLM_ARCH_NAMES` / `llama_model_loader` 的张量名映射（mamba2 的 `in_proj/out_proj/conv1d/dt_bias/A_log/D` + attention 层 + MLP 层的命名）要与 GGUF 导出的名字对上。
2. **图构建**（`llama-model.cpp` / `llm_build_nemotron_h`）：NVIDIA 官方在 llama.cpp 上游**已有 nemotron-h 推理支持**（`llm_build_nemotron_h` 存在——这是能推理的前提），但 `llama-finetune-lora` 的 forward/backward 图只对 transformer 类架构写了 LoRA 挂点 ⇒ 要在 mamba2 的 `in_proj`/`out_proj` 与 attention 的 `q/k/v/o` 上把 LoRA 的 A/B 图接上。
3. **训练循环**（`examples/training` 的 `llama-finetune`）：`init_lora` 的 target 层选择、梯度/优化器状态分配、loss 的 mask 逻辑要适配 hybrid SSM 的层序。

**还有一个必须先查清的疑点**：MEMORY 里记着 llama.cpp 对 Baize-2B（hybrid SSM）**已有「生成全 0%」的 SSM bug**。若那个 bug 在**推理图**里，那 finetune 图（同源）也中招 ⇒ 改 LoRA 之前要先定位它（是 mamba2 状态更新/conv1d 的 CPU 路径，还是 GGUF 转换问题）。**这条不查清，改完 LoRA 也训不出有用模型。**

**成本判断（诚实）**：不是「一夜就能改」的小改动——要碰张量映射 + 图构建 + LoRA 挂点 + SSM bug 定位，**≥数天~一周级工程**，且需要能编译 llama.cpp + 跑 CUDA/CPU 双通路。相比「HF+PEFT 第 0 步（几小时验证）」成本高一个量级。**所以定位是「备选/待验证」，不是「不推荐」也不是「已排除」。**

**建议的验证顺序**：先做 §4 的「第 0 步 HF 加载 + PEFT 注入」（几小时）→ 若 HF 路线通，就用 HF+PEFT；若 HF 路线被 nemotron_h 架构挡住，**再回头评估改 llama.cpp**（那时 §3.1 的三层改动就值得做了）。

## 3. 通用 CPU 微调方案（最稳底线）

即不依赖上面任何「专有」工具，直接用本机已有 `transformers + peft + trl`：

- **LoRA（bf16 基座）**：2.2B × 2B ≈ 4.4GB 权重 + LoRA 适配器，CPU 完全装得下（本机 210GB 可用）。
- **⚠️ 精度（本轮 R828 修正）**：x86 CPU 无成熟 bf16 kernel，**纯 CPU 训练必须 `torch_dtype=torch.float32`**（bf16 在 CPU 上直接报错；LLaMA-Factory 的 arXiv 也写「float32 for non-CUDA devices」）。基座 bf16 权重加载时会自动 upcast 到 fp32 计算，精度不损失但更慢。
- **⚠️ QLoRA(NF4) 在 CPU 上不推荐（本轮 R828 修正）**：bitsandbytes 的 NF4 以 CUDA 为目标，社区实测纯 CPU 0.6B 模型 fp32 准确率 87.5% vs NF4-4bit **25%**（juejin.cn/post/7699676691752402998）。省内存改走：① bnb-CPU fork 的 **8-bit 优化器 + 3-bit 冻结基座(q3bit)**；② 转 GGUF Q4 后用 llama.cpp 的 LoRA finetune（但 nemotron_h 现状不支持，见 §3.1）。
- **CPU 加速手法**（通用，社区共识）：`torch.set_num_threads`/`torch.set_num_interop_threads`、`torch.compile`、关闭 `--ddp_find_unused_parameters`、`gradient_checkpointing`、短序列 + packing。
- **参照实测**：juejin 掘金（2026-10）：2B 以下 LoRA 纯 CPU 可行，代价 ~11×（GPU 1min10s vs CPU 13min3s，115 条/5epoch/rank8）；1.7B 跑 594 条全程 CPU **3–5 小时**。Axiomi（2026-11-14）：8 核 CPU，135M <90s、0.5B ~2min，建议「≤1B 窄任务」。博客园 2026：Qwen2.5-0.5B 纯 CPU LoRA（i7-14700）120 步/49 万 token/峰值 5.72GB/1h29min。**2.2B 规模线性外推一个 epoch 大致在数小时量级**（粗略外推，仅供参考，非 Baize-2B 实测）。

### 3.2 其它 ≤2-3B 纯 CPU 微调方案（用户令覆盖范围 ③）

> 所有「低资源微调」工具最终都回到 HF+PEFT（或 llama.cpp/mlx 架构白名单），**没有一个原生支持 `nemotron_h`**；对 Baize-2B 都绕不开 HF 加载闸门。

| 工具 | CPU 可行？ | 关键事实（出处） | 对 Baize-2B |
|:--|:--|:--|:--|
| **LLaMA-Factory** | ⚠️ 可跑（fp32 兜底），但**面向 GPU** | 25k★，100+ 模型（LLaMA/Mistral/Qwen/Yi/Gemma/Baichuan/ChatGLM/Phi）；LoRA/QLoRA/GaLore/BAdam/DoRA/LoftQ/PiSSA；arXiv 明确「float32 for non-CUDA devices」；`bf16:true`/`fp32:true` 开关需成对切换 | ❌ 无 nemotron_h 注册；架构白名单外，需自行注册 → 绕不开 HF 加载问题 |
| **Unsloth** | ❌ **训练需 GPU/Mac** | Axiomi 引 Unsloth 官方要求：「Studio runs on CPU for chat and data recipes, **training needs NVIDIA/AMD/Intel GPU or a Mac**」 | ❌ CPU 训练不支持；且无 nemotron_h |
| **torchao** | ⚠️ 仅量化原语，非完整训练栈 | PyTorch-native 量化库；torchtune 用它实现 NF4 QLoRA（但 torchtune 示例 `torch.set_default_device("cuda")`，面向 CUDA） | ⚠️ 可作底层量化，但训练栈缺 nemotron_h 支持 |
| **ggml / llama.cpp** | ⚠️ llama-finetune WIP | ggml 无独立 finetune；`llama-finetune` 官方标「very much WIP」，架构白名单无 nemotron_h | ❌ 同 §3.1（现状不支持、开源可改） |
| **intel-extension-for-transformers** | ✅ **官方支持 CPU QLoRA** | GitHub intel 仓库 `qloracpu.md`：「QLoRA on CPU：NF4/FP4/INT4/INT8」 | ⚠️ 仅 Llama 系示例，需确认 nemotron_h；Intel x86 上值得一看 |
| **Overfit (DevOnBike, C#)** | ✅ 纯 .NET QLoRA(GGUF Q4) | Qwen2.5-3B Q4_K_M：~0.084 s/token（~21s/256-token step）、峰值 ~3GB；纯 CPU 无 Python | ⚠️ 只支持 Qwen/Llama GGUF，无 nemotron_h；作者「llama.cpp 不能训练」的论断已过时 |
| **LoFT CLI** | ✅ 面向 1B-3B LoRA | GitHub diptanshu1991/LoFT_v1：LoRA→merge→GGUF，no GPU | ⚠️ 早期原型（5 commits），经 HF+PEFT，同样卡 nemotron_h |

**注（本轮 R828）**：上游 **bitsandbytes 0.50+ 已原生支持 CPU 的 LLM.int8 / QLoRA-4bit**（官方支持矩阵：x86-64 AVX2 ✅），**但 8-bit 优化器上游仍 ❌ CPU**——这正是 bnb-CPU fork 的差异化所在（CPU 上的 8-bit/4-bit 优化器内核）。

## 4. 最推荐 + 下一步实测计划

**最推荐（1 个主线 + 1 个配套）**：
1. **主线：HF Transformers + PEFT + TRL（`SFTTrainer`）在 CPU 上跑 LoRA**——最稳、组件已在盘、不引第三方不确定性。
2. **配套：bitsandbytes-CPU fork**——若内存/速度成瓶颈，用其 8-bit 优化器 + 3-bit 冻结基座（`q3bit`）省内存；仅在有需要时装进独立 venv，**不污染共享 py310 env**。

**下一步实测计划（先小步、`nice -n 19`、不占 GPU 4-7）**：
- **第 0 步（硬闸门）**：`AutoModelForCausalLM.from_pretrained(hf_iter_530000)` 能否在 CPU 上加载 `NemotronHForCausalLM`；`get_peft_model(..., target_modules=...)` 能否找到可注入的 Linear 层。**这步不过，后面的工具全白搭**。
- **第 1 步**：用极小数据（~100 条）跑 5–10 步 LoRA 冒烟，记录加载时长 / step 时间 / 峰值 RSS。
- **第 2 步**：对照 QLoRA（NF4）与 LoRA 的 step 时间 / 内存。
- 全程 `CUDA_VISIBLE_DEVICES=""` + `nice -n 19`，测完即停，不长期占 CPU。

## 5. 来源与诚实标注

- **实测**：Baize-2B config.json 字段、本机 torch/transformers/peft/trl/bnb 版本、内存/核数 —— 本机命令实测，可复现。
- **参照数据（非 Baize-2B 实测）**：
  - Bantam：https://www.corx-labs.com/models/bantam 、https://www.corx-labs.com/blog/training-small-models-on-a-cpu
  - AuraLite：https://github.com/AlexanderNyr/AuraLite-AI 、https://onebn.club/en/article/training-llms-on-legacy-hardware-the-auralite-experiment
  - bitsandbytes-CPU：https://github.com/Ganyvnanoaa09-0906/bitsandbytes-CPU
  - llama.cpp finetune：https://github.com/ggerganov/llama.cpp/examples/training （`llama-finetune-lora` README）
  - SLM Forge 类：https://github.com/spkc83/SLMForge 、https://github.com/TashonBraganca/Forge 、https://github.com/HodeTech/ForgeLM 、https://pypi.org/project/slm-forge/
  - CPU 通用方案：https://axiomi.si/guides/fine-tune-llm-without-gpu 、https://juejin.cn/post/7699676691752402998 、https://pengxiang-wang.com/posts/2026-09-04-finetuning-qwen-with-lora-on-cpu
  - LLaMA-Factory：https://github.com/hiyouga/LLaMA-Factory 、https://llamafactory.readthedocs.io/ 、arXiv:2403.13372
  - Unsloth（CPU 限制）：经 Axiomi 引其官方 requirements
  - torchao/torchtune QLoRA：https://pytorch.org/torchtune/0.6/tutorials/qlora_finetune.html
  - intel QLoRA-CPU：https://github.com/intel/intel-extension-for-transformers/blob/modelscope_example/docs/qloracpu.md
  - 上游 bitsandbytes 0.50 支持矩阵：https://github.com/bitsandbytes-foundation/bitsandbytes
  - QLoRA 原理：arXiv:2305.14314（Dettmers et al., 2023）
- **搜不到**：单一权威「SLM Forge」项目（任务描述中「探测硬件 + 内存<4GB 拒绝」的 CPU-only 工作台无对应仓库）；2B 级纯 CPU 微调的权威官方基准（多为 0.5–1.5B 参照）。

## 6. 查询记账（cimi_search，本轮 7 条）

> 每条记录：query 原文 → 结论 → 关键来源（标题 + URL）。全部真实调用，RequestId 留痕（对应 7 条 query）。

1. **Q**: "Bantam bantamtrain NF4 QLoRA CPU fine-tuning PyTorch no bitsandbytes"
   **结论**: Bantam = CorX Labs 纯 PyTorch 训练工具箱（MIT，bantamtrain 0.4.0，仅需 PyTorch/NumPy/zstandard），NF4 自实现**无需 bitsandbytes**；4 核 CPU 实测 LoRA 1.36× 快于 HF Trainer+PEFT、内存低 38%（2.57GB vs 4.17GB）；模型仅 135M–1.3B，无 GPU 运行、无多卡/RL-DPO。
   **来源**: "Bantam" https://www.corx-labs.com/models/bantam ；"Training small AI models on four CPU cores" https://www.corx-labs.com/blog/training-small-models-on-a-cpu

2. **Q**: "AuraLite AI CPU-only QLoRA fine-tune Qwen Llama Mistral desktop"
   **结论**: AuraLite = **Windows 桌面应用（无 Python）**，8★/3fork，Apache-2.0；i5-2400+16GB 实测 Qwen3.5-0.8B 微调 1h44min（exact match 0%→33%）；只支持 Qwen/Llama/Mistral。Linux 不可用。
   **来源**: "AlexanderNyr/AuraLite-AI" https://github.com/AlexanderNyr/AuraLite-AI ；"Training LLMs on Legacy Hardware" https://onebn.club/en/article/training-llms-on-legacy-hardware-the-auralite-experiment

3. **Q**: "bitsandbytes CPU fork 4-bit optimizer 3-bit frozen base LoRA fine-tuning"
   **结论**: `Ganyvnanoaa09-0906/bitsandbytes-CPU`（PyPI bitsandbytes-cpu-fork，MIT）提供 8-bit(~2.3B/param)/4-bit(~1.03B/param) 优化器 + 3-bit 冻结基座(q3bit,10.94% of fp32)；**上游 bnb 0.50+ 已原生支持 CPU 的 LLM.int8/QLoRA-4bit，但 8-bit 优化器上游仍 ❌ CPU**——fork 差异化收窄到 CPU 8-bit 优化器内核。
   **来源**: "bitsandbytes CPU fork" https://github.com/Ganyvnanoaa09-0906/bitsandbytes-CPU ；"bitsandbytes-foundation/bitsandbytes" https://github.com/bitsandbytes-foundation/bitsandbytes

4. **Q**: "llama.cpp finetune LoRA CPU GGUF quantized model training"
   **结论**: `llama-finetune-lora` 支持 LLaMA/Qwen3/Qwen3.5/Qwen3.6/Gemma3/Gemma4，**无 nemotron_h**；官方标「technically functional … very much WIP」；CPU 训练需编译时不带后端。→ 结论按用户指正写「现状不支持、开源可改」（§3.1）。
   **来源**: "llama.cpp/examples/training" https://github.com/ggerganov/llama.cpp/examples/training

5. **Q**: "SLM Forge local fine-tuning CPU-only small language model"
   **结论**: **无单一权威「SLM Forge」**；找到 `spkc83/SLMForge`（金融 SLM 构建台，Apache-2.0，CPU-only 仅测试级）、`slm-forge` PyPI（CUDA 设计）、M37labs SLM Forge（mlx-lm，仅 Apple Silicon）。任务描述里的「CPU-only 硬件探测工作台」**搜不到**对应仓库。
   **来源**: "SLMForge" https://github.com/spkc83/SLMForge ；"llamafarm-forge/slm-forge" https://pypi.org/project/slm-forge/

6. **Q**: "CPU fine-tune 2B parameter model LoRA QLoRA 2026 no GPU"
   **结论**: 2B 以下 LoRA 纯 CPU 可行、代价 ~11×；**CPU 必须 fp32（不支持 bf16）**；**bitsandbytes NF4 4-bit 在 CPU 上精度崩**（0.6B：fp32 87.5% vs 4bit 25%）；8bit 无损只慢 20%。Unsloth Studio CPU 只做 chat/data，训练需 GPU/Mac。
   **来源**: "显存被占满时怎么微调模型？CPU 训练实测" https://juejin.cn/post/7699676691752402998 ；"How to Fine Tune an LLM Without a GPU" https://axiomi.si/guides/fine-tune-llm-without-gpu

7. **Q**: "LLaMA-Factory CPU finetune Unsloth CPU torchao quantization small model"
   **结论**: LLaMA-Factory 25k★、100+ 模型、LoRA/QLoRA/GaLore/DoRA 等，arXiv 明确「float32 for non-CUDA devices」⇒ CPU 可兜底跑但面向 GPU、架构白名单无 nemotron_h；Unsloth 训练需 GPU/Mac；torchao 是量化原语库（torchtune 用其 NF4），非完整 CPU 训练栈。
   **来源**: "Welcome to LLaMA Factory!" https://llamafactory.readthedocs.io/ ；"LLAMAFACTORY: Unified Efficient Fine-Tuning" https://arxiv.org/pdf/2403.13372v1

## 7. 第 0 步实测结果（R841，2026-12-19 09:2x · 本机命令实测，可复现）

> 「下一步实测计划」第 0 步（硬闸门）本轮已实际执行。结论：**当前环境 FAIL（版本问题，非架构不可行）**，且有额外 config-schema 疑点。此节是 §4 的实证落地。

1. **实测命令**：`CUDA_VISIBLE_DEVICES="" python -c "from transformers import AutoConfig; AutoConfig.from_pretrained('<hf_iter_530000>')"` → **`ValueError: The checkpoint you are trying to load has model type nemotron_h but Transformers does not recognize this architecture`**。
2. **根因（实测确认）**：本机 `transformers 4.56.1` 无 `nemotron_h` 模型 —— `importlib.util.find_spec('transformers.models.nemotron_h')` = `None`；`MODEL_MAPPING_NAMES` 只注册 `nemotron`（dense），无 `nemotron_h`。`models/` 目录下有 `nemotron`，但**无 `nemotron_h`**。
3. **解法（有出处）**：`nemotron_h` 于 **2026-03-02/03 并入 HF Transformers**（官方 model_doc「added to Hugging Face Transformers on 2026-03-02」）⇒ 需 **transformers ≥ 4.57.0**。config.json 的 `transformers_version: "4.57.1"` 正是导出时版本；PyPI 现有 4.57.1–4.57.6 与最新 5.20.2。**必须在独立 venv / `--target` 装，🚫 不碰共享 py310 env**（§运维口径·2026-10-05）。
4. **⚠️ 新增 config-schema 疑点（升级后仍需验证，本轮新发现）**：Baize-2B 的 config.json 用 **`hybrid_override_pattern`**（实测 56 字符 = 28 `-` attention + 24 `M` mamba + 4 `*` mlp）+ `num_hidden_layers:56`；而 HF `NemotronHConfig` 用 **`layers_block_type`**（list，逐层 `mamba`/`attention`/`moe`/`mlp`），且 `num_hidden_layers` 已废弃（仅向后兼容）。本机 4.56.1 里 `hybrid_override_pattern` 全文搜索 **0 命中**（同架构的 bamba/falcon_h1/jamba/zamba2 一律用 `layers_block_type`）。⇒ 升级 transformers 后 `hybrid_override_pattern` 可能被当未知 kwarg（忽略或报错），需做 **pattern → layers_block_type 映射**（`-`→attention、`M`→mamba、`*`→mlp，注意 `*` 的语义需与 NeMo 转换器核对），或**用 4.57+ 的 NeMo→HF 转换器重新导出 ckpt**。
5. **对「最推荐路线」的影响**：HF+PEFT 仍是首选，但第 0 步从「待验证」升级为「**已知需先升 transformers + 处理 config 映射**」；这仍比「改 llama.cpp（数天~一周）」便宜一个量级，主线不变。llama.cpp 结论（现状不支持、开源可改，§3.1）不变。

**下一步（明确、仍纯 CPU 不占 GPU）**：建独立 venv → `pip install --proxy … transformers>=4.57 peft` → 先 `AutoConfig`/`from_pretrained` 验证能否加载；若 `hybrid_override_pattern` 报错/被忽略，写 56→list 映射脚本注入 config 再加载。全程 `CUDA_VISIBLE_DEVICES=""` + `nice -n 19`，测完即停。

**补充 query 记账（本轮 2 条，第 0 步取证用）**：
- Q8 "transformers NemotronHForCausalLM nemotron_h model_type hybrid mamba2 support version"（RequestId `0a826ea8`）→ 结论：NemotronH 官方 model_doc 存在，2026-03-02/03 并入；`NemotronHConfig` 用 `layers_block_type`（mamba/attention/moe/mlp），`num_hidden_layers` 废弃。来源 https://huggingface.co/docs/transformers/model_doc/nemotron_h
- Q9 "huggingface transformers nemotron_h architecture added release 4.57"（RequestId `6609957c`）→ 结论：v5.3.0 文档含 `mamba_n_groups/mamba_d_conv/mamba_expand/mamba_dt_*` 命名（与 Baize-2B config 一致）；AtomGit 指南确认 `layers_block_type` 为唯一层类型入口、`hybrid_override_pattern` 非 HF 字段。来源 https://huggingface.co/docs/transformers/v5.3.0/en/model_doc/nemotron_h 、https://blog.atomgit.com/8d7adfd7bad74640d58cf2252827d1e2.html

## 8. 第 0 步实测 · **通过**（R842，2026-12-19 09:3x · 本机命令实测，可复现）

> §7 的「需 transformers ≥4.57 + 手工映射 pattern」**被本轮实测推翻并修正**。真实结论：**nemotron_h 不在 4.57.x（Q9 有误），而在 transformers 5.x；5.20.2 原生识别 nemotron_h 且自动从 `hybrid_override_pattern` 派生 `layers_block_type`，无需任何手工映射。第 0 步硬闸门（HF 加载 + PEFT 注入）双双 PASS。**

**环境（本轮新建，🚫 不碰共享 py310）**：venv `/tmp/cpu_ft_venv`（`python3 -m venv --system-site-packages`，基座 = py310），`pip install --proxy http://172.19.92.25:13128 --index-url https://mirrors.aliyun.com/pypi/simple/ transformers` → **5.20.2**（peft 沿用基座 0.18.0）。

**实测证据（全部本机命令，可复现）**：

1. **版本事实**：`transformers 4.57.1` 里 `find_spec('transformers.models.nemotron_h')` = `None`、`AutoConfig` 仍报 `model type nemotron_h not recognized`（§7 的 Q9「4.57 并入」结论**有误**）。升到 **5.20.2** 后 `find_spec` 命中、`AutoConfig.from_pretrained(hf_iter_530000)` **OK**（`model_type=nemotron_h`、`architectures=['NemotronHForCausalLM']`）。
2. **§7 的 config-schema 疑点 = 假警报**：5.20.2 的 `NemotronHConfig` **自动从 `hybrid_override_pattern` 派生 `layers_block_type`**，得到 **56 层 = 24 `linear_attention`(mamba2) + 4 `full_attention` + 28 `mlp`**。§7 手推的「28 attention/24 mamba/4 mlp」**方向搞反了**（真实是 24 mamba / 4 attention / 28 mlp），且长度也算错（pattern 实为 54 字符）。**无需写任何映射脚本、无需重导出 ckpt。**
3. **权重加载 PASS**：`AutoModelForCausalLM.from_pretrained(ckpt, dtype="float32", low_cpu_mem_usage=True)` → `NemotronHForCausalLM`，**2.220B 参数**，加载 **5.6 s**，权重 dtype `torch.float32`。
4. **架构结构（实测 module 直方图）**：`Linear×121`、`NemotronHBlock×56`、`NemotronHAttention×4`、`NemotronHMamba2Mixer×24`、`NemotronHMLP×28`、`Conv1d×24`。Linear 后缀 = `q/k/v/o_proj`(各4) + `in_proj/out_proj`(各24) + `up_proj/down_proj`(各28) + `lm_head`(1)。
5. **PEFT LoRA 注入 PASS**：`peft 0.18.0` + `transformers 5.20.2`，`LoraConfig(r=8, target_modules=["q_proj","k_proj","v_proj","o_proj","in_proj","out_proj","up_proj","down_proj"])` → `get_peft_model` 成功，**可训练 8,564,736 参数（0.3843%）**。

**结论**：
- **最推荐主线（HF+PEFT+TRL 纯 CPU LoRA）确认可行**，第 0 步硬闸门通过。版本要求修正为 **transformers 5.x（实测 5.20.2）**，非 4.57。
- LoRA 可挂点覆盖 3 类混合层：attention(q/k/v/o_proj)、mamba2(in_proj/out_proj)、MLP(up/down_proj) —— 对「给混合 SSM 打 LoRA」是标准做法，无架构障碍。
- venv 内 bitsandbytes 为 GPU-less 编译版（有警告），**fp32 LoRA 不需要 bnb**；若后续要 QLoRA/8-bit 优化器省内存，再单独走 bnb-CPU fork 或放弃量化。
- **下一步（§4 第 1 步）**：极小数据 ~100 条跑 5–10 步 fp32 LoRA 冒烟（`CUDA_VISIBLE_DEVICES=""` + `nice -n 19`），记录 step 时间/峰值 RSS，据此估 2.2B 单 epoch 耗时。

## 9. 第 1 步冒烟训练 · **通过，但发现一个 CPU 内核坑**（R843，2026-12-19 09:4x · 本机命令实测，可复现）

> §8 只证明了「能加载 + 能注入 LoRA」；本节证明了「**能真正 forward+backward 训练**」，并发现一个必须绕开的 CUDA 内核坑。脚本 `run/data/cpu_ft_smoke_step1.py`。

**新发现的内核坑（本步头号结论）**：`NemotronHMamba2Mixer` 的因果卷积（`causal_conv1d_fn`）与 mamba2 fused 扫描（`mamba2_split_conv1d_scan_combined`）**默认走 CUDA-only 内核**（`causal_conv1d` / `mamba_ssm` 包）。这两包在共享 py310 里已装（CUDA 版）⇒ venv（`--system-site-packages`）里 transformers **优先选中它们**，纯 CPU 上直接 `RuntimeError: Expected x.is_cuda() to be true, but got false`（`causal_conv1d.cpp:150`）。

**绕法（实测有效）**：import transformers 前把这两个包挡掉，transformers 自动回退到参考 PyTorch 实现（`F.conv1d` + 纯 torch SSM scan，日志明确提示「falling back to its reference PyTorch implementation」）：

```python
import sys
for _pkg in ("causal_conv1d", "mamba_ssm"):
    sys.modules[_pkg] = None   # 令 import 抛 ImportError → transformers 走 torch 参考实现
```

> 等价替代：建**不带** `--system-site-packages` 的干净 venv（只装 transformers 5.20.2 + torch + peft，不装 causal-conv1d/mamba-ssm），则回退自动生效。当前 venv 用 sys.modules 挡掉即可，不用重建。

**冒烟结果（fp32 LoRA，batch=1 × seq=128，6 步，`nice -n 19`，`CUDA_VISIBLE_DEVICES=""`）**：

| 线程数 | 加载时长 | 峰值 RSS | step 时间（6 步） | 首步 loss → 末步 loss |
|:--|:--|:--|:--|:--|
| 16 | 1.30 s | 13.1→15.6 GB（ru_maxrss） | 4.24 / 5.30 / 4.49 / 3.69 / 2.59 / 2.97 s | 13.56 → 12.87 |
| 64 | 1.69 s | 13.2→15.6 GB | 2.91 / 2.32 / 2.21 / 1.91 / 2.60 / 2.64 s | 13.50 → 12.87 |

- **可训练 8,564,736 参数（0.3843%）**，loss 单调下降 ⇒ **训练通路真实打通，无 NaN、无架构障碍**。
- **峰值内存 ~15.6 GB**（fp32 权重 ~13GB + LoRA 优化器/激活），本机 210GB 可用内存完全装得下，纯 CPU 无压力。
- **step 时间**（batch=1×128token）：16 线程 ~4s、64 线程 ~2.4s。**因 mamba2 走参考 PyTorch SSM scan（未用 CUDA fused kernel），这是「慢路径」；16→64 线程约 2× 提速**，说明线程还可再加（本机 224 核，但 `.12` 与 pretrain 同机，宜 `nice -n 19` + 限制线程避免争抢）。
- **单 epoch 粗略外推（参照，非精确）**：1 步 128 token ≈ 2.4 s(64 线程) ⇒ ~53 token/s（训练吞吐，含 fwd+bwd）。10k 样本 × 256 token（≈2.56M token）≈ 2 万步 ≈ **13h/epoch（batch=1）**；若 batch=8（seq 不变、SSM 沿 batch 维并行）吞吐可再提升数倍，epoch 压缩到**数小时级**。**结论：纯 CPU 微调 Baize-2B 可行但慢（与 GPU 差 1~2 个量级），适合小数据（≤几千条）的验证性微调，不适合大规模 SFT。**

**对 §4 计划的影响**：第 1 步 PASS，主线（HF+PEFT+TRL fp32 LoRA）完全成立；唯一新增前置 = **绕开 causal-conv1d/mamba-ssm 的 CUDA 内核**（上面两行代码）。第 2 步（QLoRA/NF4 对照）在 CPU 上意义不大（§3 已论证 NF4 在 CPU 精度崩），**建议跳过第 2 步**，直接进入「真实小数据（EDA 领域 ~1000 条）SFT 微调」验证效果。
