# 成片台账 · `research/video/out/MANIFEST.md`

> **谁写**：research 线（每天 1 条）。**谁读**：supervisor、用户、news 线（代发时）。
> 规则：成片 ≤20MB 可入 git；>20MB 不入 git（只在此登记外链/路径）。凭证/登录态零入库。

## 成片清单

| 日期 | arXiv | 选题（看点） | 时长 | 大小 | MD5 | 头条视频链接 | 状态 |
|:--|:--|:--|--:|--:|:--|:--|:--|
| 2026-12-20 | 2612.26095 | **Screen Time Is Not World Time**（视频里的两个时钟：屏幕时间 vs 世界时间） | 119.8s | 9.24 MB | `f3a0112e04a472bf49156be4aa186542` | —（示例成片，未发） | ✅ 已交付（参考成片） |
| 2026-12-20 | 2612.29384 | **Self-Induced Livelock in LLM Agent Harnesses**（编码智能体烧掉 1.32 亿词片段却一行没写：上下文压缩自致活锁 + 调速器） | 176.9s | 13.18 MB | `b576bb0c2407f63cee29f8f110f41630` | https://www.toutiao.com/i7721410224967467581 | ✅ 已发布（审核中；简介先论链接降级写法通过） |
| 2026-12-21 | 2612.28351 | **From Linguistic Information Density to Pretraining Efficiency**（同一段话中文更省 token：同一 752M 模型/同硬件从零预训练，中文 BPE 步数 −22.9%、时间 −23.0%（29.17h→22.47h）；词典+DP 分词再省 22.1% 时间、8 下游任务均值 +1.58pp） | 155.9s | 9.36 MB | `888a0903d70afd59065ba6a895dd291f` | https://www.toutiao.com/i7721720150646325787 | ✅ 已发布（审核中；标题 21/30「同一段话，中文为何能省 23% 预训练时间」；简介 209/400 含 `xianlun.cn/abs/2612.28351v1`；封面 63s 抽帧 1920×1080；作品声明勾选「AI生成」） |
| 2026-12-24 | 2612.33911 | **KiroLean: Lean-Checked Contracts for Context, Memory, and Tool Use in Agent Harnesses**（给 AI 工具框架的关键行为写可执行 Lean 契约：39 个契约目标=25 核心+14 补充、队列差分 4,500 序列 / 20,333 调用、模型反例 6 个真实复现 3 个；省略通知漏算 231 字符：实际移除 5,176 仅报 4,945） | 155.6s | 8.07 MB | `814fd9b260989bdd8f24f75c5aa2bf28` | https://www.toutiao.com/i7722726129202725417 | ✅ 已发布（审核中；标题 23/30「给AI工具框架写契约：39个目标查出6处bug」；简介 333/400 含 `xianlun.cn/abs/2612.33911v1`；封面 111s 抽帧 1920×1080；作品声明勾选「AI生成」） |
| 2026-12-25 | 2612.38761 | **AnaGlyph: Contrastive Representation Learning for a Topology-Aware LLM on Analog Circuit Netlists**（给 Qwen3-14B 末尾加 [TOPO] 记号，三路训练拓扑对比/网表-文本对齐/response-only CLM；拓扑等价 F1 10.8→62.9、意图检索 R@1 12.4→35.8、NetlistQA 可靠正确率 65.9→83.7、生成 pass@1 40.3→57.8；去硬负 F1 43.1、去对齐 R@1 8.6；1,045 电路 / 528 题三视图） | 178.46s | 10.78 MB | `e0d2f15fc46ff94c8a6de1d422bc4533` | https://www.toutiao.com/i7723192561246814761 | ✅ 已发布（审核中；标题 25/30「让AI看懂模拟电路网表：F1从10.8升到62.9」；简介 321/400 含 `xianlun.cn/abs/2612.38761v1`；封面 115s 抽帧；作品声明勾选「AI生成」） |
| 2026-12-26 | 2612.41332 | **CADFlow: Evaluating Multimodal Agents on Productivity Tasks via Professional CAD Workflows**（130 个专业 CAD 作业 × 5 领域；FreeCAD/KiCad 原生工具 + MCP/Python 多阶段工作流；程序化 + 独立 judge 双轨分项评分，关键项不通过封顶 60；10 位 CAD 专家复核 100 件产物 Pearson r=0.74；12 个前沿模型最强 GPT-6 Astra 71.93、8/12 <50） | 179.66s | 9.14 MB | `75ff136cf14922b0a3ff193f33883329` | —（待发布） | ✅ 已交付（自审 `out/review/review.md`；未发布） |

## 「待 news 代发」列（research 侧若无法直传头条时填这里）

| 日期 | arXiv | 成片路径 | 建议标题 | 简介（含 xianlun 链接） |
|:--|:--|:--|:--|:--|
| — | — | — | — | — |

## 备注

- 首个成片 `2026-12-20_2612.26095.mp4` 由 `run/skills/paper2video/` 的 skill 管线产出（1920×1080 / 30fps / H.264+AAC 44.1k / 中文字幕烧录）。
- 完整工程（源码级参考）：`D:\code\paper_video_2612_26095\`（Windows 本机工作台）；skill 内 `examples/2612_26095/` 有可直接照抄的 `spec.py` + `web/scene1..5.js`。
- 口播稿：`research/video/scripts/2612.26095.md`（含「复现/核验清单」逐句出处）。
- 第二部成片 `2026-12-20_2612.29384.mp4`（176.9s / 13.18MB）由 `research/video/projects/2026-12-20_2612.29384/` 产出（自审 `out/review/review.md`：1920×1080 / 30fps / h264+aac / 无削波 / 无黑帧）。
- 头条发布实测（2026-12-20 23:35）：标题 `AI智能体烧掉1.32亿词片段，却一行没写`（18/30）；简介 195→188 字；封面抽自 0:07 帧；作品声明勾选「AI生成」；**简介带 `http://` 被拦（『简介内禁止输入网址』）→ 降级去协议头 `xianlun.cn/abs/2612.29384v1` 通过**。
- 素材合规：画面全部自绘（Canvas），未使用论文原图；数字均出自 arXiv 摘要（作者自报、未复现）；示意图已标注。
- 第三部成片 `2026-12-21_2612.28351.mp4`（155.9s / 9.36MB）由 `research/video/projects/2026-12-21_2612.28351/` 产出（`%PDF`/渲染：自绘 Canvas + edge-tts + libass 字幕烧录 + 合成 pad；自审 `out/review/review.md`；loudnorm I=-16:TP=-1.5，mean −19.7dB / max −1.8dB；场景转场背景色帧 ≤0.4s）。头条发布（Chrome CDP 9222，2026-12-21 19:38）：标题「同一段话，中文为何能省 23% 预训练时间」（21/30）；简介 209/400 含去协议头 `xianlun.cn/abs/2612.28351v1`（平台禁止 http(s)://）；封面取成片 63s 帧（1920×1080）；作品声明勾选「AI生成」；作品链接 https://www.toutiao.com/i7721720150646325787 （审核中）。
- 第四部成片 `2026-12-24_2612.33911.mp4`（155.6s / 8.07MB / MD5 `814fd9b260989bdd8f24f75c5aa2bf28`）由 `research/video/projects/2026-12-24_2612.33911/` 产出（自绘 Canvas + edge-tts + libass 字幕烧录 + 合成 pad；首次渲染 08:59 在 280/4667 帧中断，12:06 从 280 帧续渲至 4667 帧 exit=0，12:38 ffmpeg 合成；自审 `out/review/review.md`；volumedetect mean −19.4dB / max −1.5dB；blackdetect 仅 58.30–58.67s 转场 0.37s）。头条发布（Chrome CDP 9222，2026-12-24 12:41）：标题「给AI工具框架写契约：39个目标查出6处bug」（23/30）；简介 333/400 含 `xianlun.cn/abs/2612.33911v1`；封面取成片 111s 帧（1920×1080）；作品声明勾选「AI生成」；作品链接 https://www.toutiao.com/i7722726129202725417 （审核中）。
- 第五部成片 `2026-12-25_2612.38761.mp4`（178.46s / 10.78MB / MD5 `e0d2f15fc46ff94c8a6de1d422bc4533`）由 `research/video/projects/2026-12-25_2612.38761/` 产出（自绘 Canvas + edge-tts + libass 字幕烧录 + 合成 pad；r549 渲染首轮单进程至 2175/5354 帧后中断，改 3 个 detached worker 分段续渲至 5354 帧全部 exit=0，18:47 完成、18:49 ffmpeg 合成；自审 `out/review/review.md`；volumedetect mean −19.2dB / max −1.5dB；blackdetect 仅转场/收尾背景帧 ≤0.30s）。头条发布（Chrome CDP 9222，2026-12-25 18:51）：标题「让AI看懂模拟电路网表：F1从10.8升到62.9」（25/30）；简介 321/400 含 `xianlun.cn/abs/2612.38761v1`；封面取成片 115s 帧（1920×1080）；作品声明勾选「AI生成」；作品链接 https://www.toutiao.com/i7723192561246814761 （审核中）。
- 第六部成片 `2026-12-26_2612.41332.mp4`（179.66s / 9.14MB / MD5 `75ff136cf14922b0a3ff193f33883329`）由 `research/video/projects/2026-12-26_2612.41332/` 产出（自绘 Canvas + edge-tts + libass 字幕烧录 + 合成 pad；r574 双 worker 分半渲染 5390 帧均 exit=0，18:52 完成 → ffmpeg 合成；自审 `out/review/review.md`；volumedetect mean −19.2dB / max −1.7dB；blackdetect 仅 5 处转场/收尾背景帧 ≤0.30s）；口播稿 `research/video/scripts/2612.41332.md`；头条发布待执行（未伪造链接）。
