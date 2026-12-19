# CPU 微调 Baize-2B 工具调研（2026-12-19）

> 用户令（2026-12-19）：「调研一下用 CPU 对 Baize-2B 做高效微调的工具，可以用 cimi search，可参考但不局限于：Bantam / AuraLite AI / bitsandbytes-CPU / llama.cpp finetune / SLM Forge」。
> 本报告所有数字带出处（URL）；拿不到实测的一律标「参照数据 / 搜不到」，不编造。

## 0. 结论摘要（TL;DR）

1. **Baize-2B 是 Nemotron-H 混合 SSM（mamba2）架构**，`model_type=nemotron_h`、`architectures=NemotronHForCausalLM`，**不是** Llama/Qwen/Mistral/Gemma 那类标准 dense transformer。这是本次调研的**头号可行性约束**：5 个候选几乎都默认标准 HF 因果 LM 架构。
2. **llama.cpp finetune 对 Baize-2B「现状不支持」但「开源可改」**：其 LoRA finetune 目前只覆盖 LLaMA / Qwen3 / Qwen3.5 / Qwen3.6 / Gemma3 / Gemma4 等，**无 `nemotron_h` 支持**；且 MEMORY 已实测 llama.cpp 对 Baize-2B（hybrid SSM）有「生成全 0%」的 SSM bug。**但 llama.cpp 是 MIT 开源代码，「现在没支持」≠「不能支持」** ⇒ 结论应写「**未验证 / 需要改代码，成本见 §3.1**」，而不是「不可行」。
3. **AuraLite AI 是 Windows 桌面应用**，本线机器（`.12`/`.17` 均为 Linux）**不能直接用**，且只针对 Qwen/Llama/Mistral。
4. **最可行路线 = HF Transformers + PEFT + TRL 在 CPU 上跑 LoRA/QLoRA**（本机已装 transformers 4.56.1 / peft 0.18.0 / trl 0.24.0）。配合 **bitsandbytes-CPU fork**（8-bit/4-bit 优化器、3-bit 冻结基座）可进一步省内存。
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
- **QLoRA（NF4 基座）**：基座权重 ~0.5B/param ≈ 1.1GB，进一步省内存；需 bitsandbytes（本机已有 0.45.5，但为 GPU 版，CPU NF4 需确认；替代 = Bantam 自实现 NF4 或 bnb-CPU fork）。
- **CPU 加速手法**（通用，出处为社区共识）：`torch.compile`、`torch.set_num_threads`/`torch.set_num_interop_threads`、`--ddp_find_unused_parameters` 关闭、`bf16 autocast`（x86 无 bf16 硬件则退回 fp32）、`gradient_checkpointing`。
- 参照：博客园 2026-07 实测 Qwen2.5-0.5B 纯 CPU LoRA（i7-14700）：120 步 / 49 万 token / 峰值内存 5.72GB / 1h29min（https://pengxiang-wang.com/posts/2026-09-04-finetuning-qwen-with-lora-on-cpu）——**2.2B 规模线性放大后，一个 epoch 大致在数小时量级**（粗略外推，仅供参考，非 Baize-2B 实测）。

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
  - SLM Forge 类：https://github.com/TashonBraganca/Forge 、https://github.com/HodeTech/ForgeLM
  - QLoRA 原理：arXiv:2305.14314（Dettmers et al., 2023）
- **搜不到**：单一权威「SLM Forge」项目；2B 级纯 CPU 微调的权威官方基准（多为 0.5–1.5B 参照）。
