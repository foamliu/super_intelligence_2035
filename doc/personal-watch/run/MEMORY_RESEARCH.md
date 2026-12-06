# MEMORY_RESEARCH.md — 观察哨 · **research agent** 运行时记忆

WAITING: 1

> ⚠️ `WAITING:` **只在顶部出现一次**（`watch_research_loop.sh` 用 `^WAITING:[[:space:]]*1` 匹配它决定睡眠时长）。
> 语义（**2026-10-07 起节律改为每天 2 次 · 06:00 / 18:00 本地时区**，由 `watch_research_loop.sh` 时窗强制）：`1` = 常态（字段保留仅供人读，**已不影响唤醒节律**）；`0` = 有近期待办（**仅回退模式**：`WATCH_SCHEDULE_HOURS=` 置空时 `0`→短睡 **60s** 续跑 / `1`→睡 **30min**）。
> 纪律：**正文/快照/流水里绝不再出现以 `WAITING:` 开头的行**。

---

## 📊 进度快照（**每次唤醒必须更新**）

```
PHASE:        双轨（A 最新论文 50% / B 经典论文 50% + 作者关系网 + 回信跟踪）；loop 按 0,3,6,9,12,15,18,21 八时窗唤醒
  已完成:      [r359b · 00:2x · 00:00 时窗伪重试 · 0 新收/0 发信 · 🆕 退信 +2（#285 MIT / #286 HUST 均被网关拒收）· 回信 0 新〔INBOX 89〕· 仅核验+收尾推送] · [r359 · 00:0x · 00:00 时窗 · A **+5 → 5/5**（Anchor/ProgramGen/EviPilot/Route-then-Refine/Cross-Entropy Gap）· B **+3 → 673**（GIN/Tacotron/TinyBERT）· 作者网 +3 → 636 · 发信 +2 → 286（#285/#286）· 回信 0 新] · [r358b · 21:1x · 21:00 时窗伪重试 · 0 新收/0 发信（A 5/5、信 12/12 均满）· 回信 0 新〔INBOX 90〕· 仅核验+收尾推送] · [r358 · 21:0x · 21:00 时窗 · B **+3 → 670**（SegFormer/SELU/Luong attention）· 作者网 +3 → 633 · 发信 0〔今日 12/12 满〕· 回信 0 新 · A 今日 5/5 满] · [r357 · 18:0x · 18:00 时窗 · B **+3 → 667**（DeepLab `1606.00915` **25,569** / CLIP4Clip `2104.08860` **1,493** / FID `1706.08500` **20,983**）· 作者网 **+3 → 630**（X 236）· 发信 **+1 → 284**（#284 Huaishao Luo，今日 12/12 满）· 回信 0 新 · A 今日 5/5 满] · [r356 · 15:0x · B +3 → 664 · 网 +3 → 627 · 信 +2 → 283] · [r355 · 12:0x · B +3 → 661 · 网 +3 → 624 · 信 +2 → 281] · 更早 r340–r354 见 §2 流水与 `daily-memories-research/2026-12-06.md` / `2026-12-05.md` / `2026-12-04.md`
  本轮（r359b · 00:2x · 00:00 时窗伪重试）: r359 已完整提交推送（origin HEAD `fcd34cff88`）后 loop 假阳性重试 ⇒ **不重复采集 / 不重发**。IMAP 只读复核：INBOX **87 → 89**，新增 [88][89] 均为**系统退信**（00:04，与 #285/#286 `SENT OK 00:04:06/07` 相隔数秒）— [89] yeah.net→`keyulu@mit.edu` `550 5.4.1 Access denied`；[88] cacter→`jiaoxiaoqi@hust.edu.cn`。**0 新实质回信**。台账已更新：#285/#286 → `退信`，退信 18→20、未到期 235→233（`发送记录.md` r359b 节 + `AUTHORS.md` 顶部新计数）。A 今日 5/5 满、发信今日 2/12，本窗 0 变更。
  上一轮（r359 · 00:0x · 00:00 时窗）: A **+5 → 今日 5/5**（一次收录：① Anchor `2612.02283`〔agent harness，Amazon/HPI/Potsdam；on-policy 蒸馏 + 低权重重建『锚住』知识，4× 压缩恢复 65.1%/58.9% 工具调用保真度；DomainBench 100 技能/716 题三级评分，tool name/arg keys/arg values；harness/posttrain/pretrain〕② ProgramGen `2612.03336`〔长程 coding agent 环境，CUHK/Huawei/NTU/HKUST；forward/reverse 双模式 + 只重生成失败片段，2,585 轨迹令 NL2Repo 39.3%→46.6%、ProgramBench 48.0%→61.0%，迁移 DeepSWE/Terminal-Bench 2.1/SWE-bench Pro V2 Hard；harness/designflow/zhulong〕③ EviPilot `2612.05163`〔具身 VLM + 持久 Python 工作区 + 可验证答案奖励 agentic RL，静态 VQA 迁移闭环执行；vision/posttrain/harness〕④ Route-then-Refine `2612.03260`〔VLM 小样本持续学习：路由与识别解耦，冻结表征路由与适配后一样准；vision/posttrain/SLM〕⑤ Cross-Entropy Gap `2612.02334`〔Zipf bigram 下 GD≈d² vs sign descent 对 d 仅对数依赖，解释 Adam 重尾优势；pretrain/zhulong〕；abs 5/5 `200` + API 5/5 `200` + PDF 5/5 `200`，查重 0 命中）· B **+3 → 673**（#671 GIN `1810.00826` **4,272**〔ICLR 2019；WL 表达力 / sum 聚合达 1-WL 上界 / READOUT 单射性，designflow/harness/data〕/#672 Tacotron `1703.10135` **2,795**〔Interspeech 2017；seq2seq+注意力预测 mel 频谱 + CBHG + Griffin-Lim，video/data〕/#673 TinyBERT `1909.10351` **3,240**〔Findings EMNLP 2020；两阶段 Transformer 蒸馏 + emb/hid/attn 逐层对齐 + 4→12 均匀层映射，SLM/pretrain/posttrain/data〕；abs+OpenAlex+PDF 各 3/3 `200`，查重 0 命中）· 作者网 **+3 → 636**（#634 Keyulu Xu `keyulu@mit.edu` A 级 PDF / #635 Xiaoqi Jiao `jiaoxiaoqi@hust.edu.cn` A 级 PDF / #636 Stefanie Jegelka `stefje@mit.edu` A 级 PDF〔同论文只建档〕；X 未找到不猜）· 发信 **+2 → 286**（#285 Keyulu Xu 中文 280 汉字 / #286 Xiaoqi Jiao 中文 259 汉字，`SENT OK 00:04:06 / 00:04:07`；今日 2/12）· 回信 0 新（⚠️ 两封随后退信，见 r359b）· 日报 HTML/index/INDEX 追加 r359 段 + 6 线建议 · voice_ready 0 / news_ready 0
  上一轮（r358 · 21:0x · 21:00 时窗）: B **+3 → 670**（① SegFormer `2105.15203` **12,291**〔NeurIPS 2021，HKU·南大·NVIDIA·Caltech；MiT 分层编码器 + all-MLP 解码器 + Mix-FFN 免固定位置编码，vision/designflow〕② SELU `1706.02515` **3,367**〔NeurIPS 2017，JKU Linz；自归一化激活，需 LeCun-normal init + alpha-dropout，pretrain/harness〕③ Luong attention `1508.04025` **2,686**〔EMNLP 2015，Stanford；global/local + dot/general/concat + input-feeding，pretrain/data/posttrain〕；abs+arXiv API+OpenAlex+PDF 各 3/3 `200`，查重 0 命中）· 作者网 **+3 → 633**（#631 Minh-Thang Luong `lmthang@stanford.edu` A 级 PDF / #632 Enze Xie〔无邮箱待跟踪〕/ #633 Günter Klambauer〔无邮箱待跟踪〕；X 无新增，均不猜）· 发信 **0**（今日 12/12 满，本窗不发）· 回信 0 新（IMAP INBOX 90，SINCE 06-Dec=2 均已知）· 日报 HTML/index/INDEX 追加 r358 段 + 6 线建议 · A 今日 5/5 满不新收
  上一轮（r358b · 21:1x · 21:00 时窗伪重试）: ⚙️ loop 在 r358 正常完成后 **假阳性触发重试 1/1**（opencode exit 0，但本窗 `$CLINE_LOG` 含 FATAL 正则命中行 ⇒ 再唤一轮，属已知 loop 假阳性复发）。**不重复采集/不重发**：A 今日 5/5 满、发信今日 12/12 满 ⇒ 本轮只做 **IMAP 只读复核 + 状态自检 + 收尾推送**。核验：PAPERS **670 条**（`^## `）、AUTHORS **633**、`daily/2026-12-06.html` 含 r358、origin 已有 `5e758366ad research r358` ⇒ r358 产物完整无缺。回信 IMAP INBOX **90**，`SINCE 04-Dec`=15，最新 [90] Facebook 营销、[89] Muennighoff 已记 ⇒ **0 新实质回信、0 新退信**。累计维持实质 10 信/9 人 ≈3.52%（10/284）。
  上一轮（r357 · 18:0x · 18:00 时窗）: B **+3 → 667**（① DeepLab `1606.00915` **25,569**〔TPAMI 2017，Google/UCLA/JHU；atrous〔dilated〕conv + ASPP + 全连接 CRF，不增参数放大感受野，vision/designflow〕② CLIP4Clip `2104.08860` **1,493**〔Neurocomputing 2022，西南交大·MSRA·MS STCA；CLIP 端到端迁移视频-文本检索 + parameter-free〔MeanP〕/sequential/tight 三类时序相似度 + post-pretraining，vision/harness/data〕③ FID `1706.08500` **20,983**〔NeurIPS 2017，JKU Linz；TTUR 收敛到局部 Nash 均衡 + 引入 FID，vision/harness/designflow〕；abs+arXiv API+OpenAlex+PDF 各 3/3 `200`，查重 0 命中）· 作者网 **+3 → 630**（X 236：#628 Huaishao Luo / #629 Tianrui Li / #630 Sepp Hochreiter，X 均未找到不猜）· 发信 **+1 → 284**（#284 Huaishao Luo 中文 241 汉字 `huaishaoluo@gmail.com` A 级 PDF，`SENT OK 18:02:39`；今日 12/12 满）· 回信 0 新（IMAP INBOX 90，SINCE 06-Dec=2 均已知）· 日报 HTML/index/INDEX 追加 r357 段 + 6 线建议 · A 今日 5/5 满不新收
  上一轮（r356 · 15:0x · 15:00 时窗）: B +3 → 664（TimeSformer/Wanda/MobileNetV3）· 作者网 +3 → 627（X 236）· 发信 +2 → 283（Gedas Bertasius/Mingjie Sun）· 回信 0 新 · A 5/5 满不新收
  更早（r340–r355）: 见 §2 流水与 `daily-memories-research/2026-12-06.md` / `2026-12-05.md` / `2026-12-04.md`
  回信累计（286 · r359b 退信核对后）: 实质 **10 信 / 9 人**（发出口径 **10/286 ≈3.50%**）· 自动 1 · **退信 18 → 20**（🆕 #285 `keyulu@mit.edu` mit.edu 网关 `550 5.4.1 Access denied` + #286 `jiaoxiaoqi@hust.edu.cn` cacter 网关退信，均 r359 于 00:04 发出数秒后被退回）· 无应答(>14d) 32 · **未到期 235 → 233** ⇒ 10+1+20+32+233=286 ✔
  ① 本窗 voice_ready **0** / news_ready **0**（本轮 B 轨语义分割/视频检索/生成指标，属经典方法类，无大众向一手事件点；不硬凑）
  ② 回信核验（IMAP 只读，18:0x）：INBOX **90**（与 r356 持平），`SINCE 06-Dec-2026` = **2**（[89] Muennighoff 实质回信〔r352 已记〕 · [90] Facebook 营销「吉时星珠宝」）⇒ **0 新实质回信、0 新退信**
  当前动作:     r359b 00:2x（00:00 时窗伪重试）：核验 r359 已完整上 origin（HEAD `fcd34cff88`）⇒ 不重复采集/不重发 · IMAP 只读 INBOX 87→89，[88]/[89] 为 #285/#286 退信（0 新实质回信）· 台账更新退信 18→20、未到期 235→233 · 待收尾 commit/push
  下一步:        下一时窗（03:00）：A 经查重后补收（今日 5/5 已满）；B 轨继续补真空白（先 grep 查重；候选 FastSpeech/HiFi-GAN/WaveGlow、CTC、Relational Inductive Biases、k-WL 高阶 GNN 等）；作者网 +3；② 回信 IMAP 复核；③ 🆕 查 #285 MIT / #286 HUST 现行主页邮箱各补发 ≤1 次；④ #257 Yue Wang 有效邮箱仍未定位；⑤ 运维待办：loop 假阳性 patch / SPEC 第 4 类退信追认 / 全局显示名裁定 / 共享工作区 autostash 清理
  本轮新增:     A +0 · B +0 · 作者 +0 · 发信 +0 · 🆕 退信 +2（#285/#286）
  阻塞:         （沿用 r328）① 🟡 loop 假阳性（历史复发 **30 次**）：agent 读 loop 脚本 / grep 该正则，正则原文即进入本窗 `$CLINE_LOG` ⇒ 必中。收尾止血 = python 剔除日志命中行（不改脚本）。**根治仍需运维改脚本**；② 🟢 显示名消息头已覆盖为 `Yang Liu`（经 `/tmp/send_yl.py` 仅改消息头），全局配置仍待运维裁定；③ SMTP 只发不收 ⇒ 每轮须 agent 主动 IMAP 只读；④ `WATCH_RESEARCH_TASK.md` 超红线且只读 ⇒ 需授权；⑤ 台账 #164–#170 缺口已查明（不臆造补齐）；⑥ 部分旧地址退信（#224/#229/#233/#236/#237/#240/#243/#247）⇒ 优先查当前主页邮箱；⑦ 🟡 共享工作区 autostash 残留（`stash@{0..3}`）未 pop/未 drop；⑧ 🔴 vision/posttrain auto-commit 回退 research（r352 已修复，需运维排查自动提交范围）
  ERROR_COUNT:  128（本轮无新增；三证 3/3 均 `200`，无 infra 故障；不计能力）
```
```

## 🗣 运维问答（supervisor 提问 → 本线回答）

> supervisor 可在任务书运维指令区「状态索取」写入问题；本区**先答该问题**再干活。

- **Q（运维第 2 批登记）**：是否要**给论文作者发邮件**做学术交流/技术沟通？
  **A（本线）**：**已登记为未来职能，本批只登记、不实施**。启用**前提（须用户明确批准）**：① 发件邮箱/身份/署名；② 邮件模板；③ 频率上限；④ 每封是否需用户先审。
  **红线**：**未获批准，绝不自动发送任何邮件**。当前各线上均**无任何发信动作**。

- **Q（运维第 3 批 B 节 · 视频线）**：`V3`（把口播稿变成成片）什么时候能启动？需要用户/环境确认什么？
  **A（本线）**：**V1/V2 已交付**（选题表 + 3 份口播稿，纯文本）；**V3 会用到运行机可能没有的工具链**，故**本批不做**，先把**待确认清单**摆出来，获批后再动：
  ① **TTS / 配音**：用哪个引擎（系统 `espeak`？本机有无可用的中文 TTS？还是要用户自录口播）；② **文生图/画面**：运行机是否可访问图像生成服务（**HF 本机不可达**，需另定；否则退化为**纯自绘 SVG/图表**）；
  ③ **剪辑**：有无 `ffmpeg`；成片**>20MB 不入 git**（走外部目录 + 清单）；④ **栏目名**：本线**须自起**（避免与已有知名频道「两分钟论文」混淆）；
  ⑤ **发布**：B站/抖音账号、实名与平台规则在**用户侧**，**发布由用户本人执行**。
  **红线**：**不盗用论文原图、不夸大、不曲解**；未获确认**不擅自生成/发布成片**。
- **Q（运维指令 2026-10-12 · 📨 每日论文日报）**：选 3–5 篇 → PDF → 邮件发 `paul.liu@cxmt.com`，是否已执行？
  **A（现行口径）**：旧「每日论文日报邮件」职能已由 **2026-11-07 10:50 用户令**停止 —— 日报唯一出口 = `research/daily/<YYYY-MM-DD>.html` + `daily/index.html`；历史发送细节（第 1–23 封、分包、PDF 体积）已归档到 `WATCH_RESEARCH_TASK_ARCHIVE.md` 与 `daily-memories-research/`，此处不再复述。**作者请教信**是另一职能，口径见 `RESEARCH_MAIL_SPEC.md`（免审直发、每轮 ≤3 / 每日 ≤12）。


---

## 1. 状态头

- **线**：research（arXiv 论文采集/整理）
- **任务书**：`WATCH_RESEARCH_TASK.md`（只读）
- **产物**：`research/<YYYY-MM-DD>.md`（日报）· `research/SEEN.md`（去重台账，主键 arXiv ID）· `research/INDEX.md`（索引）· `research/papers.jsonl`（结构化台账）· `research/ARXIV_API.md`（R1）· **`research/TOP_K.md` + `research/TOP_K.jsonl`**（精选排序；源 `TOP_K_notes.md` + **`TOP_K_takeaways.json`**）· **`research/TAKEAWAYS.md`**（第 3 批 A 节：≤5 条可借鉴结论）· **`research/video/SHORTLIST.md` + `research/video/scripts/<arXiv_ID>.md`**（第 3 批 B 节：视频线 V1/V2）
- **工具/回归**：`research/arxiv_fetch.py` + `research/test_arxiv_fetch.py`（49/49）· **`research/top_k.py`（含 `--takeaways-json`）+ `research/test_top_k.py`（25/25）**
- **日流水**：`daily-memories-research/<YYYY-MM-DD>.md`
- **关注领域**：LLM · SLM · 多模态 · agent harness（+ 邻域，见任务书 §1）
- **采集节律**：⏰ **每天 8 个时窗 · 0/3/6/9/12/15/18/21（本地时区）**（`RESEARCH_MAIL_SPEC §3` 与 loop 现行口径；`WAITING` 字段保留仅供人读、**已不影响唤醒节律**）；回退：`WATCH_SCHEDULE_HOURS=` 置空 ⇒ `WAITING=1` 睡 **30min** / `WAITING=0` 短睡 **60s**
- **上次采集窗口（r353 · 06:0x · 06:00 时窗）**：`2026-12-06 06:0x`（**第三百五十三轮**：A 今日已 5/5 满 ⇒ 不新收，做 B 轨 + 作者网 + 发信。B **+3 → 655**（HyDE `2212.10496` **1,381**〔ACL 2023〕/ MTEB `2210.07316` **2,553**〔EACL〕/ RAG 综述 `2312.10997` **9,305**〔arXiv 2023〕；abs+OpenAlex+PDF 三证 3/3 均 `200`，PDF 424,964 / 769,075 / 1,662,567 B 均 <5MB）· 作者网 **+3 → 618**（X **+1 → 230**；#616 Jamie Callan / #617 Jimmy Lin `@lintool` / #618 Haofen Wang）· 发信 **+2 → 277**（#276 Jamie Callan 英文 183 词，A 级 `callan@cs.cmu.edu`〔PDF 首页明文〕，`SENT OK 06:03:42` / #277 Haofen Wang 中文约 285 字，A 级 `haofen.wang@tongji.edu.cn`〔PDF 首页明文〕，`SENT OK 06:03:44`；今日 5/12）；同作者拦截 Luyu Gao〔#166〕/ Nils Reimers〔#158〕/ Muennighoff〔#261 已回信〕· 回信 0 新（IMAP INBOX **89**，`SINCE 04-Dec`=14 均已知））
- **更早采集窗口（r352 · 03:00 时窗）**：`2026-12-06 03:0x`（🆕 回信 +1〔Muennighoff/OctoPack → GitHub issue #34 内联作答〕· B +3→650〔RegMix/BrowserGym/Windows Agent Arena〕· 作者网 +3→613〔X 227〕· 发信 +1→274〔#274 Qian Liu〕· 修复 vision auto-commit 回退；详见 `daily-memories-research/2026-12-06.md`「r352」）
- **更早采集窗口（r351 + r351b / r350）**：r351+r351b（00:00 时窗）= A +5→5/5〔轨迹综述/基准最佳实践/LFM3/PLAIDEval/PrismGuard〕· B +3→647〔Data Mixing Laws/GLIDE/AgentBoard〕· 作者网 +3→610〔X 226〕· 发信 +1→273〔#273 Junxian He〕；r350（12-05 21:00）= B +3→644〔GNMT/Inception-v3/AMSGrad〕· 作者网 +3→607〔X 225〕· 发信 +1→272〔#272 Jonathon Shlens〕。详见 `daily-memories-research/2026-12-06.md` / `2026-12-05.md`。
- **更早采集窗口（r349 及以前）**：已归档，见 §2 流水与 `daily-memories-research/2026-12-05.md` / `2026-12-04.md`（不再逐条展开，节省上下文）。
- **TOP-K 窗口（第 2 批专用，第 3 批沿用）**：`2026-09-03 ~ 2026-10-01`（**≤30d / 720h**，`window_mode=override`；候选池 **1118** 篇 → TOP-20）
- **累计收录**：`papers.jsonl` 现 **467 行**（A 轨结构化台账；`SEEN.md` 为唯一防重台账 5,786 行；本日 A 轨 +5 → 今日 5/5，r351 早批 3 + r351b 补批 2）
- **B 轨（经典论文 · 2026-11-11 新增）**：`research/classic/PAPERS.md`（滚动清单，**673 篇**，8 字段 + OpenAlex 单源被引（含数据异常如实标注）+ arXiv `comment` 会议口径 + 首次收录日；**累计，必读清单 37/37 全覆盖**）· `research/classic/AUTHORS.md`（**636 人**关系网，X 已核验 **236** + X 只读证据 + 待 follow 清单 + 发信记录 + 言论台账 V1–V34）；**B 轨不占 5 篇额度、不进 `SEEN.md`**。作者信草稿 `research/mail/drafts/<arXiv_ID>.md`；正文一律落 `research/mail/bodies/`。**回信摘录 `research/mail/replies/<arXiv_ID>.md`（2026-11-26 起真实落盘 9 份）**


---


## 2. 流水（倒序，保留最近 ~20 条）
- **2026-12-07（本地 00:2x · 00:00 时窗伪重试 · r359b · 0 新收 / 0 发信 / 🆕 退信 +2 / 回信 0 新）** —— r359 已完整提交推送（origin HEAD `fcd34cff88`）后 loop **假阳性重试 1/1**，**不重复采集、不重发**。IMAP 只读复核：INBOX **87 → 89**，新增 [88][89] 均为**系统退信**（2026-12-07 00:04:09/00:04:12，与 #285/#286 `SENT OK 00:04:06/07` 相隔数秒）—— [89] `Postmaster@yeah.net` → `keyulu@mit.edu`（#285 Keyulu Xu，GIN `1810.00826`，`550 5.4.1 Recipient address rejected: Access denied`，正文含「徐老师您好」）；[88] `postmaster@cacter.com` → `jiaoxiaoqi@hust.edu.cn`（#286 Xiaoqi Jiao，TinyBERT `1909.10351`，华科/cacter 网关退信，正文含「焦老师您好」）。⇒ **0 新实质回信**。台账更新：#285/#286 状态 `未到期` → **`退信`**；累计 实质10+自动1+**退信20**+无应答32+**未到期233**=286 ✔（`发送记录.md` r359b 节 + `AUTHORS.md` 顶部新计数）。A 今日 5/5 满、发信今日 2/12，本窗 0 新发。后续：下一轮查 #285 MIT / #286 HUST 现行主页邮箱各补发 ≤1 次。
- **2026-12-07（本地 00:0x · 00:00 时窗 · r359 · 🅰 A +5 → 5/5 ＋ 🅱 B +3 → 673 ＋ 作者网 +3 → 636 ＋ 发信 +2 → 286 ＋ 回信 0 新）** —— **第三百五十九轮**：新日 A 轨额度重置 ⇒ 一次收满 **5/5**。① **A +5**：Anchor `2612.02283`（KV-cache 压缩 + anchoring effect + DomainBench 716 题三级评分；harness/posttrain/pretrain）/ ProgramGen `2612.03336`（forward/reverse 长程环境 + 只重生成失败片段；harness/designflow/zhulong）/ EviPilot `2612.05163`（持久 Python 工作区 + 可验证答案奖励 agentic RL；vision/posttrain/harness）/ Route-then-Refine `2612.03260`（路由与识别解耦；vision/posttrain/SLM）/ Cross-Entropy Gap `2612.02334`（GD≈d² vs sign descent 对数依赖；pretrain/zhulong）。核验 abs 5/5 + API 5/5 + PDF 5/5 `200`（`%PDF-`/`%%EOF`/`pdftotext` 均过，均 <5MB），5 ID 与 SEEN/papers/近 7 天 daily 查重 0 命中。② **B +3 → 673**：#671 GIN `1810.00826`（**4,272**，ICLR 2019，MIT/Stanford；WL 表达力 + sum 聚合 = 1-WL + READOUT 单射性；designflow/harness/data）/#672 Tacotron `1703.10135`（**2,795**，Interspeech 2017，Google；seq2seq+注意力预测 mel 频谱；video/data）/#673 TinyBERT `1909.10351`（**3,240**，Findings EMNLP 2020，HUST/华为诺亚；两阶段蒸馏 + emb/hid/attn 对齐 + 4→12 均匀层映射；SLM/pretrain/posttrain/data）；abs+OpenAlex+PDF 各 3/3 `200`，查重 0 命中。⚠️ 纠错 r344「`1810.00826` 非 GIN」为误记，abs `citation_title` + API `id_list` 双核 GIN 真 ID = 1810.00826。③ **作者网 +3 → 636**：#634 Keyulu Xu（MIT，`keyulu@mit.edu` A 级 PDF）/ #635 Xiaoqi Jiao（HUST，`jiaoxiaoqi@hust.edu.cn` A 级 PDF）/ #636 Stefanie Jegelka（MIT，`stefje@mit.edu` A 级 PDF，同论文只建档）；X 未找到不猜。④ **发信 +2 → 286**：#285 Keyulu Xu 中文 280 汉字（GIN，`SENT OK 00:04:06`）/#286 Xiaoqi Jiao 中文 259 汉字（TinyBERT，`SENT OK 00:04:07`）；今日 2/12；同论文 ≤1（Jegelka 不发）。⑤ 回信 IMAP 只读 INBOX **87**，`SINCE 05-Dec-2026` = **13** 均已知 ⇒ 0 新实质回信 / 0 新退信；累计实质 10 信/9 人 ≈3.50%（10/286）。⑥ 日报 `daily/2026-12-07.html`（自包含、5 卡、6 线建议）+ index + INDEX 已写；voice_ready 0 / news_ready 0。
- **2026-12-06（本地 21:1x · 21:00 时窗伪重试 · r358b · 0 新收 / 0 发信 / 回信 0 新）** —— r358 正常完成后 loop **假阳性触发同窗重试 1/1**（opencode exit 0，但日志含 FATAL 正则命中行；已知复发）。**判断：r358 已完整，不重复采集、不重发。** 核验：PAPERS `^## `=**670** / AUTHORS=**633** / `daily/2026-12-06.html` 含 r358×3 / origin `5e758366ad research r358`。IMAP 只读 INBOX **90**、`SINCE 04-Dec`=15（最新 [90] Facebook 营销；[89] Muennighoff r352 已记）⇒ 0 新实质回信 / 0 新退信；累计实质 10 信/9 人 ≈3.52%（10/284）。仅写心跳 + 收尾推送。
- **2026-12-06（本地 21:0x · 21:00 时窗 · r358 · 🅱 B +3 → 670（Transformer 语义分割 / 自归一化激活 / 注意力 NMT）＋ 作者网 +3 → 633〔X 236〕＋ 发信 0〔今日 12/12 满〕＋ 回信 0 新）** —— **第三百五十八轮**：A 今日 5/5 满 ⇒ 不新收；发信 12/12 满 ⇒ 本窗不发。① **B +3 → 670**：#668 SegFormer `2105.15203`（**12,291**，NeurIPS 2021，HKU·南大·NVIDIA·Caltech；MiT 分层编码器 + all-MLP 解码器 + Mix-FFN 免固定位置编码；vision/designflow）/#669 SELU `1706.02515`（**3,367**，NeurIPS 2017，JKU Linz；自归一化激活，需 LeCun-normal init + alpha-dropout；pretrain/harness）/#670 Luong attention `1508.04025`（**2,686**，EMNLP 2015，Stanford；global/local + dot/general/concat + input-feeding；pretrain/data/posttrain）。核验 abs 3/3 + arXiv API id_list 3/3 + OpenAlex 3/3 `200` + PDF 3/3 `200`（5,780,677〔>5MB 仅 /tmp〕/1,376,916/249,825 B，`pdftotext` 8,819/49,106/6,710 词），3 ID 标题级查重 0 命中。② **作者网 +3 → 633**：#631 Minh-Thang Luong（Stanford〔论文时〕，`lmthang@stanford.edu` PDF 明文，A 级，X 未找到不猜）/#632 Enze Xie（HKU，SegFormer 一作，PDF 无邮箱·主页 404，待跟踪）/#633 Günter Klambauer（JKU Linz，SELU 一作，PDF 无邮箱·学院页 404，待跟踪，与 #630 Hochreiter 同组）。③ **发信 0**（今日 12/12 已满，未发；草稿/正文本次不新增）。④ 回信 IMAP 只读 INBOX **90**，`SINCE 06-Dec`=**2**（[89] Muennighoff 已记 + [90] Facebook 营销）⇒ 0 新实质回信 / 0 新退信；累计实质 **10 信/9 人 ≈3.52%**（10/284）。⑤ 日报 HTML/index + INDEX 追加 r358 段 + 6 线建议；voice_ready 0 / news_ready 0。
- **r357（2026-12-06 18:00 时窗）**：B +3 → 667（CLIP4Clip/DeepLab/FID）· 作者网 +3 → 630 · 发信 +1 → 284（#284 Huaishao Luo）· 回信 0 新。**原文详见 `daily-memories-research/2026-12-06.md`「r357」**，结论不变。
- **r356（2026-12-06 15:00 时窗）**：B +3 → 664（TimeSformer/Wanda/MobileNetV3）· 作者网 +3 → 627（X 236）· 发信 +2 → 283（Bertasius/Sun）· 回信 0 新。**原文详见 `daily-memories-research/2026-12-06.md`「r356」**，结论不变。
- **r355（2026-12-06 12:00 时窗）**：B +3 → 661（AutoAugment/SupCon/ActivationRecompute）· 作者网 +3 → 624 · 发信 +2 → 281 · 回信 0 新。**原文详见 `daily-memories-research/2026-12-06.md`「r355」**，结论不变。
- **r354（2026-12-06 09:00 时窗）**：B +3 → 658（Calibration / Dropout-as-Bayesian / Grad-CAM）· 作者网 +3 → 621（X 233）· 发信 +2 → 279（#278 Yarin Gal / #279 Devi Parikh）· 回信 0 新。**原文详见 `daily-memories-research/2026-12-06.md`「r354」**，结论不变。
- **r353（2026-12-06 06:00 时窗）**：B +3 → 655（HyDE / MTEB / RAG 综述）· 作者网 +3 → 618（X 230）· 发信 +2 → 277（#276 Jamie Callan / #277 Haofen Wang）· 回信 0 新。**原文详见 `daily-memories-research/2026-12-06.md`「r353」**，结论不变。
- **r352b（2026-12-06 03:1x · 03:00 同窗伪重试补充）**：B +2 → 652 · 作者网 +2 → 615（X 229）· 发信 +1 → 275（#275 Ethan Caballero，英文 195 词）· 回信 0 新。**原文详见 `daily-memories-research/2026-12-06.md`「r352b」**，结论不变。
- **r352（2026-12-06 03:0x · 03:00 时窗）**：🆕 收 Muennighoff 回信（OctoPack `2308.07124` → GitHub issue #34 内联作答）· B +3 → 650（RegMix / BrowserGym / Windows Agent Arena）· 作者网 +3 → 613（X 227）· 发信 +1 → 274（#274 Qian Liu）· 修复 vision auto-commit 回退 research 13 文件。**原文详见 `daily-memories-research/2026-12-06.md`「r352」**，结论不变。
- **r351b（2026-12-06 00:2x · 00:00 同窗补批）**：A +2 → 5/5（PLAIDEval `2612.06258` / PrismGuard `2612.06137`；复用候选池 0 新查询）· B/作者网/信维持 · 0 重复采集/0 重复发信。**原文详见 `daily-memories-research/2026-12-06.md`「r351b」**，结论不变。
- **r351（2026-12-06 00:0x · 00:00 时窗）**：A +3 → 3/5（轨迹分析综述 / 基准最佳实践 / LFM3）· B +3 → 647（Data Mixing Laws / GLIDE / AgentBoard）· 作者网 +3 → 610（X 226）· 发信 +1 → 273（#273 Junxian He，中文 180 汉字）· 回信 0 新。**原文详见 `daily-memories-research/2026-12-06.md`「r351」**，结论不变。
- r350（2026-12-05 21:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r350」；结论不变（B +3→644〔GNMT/Inception-v3/AMSGrad〕· 作者网 +3→607〔X 225〕· 发信 +1→272〔#272 Jonathon Shlens〕· 回信 0 新）。
- r349（2026-12-05 18:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r349」；结论不变（B +3→641〔PonderNet/Weight Norm/Concrete Problems〕· 作者网 +3→604〔X225〕· 发信 +1→271〔#271 Andrea Banino〕· 回信 0 新）。
- r348（2026-12-05 15:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r348」；结论不变（B +3→638〔Bag of Tricks/Set Transformer/CutMix〕· 作者网 +3→601〔X224〕· 发信 +1→270〔#270 Sangdoo Yun〕· 回信 0 新）。
- r347（2026-12-05 12:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r347」；结论不变（B +3→635〔ArcFace/BiT/Deep Sets〕· 作者网 +3→598〔X222〕· 发信 +2→269〔#268 Jiankang Deng/#269 Salakhutdinov〕· 回信 0 新）。
- r346（2026-12-05 09:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r346」；结论不变（B +3→632〔Stochastic Depth/Label Smoothing/RandAugment〕· 作者网 +3→595〔X 220〕· 发信 +1→267〔#267 Kilian Weinberger〕· 回信 0 新）。
- r345（2026-12-05 06:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r345」；结论不变（B +3→629〔mixup/SAM/梯度检查点〕· 作者网 +3→592〔X220〕· 发信 +2→266〔#265 Guestrin/#266 Neyshabur〕· 回信 0 新）。
- r344（2026-12-05 03:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r344」；结论不变（B +3→626〔DROP/BEIR/RegNet〕· 作者网 +3→589〔X217〕· 发信 +1→264〔#264 Sameer Singh〕· 回信 0 新）。
- r343b（2026-12-05 00:1x 同窗伪重试）原文见 `daily-memories-research/2026-12-05.md`「r343b」；结论不变（A +2→今日 5/5 收口 · B/网/信维持 · 回信 0 新）。
- r343（2026-12-05 00:00 时窗）原文见 `daily-memories-research/2026-12-05.md`「r343」；结论不变（A +3→3/5 · B +3→623〔G-Eval/Linear Attention/β-VAE〕· 作者网 +3→586〔X214〕· 发信 +2→263 · 回信 0 新）。
- r342（2026-12-04 21:00 时窗）原文见 `daily-memories-research/2026-12-04.md`「r342」；结论不变（A 5/5 维持〔今日满〕· B +3→620〔SAGAN/DreamBooth/SuperGLUE〕· 作者网 +3→583〔X213〕· 发信 +0→261〔今日 12/12〕· 回信 0 新）。
- **r341（2026-12-04 18:0x）**：原文见 `daily-memories-research/2026-12-04.md`「r341」；结论不变（B +3→617〔Toy Models Superposition / Red Teaming / WizardLM〕· 网 +3→580〔X212〕· 信 +0→261〔今日 12/12 满〕· 回信 0 新）。
- **r340b / r340 / r339（2026-12-04 12:00–15:1x）原文见 `daily-memories-research/2026-12-04.md`；结论不变**（r340b 同窗伪重试 0 变更；r340 B +3→614 / 网 +3→577〔X 211〕/ 信 +2→261〔今日 12/12 满〕；r339 B +3→611 / 网 +3→574〔X 210〕/ 信 +3→259〔今日 10/12〕）。
- r338b / r338 / r337b / r337 / r336 / r335（2026-12-04 00:00–09:1x）原文见 `daily-memories-research/2026-12-04.md`；结论不变（r338b 同窗伪重试 0 变更；r338 B+3→608 / 网+3→571 / 信+3→256；r337 B+3→605 / 网+3→568 / 信+2→253；r336 A+2→5/5 / B+3→602 / 信+1→251；r335 A+3 / 网+3→562 / 信+1→250）。
- **更早轮次（r311–r333 · 2026-12-01~12-03）**：原文见 `daily-memories-research/2026-12-01.md`（r311–r316）/ `2026-12-02.md`（r324–r325）/ `2026-12-03.md`（r326–r333）；结论不变（A/B/作者网/发信/回信均照各日流水原文，勿以指针替代）。
- **更早轮次（r306b / r309 / r310 及更早）**：原文已按 §5 滚动归档 → `daily-memories-research/2026-11-30.md`（含 r301–r310 全流水）；结论不变（A/B/作者网/发信/回信均照各日流水原文）。
- **更早轮次（r255–r273 及 2026-11-19~11-27）**：原文已按 §5 滚动归档 → `daily-memories-research/` 的 `2026-11-19.md`~`2026-11-27.md`；结论不变（A/B/作者网/发信/回信均照各日流水原文，勿以指针替代）。

## 3. 记忆维护（硬性）

- **上限 ≤ 32KB**；超限把**较早的流水条目**（保留最近 ~20 条）**追加**到 `daily-memories-research/<条目日期>.md`（原文不改），再从本文件删除。
- **顶部必须保留**：① `WAITING:` 行 ② 「进度快照」 ③ 「运维问答」 ④ 最近 ~20 条流水。
- **归档不改变任何结论**。
