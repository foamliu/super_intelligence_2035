# Baize-2B 检查点分析方法调研报告

> 用户令 2026-12-20：调研「对 Baize-2B 检查点做分析」的现成方法 + 能得出的结论。
> 交付人：data。日期：2026-12-20。**纯 CPU 不占 GPU**（GPU4-5=posttrain SFT、GPU6-7=vision，🚫不碰）。
> 纪律：所有来源均经 cimi_search 核实，逐条记账（query 原文 + 结论 + 来源 URL）；搜不到的写「搜不到」；区分「确认的事实」与「推断」。

---

## 0. 一句话结论（先看这个）

1. **Baize-2B = Nemotron-H 混合 SSM**（mamba2 + attention 混合，56 层，`model_type=nemotron_h`），**不是标准 dense transformer** ⇒ 大量「为 GPT/LLaMA 写的可解释性工具」**直接用不了**。
2. 但本机 ckpt 有**两种格式**：NeMo distcp（`checkpoints/iter_*/*.distcp`，读不了 SafeTensors 工具）和 **HF SafeTensors 转换版（`hf_iter_*/model.safetensors`，82 个点、单文件 ~4.4GB）** ⇒ 所有「只读 SafeTensors」的工具（ckptkit / ckpt-lens / modeldelta / WeightWatcher）**都能在 HF 版上跑**。
3. **最值钱的三类结论**，对应三种工具，全部 CPU 可行、本机可做：
   - **结构/参数量检视** → `ckptkit` / `ckpt-lens`（毫秒级读 header，不加载权重）。
   - **训练健康度（过拟合/欠拟合/退化）** → `WeightWatcher` 的 α 幂律谱（mamba2 的 in_proj/out_proj、attention 的 q/k/v/o、MLP 的 up/down 都是 Linear，可算 α）。
   - **ckpt 差异 / 中间检查点轨迹** → `modeldelta`（逐层 ΔW/‖W‖、余弦相似度、SVD 有效秩、诊断标签；CPU-only、流式读张量）。
4. **可解释性/机制探测**：标准 TransformerLens/CircuitKIT **不支持 mamba2**；但 **TransformerLens 官方新出的 TransformerBridge 明确宣称支持 NemotronH / mamba2 混合**（`compute_ssm_effective_attention()` / `compute_ssm_state()`），是本线最值得跟进的「研究前沿」入口（**已确认存在，未本机实测**）。

---

## 1. 本机 Baize-2B ckpt 盘点（实测，非推断）

| 格式 | 路径 | 数量 | 内容 | 能否被 SafeTensors 工具读 |
|:--|:--|:--|:--|:--|
| **NeMo distcp** | `/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/checkpoints/iter_XXXXXXX/` | **275** 个（iter_0002000 → iter_0544000） | `__0_0.distcp` 等分片 + `common.pt` + `run_config.yaml`，单点 ~4.2GB | ❌（NeMo 分布式格式，需 NeMo/convert 脚本） |
| **HF SafeTensors** | `/nas_train/app.e0031982/code/BaiZe-ISEDA2027/nemo_experiments/baize2b/hf_iter_XXXXX/` | **82** 个（hf_iter_2000 → hf_iter_540000） | `model.safetensors`（单文件 ~4.44GB）+ `config.json` + tokenizer | ✅ |

- **config.json 实测**（`hf_iter_100000/config.json`）：`model_type=nemotron_h`、`architectures=["NemotronHForCausalLM"]`、`vocab_size=129408`、`hidden_size=2048`、`intermediate_size=8192`、`num_hidden_layers=56`、`hybrid_override_pattern="M-M-M--M-M*-M-M-M-M--M*-M-M-M-M-M*--M-M-M-M-M*-M--M-M-M-"`（M=mamba2 层、`*`=attention 层）、`ssm_state_size=128`、`mamba_num_heads=64`、`mamba_d_conv=4`、`mamba_expand=2`、`torch_dtype=bfloat16`、`transformers_version=4.57.1`。
- **结构实测**（据 12-19 CPU 微调第 842 轮实测）：56 block = **4 attention + 24 mamba2 + 28 mlp**；Linear×121（q/k/v/o_proj 各 4 + mamba in/out_proj 各 24 + mlp up/down_proj 各 28 + lm_head）；总 **2.220B 参数**。
- **中间检查点密度**：HF 版 82 个点覆盖 iter 2000→540000（≈每 6~7k 一步），足以做「能力涌现/权重谱演化」轨迹分析；NeMo 版 275 个点更密（每 2000 步一个）。
- **base vs SFT/RL 对照的现状**：⚠️ **Baize-2B 本体的 posttrain SFT/RL ckpt 目前不存在**（posttrain 线现行基模是 MiniCPM5-2B；正式 Baize-2B 后训练要等 pretrain ckpt ETA≈2027-01-02）。当前能做的「差异对照」= **base（hf_iter_2000）vs 最新（hf_iter_540000）** + **82 点中间轨迹**。

---

## 2. 方法对照总表

图例：✅=确认真实可用 · ⚠️=真实但受限 · ❌=真实但本模型用不了 · 🔬=确认存在、研究前沿、未本机实测

| 方法 | 仓库/链接 | 维护中? | PyTorch/SafeTensors? | 支持 Nemotron-H(mamba2)? | 要 GPU? | 对 Baize-2B 可行性 | 能得出什么结论 | 风险/局限 |
|:--|:--|:--|:--|:--|:--|:--|:--|:--|
| **ckptkit** ✅ | pypi.org/project/ckptkit (v0.3.0) | ✅ 2026-04 发布 | ✅ SafeTensors(header-only,毫秒级)+PyTorch .bin/.pt | ✅ 架构无关(纯 manifest) | ❌ 否 | 高：读 `hf_iter_*/model.safetensors` header | 参数量/张量名/形状/dtype 分布、diff、validate 完整性、merge LoRA | 只做 manifest，不读权重、不推断架构、不做谱分析 |
| **ckpt-lens**（用户称"checkpoint-lens"，⚠️**真名是 ckpt-lens**） ✅ | github.com/Andyt2666/ckpt-lens | ✅ | ✅ 零依赖解析 safetensors/gguf/pt/pth/bin/ckpt/pkl/onnx/npy | ✅ 架构无关 | ❌ 否 | 高：读 safetensors + 做 pickle/RCE 安全扫描 | 张量清单、跨格式 diff、恶意载荷/RCE 扫描、`.distcp`(pt) 也可扫 | 纯取证，不推断「架构含义」；**"checkpoint-lens" 这个确切名字没搜到，最近似的是 ckpt-lens** |
| **架构推断工具**（AI Model Explorer） ⚠️ | SSRN 论文《Reading the Architecture off the Weights: Manifest-Only Model Anatomy》 | ⚠️ 论文+开源(MIT) | ✅ 只读 manifest(名字/形状) | ⚠️ 对 510 架构 96.8% 角色归因准确，含非标准架构；**未验证是否覆盖 nemotron_h** | ❌ 否 | 中：可试，但 nemotron_h 未必在其 510 架构库 | 从张量名字/形状推断重复 block、各层角色、参数量(精确) | 角色归因对混合 SSM 未必准；需 config.json 佐证 head 数 |
| **modeldelta** ✅ | nick-yudin.github.io/modeldelta | ✅ | ✅ 流式读 safetensors（一次一个张量） | ✅ 架构无关（只对同名张量做减法） | ❌ 否(CPU-only) | **最高**：base↔最新、任意中间对 | 逐层 ΔW/‖W‖、余弦相似度、SVD 有效秩、top-k 集中度、诊断标签(SURGICAL<1.5%/STANDARD 1.5-5%/HEAVY 5-12%/EXTREME>12%)、U 形层剖面、哪类层改动最大 | 需两 ckpt 张量名严格对应；~6.6GB RAM/7B、~18min/7B 对（2B 更快） |
| **WeightWatcher** ✅ | weightwatcher.ai / pypi weightwatcher (v0.7.x) | ✅ 长期维护 | ✅ 输入 PyTorch/Keras 模型 或 含 `.bin/.safetensors` 的文件夹；算 Conv2D+Dense/Linear | ✅ Linear 层可算（mamba in/out_proj、attn q/k/v/o、mlp up/down 都是 Linear） | ❌ 否(CPU 可) | **高**：对 HF 版每个 Linear 层拟合 α 幂律 | α 谱(α<2 过拟合/记忆化、α≈2 最佳、2<α<6 次优、α>6 近噪声)、相关系陷阱(randomize=True)、层健康标签、`distances(model_i,model_j)` 模型距离 | ① `min_evals=50` 限制：head_dim=128 的 q/k/v/o 矩阵特征值少，α 拟合不稳；mlp(8192×2048)/mamba in/out_proj 够大 ② 需 bf16→fp32 转换（x86 无 bf16） ③ HT-SR 理论对 SSM 层未充分验证 |
| **CircuitKIT** ❌ | github.com/Lexsi-Labs/CircuitKIT | ✅ | ✅ | ❌ 只支持 TransformerLens 标准 dense(GPT/Llama/Gemma/Qwen/Mistral/Phi/Falcon) | 需 GPU(小模型可 CPU) | **不可用**：无 mamba/SSM/hybrid 注册 | （若可用）电路发现/剪枝/量化/编辑/导出 | 架构注册表无 nemotron_h；mamba2 无 attention head 可定位 |
| **nnviz (nnviz-mri)** ⚠️ | github.com/YakinRubaiat/NN_VIZ (pip nnviz-mri v0.2.1, MIT) | ✅ 2026-11 活跃 | ✅ 通过 transformers 加载小模型 | ❌ 布局写死 attention(q/k/v/o)+mlp(gate/up/down)，无 mamba2 | CPU/MPS/CUDA | 低：mamba2 层无 q/k/v/o，视图错位 | "massive activations"(少数残差通道数百×)、3D 网络/脑/层栈图 | 其「massive activations」是 dense-transformer 结论，不保证迁移到 SSM；可视化为主，结论弱 |
| **ModelMRI** ⚠️ | pypi modelmri / github muhammadmahadazher/ModelMRI (v0.12, MIT) | ✅ | ✅ 加载任意 transformers causal LM / nn.Module / GGUF | ⚠️ attention/SAE 需标准 transformer(eager)；自定义 nn.Module 只给 shape/激活统计/病态 | 否(CPU 可) | 中低：weight 安全扫描 + 自定义模型激活统计可用；attention/SAE 对 mamba 层不可用 | 激活 patching、权重载荷扫描(RCE)、logit lens；agent trace 时间线(与模型无关) | ① SAE 需「现成的、按模型训好的」，Baize-2B 无公开 SAE ② mamba2 层无标准 attention，attention 视图失效 |
| **transformer-lens / TransformerBridge** 🔬 | transformerlensorg.github.io/TransformerLens（SSM 页面） | ✅ 官方 | ✅ | ✅ **明确列出 NemotronH、GraniteMoeHybrid、Jamba、Zamba2、Falcon-H1 等 SSM 混合** | 否(CPU 可) | 高潜力（研究前沿）：`compute_ssm_effective_attention()`/`compute_ssm_state()` 读 mamba 隐藏注意力 M 与循环状态轨迹 | mamba 层的「隐藏注意力」M=L⊙(C·Bᵀ)、循环状态 S_t、SSM 层定位(混合里跳过 attn/mlp) | 🔬 官方文档宣称支持，**本机未安装未实测**；机制解释结论仍是活跃研究领域，写进论文要谨慎 |
| 配套学术方法（可参考不落地） 🔬 | — | — | — | — | — | 参考 | — | — |
| 　MambaLRP (NeurIPS 2024) | proceedings.neurips.cc/...d6d0e41e0b... | 论文 | ✅ | ✅ Mamba LRP 归因 | — | 参考 | 逐 token 相关性归因、长程依赖/性别偏见 | 需梯度+激活，工程量大 |
| 　Hidden Attention of Mamba (ACL 2025) | beta.hyper.ai/...acl__2025... | 论文 | ✅ | ✅ 把 S6 重表述为注意力，抽隐藏注意力矩阵 | — | 参考 | mamba 层等效注意力、可比 Transformer | 研究级 |
| 　Jacobian lens on Nemotron (arXiv 2609.32102) | mlsanity.com/paper/2609.32102 | 论文 | ✅ | ✅ **明确测了 Nemotron-3.5(mamba-attn 混合)** | — | 参考 | 残差流 vs 循环状态哪个承载概念、steering | 研究级，需自实现 |

**补充说明（对用户参考线索的核实结论）**：
- 用户给的 7 个名字里，**6 个确认真实存在**（ckptkit / modeldelta / WeightWatcher / CircuitKIT / nnviz / ModelMRI），**1 个名字对不上**：`checkpoint-lens` 未搜到，最近似的是 `ckpt-lens`（Andyt2666/ckpt-lens）；「从张量键名推断架构」这一能力实际落在 **SSRN「AI Model Explorer」**（Manifest-Only Model Anatomy，510 架构 96.8% 准确）。
- 用户暗示「WeightWatcher 可用于 mamba2 in_proj/out_proj（Linear）」**成立**——已确认 WW 只吃 Linear/Conv2D/Dense，mamba2 的 in_proj/out_proj 与 attention q/k/v/o、mlp up/down 都是 Linear。
- 用户暗示「CircuitKIT 定位注意力头+MLP 电路」**对本模型不成立**——CircuitKIT 基于 TransformerLens，无 mamba/SSM 支持。
- 用户暗示「induction heads 约 2.5–5B token 形成」**是 dense-transformer 的结论，对 mamba2 混合未验证**，不得直接套到 Baize-2B（本报告标为「推断/不迁移」）。

---

## 3. 能得出什么结论（对 Baize-2B 现状最有用）

### 3.1 结构/参数量检视（ckptkit / ckpt-lens）
- **结论**：精确参数总量、张量清单、dtype 分布（bf16）、mamba 层 vs attention 层 vs mlp 层的张量/参数占比（应与 `hybrid_override_pattern` 的 24M/4*/28- 一致）、shard 完整性校验、`.distcp` 与 `model.safetensors` 两套格式的数值一致性（若做了转换）。
- **证据口径**：毫秒级读 header，不加载权重；输出可落 JSON 逐字段追。

### 3.2 训练健康度（WeightWatcher α 谱）
- **能做**：对 hf_iter 每个点、每个 Linear 层拟合 ESD 幂律 α。对照已观测的 **L1 540k=60.50% / L2 540k Avg=22.67%** 曲线，判断：
  - 是否有层 **α<2**（记忆化/过拟合风险）或 **α>6**（近噪声/欠训练）；
  - **相关系陷阱**（randomize=True 的橙色离群尖峰）；
  - **α 随 step 的演化**：训练后期 α 是否向 2 收敛还是发散（发散=过拟合信号）。
- **⚠️ 局限（必须写）**：HT-SR/WeightWatcher 的 α 判据是在 **dense 视觉/NLP transformer** 上验证的；mamba2 的 in_proj/out_proj 是 SSM 投影，其 ESD 幂律行为**尚未有公开结论**，α 数值只能作为「同架构不同 step 的横向对比」而非「绝对健康度判据」。**这是负责任的用法**：比较 Baize-2B 自己 82 个点的 α 轨迹，而不是拿 α 绝对值去套「2.0 最优」的通用线。

### 3.3 中间检查点轨迹 / 差异对比（modeldelta + WeightWatcher.distances）
- **能做**：
  - **逐层 ΔW/‖W‖ 随 step 的演化**：哪些层在哪个 step 区间「动得最多」→ 定位「能力涌现时间窗」（对 Baize-2B 自己的涌现，不借 dense 结论）；
  - **base(2000) vs 最新(540000)** 的诊断标签（SURGICAL/STANDARD/HEAVY/EXTREME）+ SVD 有效秩（改动是低秩 LoRA 式还是全秩重写）；
  - **U 形层剖面 / attention vs mlp vs mamba 哪类层改动大**；
  - `WeightWatcher.distances(model_i, model_j)` 得到 82 点间的**层权重距离矩阵** → 可视化训练动力学（何时收敛、是否二次加速）。
- **⚠️ 现状**：**base vs posttrain SFT/RL 对照暂不可做**（Baize-2B 尚无 SFT/RL ckpt；posttrain 现行用 MiniCPM5-2B）。等 pretrain ckpt 交付 + posttrain 正式 SFT/RL 后，此工具即是最直接的「后训练改了什么」证据。

### 3.4 机制/可解释性（TransformerBridge，🔬 研究前沿）
- **能做（若 TransformerBridge 实测通过）**：对 mamba2 层抽取「隐藏注意力」M 与循环状态 S_t，回答「SSM 层在关注/记忆什么」；对 attention 层用标准 circuit 工具。学术上已有 MambaLRP / Hidden Attention of Mamba / Nemotron Jacobian-lens 先例。
- **现状定位**：**可解释性结论是活跃研究领域，置信度低**，适合「探索性内部理解」，**不适合直接写进 ISEDA/NeurIPS 论文当主结论**（负结果/不显著都照实写）。

---

## 4. 值得做的 2–3 个最可行实验（CPU-only，本机可做，不占 GPU）

### 实验 A — 结构清单 + 完整性校验（~10 分钟）
- 工具：`ckptkit`（或 `ckpt-lens`）。`pip install ckptkit[safetensors]`（代理 + aliyun mirror，独立 venv，不碰共享 py310）。
- 动作：对 `hf_iter_540000/model.safetensors` 跑 `ckptkit info --json` / `stats` / `validate`；再对 `hf_iter_2000` 跑一次做对照。
- 产出：参数总量（应≈2.22B）、张量数、dtype 分布、mamba(24)/attn(4)/mlp(28) 层张量/参数占比、shard 校验通过与否。
- 结论：确认 HF 版 ckpt 结构与 config 一致、可作为后续所有分析的输入。

### 实验 B — 训练健康度 α 谱轨迹（~1–2 小时 CPU）
- 工具：`pip install weightwatcher`；写 ~30 行脚本，遍历 hf_iter 子集（建议 **2000/10000/50000/100000/200000/300000/400000/500000/540000** 共 9 个点，先跑 2 个点验证再全跑），对每个 Linear 层 `analyze(min_evals=50)` 取 α/α_weighted/D/num_spikes，bf16→fp32。
- 叠加：L1/L2 已有 eval 曲线（540k=60.50%/22.67%）做对齐图。
- 产出：**α 随 step 演化曲线 + 逐层 α 热图 + 相关系陷阱计数**。
- 结论：Baize-2B 训练后期是否出现过拟合/退化/欠训练迹象（横向自比，不套绝对阈值）。

### 实验 C — ckpt 差异 + 轨迹距离（~1–3 小时 CPU）
- 工具：`modeldelta`（CPU-only）。跑 **base(hf_iter_2000) → 最新(hf_iter_540000)**，以及 2~3 个中间对（如 100k→200k、200k→300k、300k→400k）。
- 产出：逐层 ΔW/‖W‖、余弦、SVD 有效秩、top-k 集中度、诊断标签、U 形层剖面、mamba vs attn vs mlp 三类层改动对比。
- 结论：① 训练不同阶段「改哪里」的动力学；② 为将来 posttrain SFT/RL 的「后训练改了什么」建立基线对照。

**执行注意**：全部 `nice -n 19` + `CUDA_VISIBLE_DEVICES=""`；避开 ckpt save 窗口（每 2000 步≈4h，下一次 546000≈09:50 后）；重 I/O 不与 pretrain 抢（读 hf_iter 是顺序读 4.4GB 文件，单点开销小）。**本报告只调研+给结论，不擅自起多时 CPU 实验**（下一轮若用户令放行再执行）。

---

## 5. query 记账（逐条：query 原文 + 结论 + 来源 URL）

| # | query 原文 | 结论 | 来源 URL |
|:--|:--|:--|:--|
| Q1 | ckptkit python library read SafeTensors checkpoint metadata parameters without GPU | 确认 ckptkit 真实存在（PyPI v0.3.0，2026-04），header-only 读 SafeTensors、info/diff/validate/stats/merge LoRA | pypi.org/project/ckptkit/ |
| Q2 | checkpoint-lens inspect model architecture from tensor names safetensors | 确切名 "checkpoint-lens" 未命中；最近似 = ckpt-lens（零依赖取证/diff）；「从张量名推断架构」落在 SSRN「AI Model Explorer」论文 | github.com/Andyt2666/ckpt-lens/ · papers.ssrn.com/sol3/papers.cfm?abstract_id=7699619 |
| Q3 | WeightWatcher power law alpha weight matrix spectral analysis neural network | 确认 WeightWatcher 真实（v0.7.x），α<2 过拟合/α≈2 最优/α>6 噪声，支持 .safetensors 文件夹、Conv2D+Dense/Linear | weightwatcher.ai/cheatsheet.pdf · github.com/.../WeightWatcher |
| Q4 | CircuitKIT interpretability library locate attention head MLP circuits | 确认 CircuitKIT 真实，但基于 TransformerLens，仅标准 dense transformer | github.com/Lexsi-Labs/CircuitKIT · circuitkit.lexsi.ai |
| Q5 | modeldelta compare two checkpoint layer weight delta cosine similarity | 确认 modeldelta 真实，CPU-only 流式读 safetensors，逐层 ΔW/余弦/SVD/诊断标签 SURGICAL/STANDARD/HEAVY/EXTREME | nick-yudin.github.io/modeldelta |
| Q6 | nnviz 3D weight visualization massive activations neural network | 确认 nnviz 真实（pip nnviz-mri v0.2.1, MIT），3D 视图 + massive activations，但布局面向标准 transformer | github.com/YakinRubaiat/NN_VIZ |
| Q7 | ModelMRI interpretability attention weights SAE sparse autoencoder probing | 确认 ModelMRI 真实（v0.12, MIT），attention/patched/SAE/steering/agent trace；attention+SAE 需标准 transformer，自定义 nn.Module 只给激活统计 | pypi.org/project/modelmri · github.com/muhammadmahadazher/ModelMRI |
| Q8 | transformer-lens mamba SSM support state space model interpretability | **关键**：TransformerLens 官方 TransformerBridge 明确支持 NemotronH/mamba2 混合（compute_ssm_effective_attention/compute_ssm_state）；旁证 MambaLRP(NeurIPS'24)、Hidden Attention of Mamba(ACL'25)、Nemotron Jacobian-lens(arXiv 2609.32102) | transformerlensorg.github.io/TransformerLens/content/ssm_interpretability.html |

**未进一步搜**（已足够、且避免铺开）：lm-eval（是评测 harness 不是 ckpt 分析工具，本线已有 L1/L2 自动评测，不重复）；SAELens（训 SAE 用，Baize-2B 无现成 SAE，暂不需要）。

---

## 6. 下一步建议（给用户决策）

1. **立即可做**（本机、CPU、~10 分钟、零风险）：实验 A（ckptkit 结构清单），先拿到 Baize-2B HF 版 ckpt 的权威结构/参数清单。
2. **建议放行**（~1–3 小时 CPU，需 1 次用户令）：实验 B（α 谱轨迹）+ 实验 C（modeldelta 差异轨迹），产出「训练健康度 + 中间检查点动力学」两份中文结论，直接回应 L1 60.50%/L2 22.67% 曲线背后的权重侧证据。
3. **远期（等 posttrain ckpt）**：用 modeldelta 做 base vs SFT/RL 的「后训练改了什么」证据链。
4. **研究探索（可选、低置信度）**：实测 TransformerBridge 对 Nemotron-H 的加载与 SSM 隐藏注意力抽取，确认是否可作为机制解释入口。

**WAITING 状态**：本轮交付调研报告（先调研+给结论，不跑全量实验）。实验 A/B/C 均待用户令放行后再执行，不擅自起多时 CPU 任务。
