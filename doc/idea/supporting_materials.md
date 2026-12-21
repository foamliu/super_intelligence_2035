
EDA Agent项目：
年底达成：PyAether通过率=82.5，SKILL通过率=59.1%，TCL通过率=89.9%

EDA Agent 烛龙 已上线
用户量：截止 2026-12-18，达到 日活：606，月活：1260

刘杨作用：
上半年 2026/6/30交付之前是临危受命的技术负责人（接手时按需求方尤邵的说法：“已经要黄了”）。
做出关键技术决策/解决难题，以2-3人团队，基于开源项目cline构建了具备PyAether脚本生成&设计流编排能力的 EDA Agent 烛龙。 
构建了PyAether脚本能力评测体系，给出定量结果，赢得业务方信心&信任，为后续投入奠定基础。
下半年：角色转化为参与难题解决的开发者，同时负责烛龙Benchmark&烛龙脚本生成特性开发。

1.主要参与的技术选型/决策包括：烛龙客户端架构设计和Policy引擎的设计。
2.参与解决的难题包括：1）中文输入法；2）Token消耗过多问题。

【Token消耗过多】问题。虽多次表达过一致意见，但未能推动（low,basic）作为默认配置上线：“基于评测结果：思维链等级medium->low，压缩机制agentic->basic可以在微损效果的情况下显著节省token（10-30%）”。


作为烛龙Benchmark开发者，参与烛龙周会和日常讨论。
主要贡献：通过大bench评测验证/否决一些猜想，让团队在做颠覆性技术决策前更审慎。
猜想举例：
例子1：有新成员通过少量测试得出惊人结论：“烛龙内核从Cline迁移至OpenCode可提升效果同时，token用量节约到原来的1/25”。
例子2：有新成员通过少量测试得出惊人结论：“Policy引擎是Token消耗过大的罪魁祸首”。


作为烛龙脚本生成特性开发者，上线了SKILL和TCL两种脚本语言支持功能。



“多Agent网络预研”由于团队间的分工协调，已重新安排为
烛龙Benchmark：
L1 通用代码编排：SWE-bench / Terminal-Bench / SWE-MM
L2 EDA 脚本：EDA-Scripting-Bench（449 任务 / 3 语言）
L3 设计流程编排：EDA-Flow-Bench（500任务）

L1+L2已完成，L3进展：
通过真实 Trace 挖掘了一批 Case（Full 3300 / Lite 500）、针对烛龙与若干 LLM 跑评测，可跑出符合预期的结果。
构建评测框架：把脚本类 Case 从开发服务器静态评估迁移到 EDA 服务器实跑评估。
搭建人工核验网站，人工核验进行中（140/500）。


研究能力建设
代表公司发表了三篇论文到arXiv：
ZhuLong: Execution-Grounded LLM Agent for EDA Scripting with Offline API Self-Exploration
Self-Evolving Beyond Human-Crafted Experience for EDA Scripting
Run, Read Back, Refine: Observation Fidelity in Execution-Grounded EDA Agents
三篇论文共同致力于解决EDA Agent 烛龙研发/落地当中的真实（Benchmark构建与SKILL自进化）问题，表达了长鑫存储拥抱国产EDA软件和国产大模型的决心

前两篇投稿公司技术论坛通过摘要筛选
第一篇投稿ASP-DAC，第二篇投稿DATE，均未录用。第三篇投稿DAC，审稿中。


投稿三篇专利，其中一篇通过公司评审。
P20260755 基于理解-生成统一多模态大模型的交互式白板设计辅助系统及方法


排除国创合作项目的合规风险，按期完成验收。


自研芯片领域MLLM 通用能力：
自研模型Baize-VL-14B-R1.10 (CXMT) 12个benchmark均分达到SOTA（Gemini3 Pro、Qwen3-VL、Seed-VL1.6等）的80.9%

但由于reorg失去80%算力，以及“多模态非EDA Agent烛龙落地必需”的优先级调整，未继续在MLLM方向投入
转而预研Baize-LLM-2B，目标调整为：
1.大小模型协作以实现EDA Agent 烛龙的降本增效
2.预训练Baize-LLM-2B，争取在math/code/agentic方向上超越SOTA（MiniCPM5-2B），后者在EDA-Eval-PyAether上达到39%的可观评分。
3.后训练Baize-LLM-2B，争取通过大小模型协作，在 EDA-Scripting-Bench（449）和EDA-Flow-Bench 上达到 “大+小>大” 的降本增效目标。

目前Baize-LLM-2B预训练进展顺利。


自研EDA领域 Harness 启明（Qiming），尝试把Pi的极简架构推向极致，并对EDA Agent 烛龙的环境进行深度适配。
目标：2027年烛龙平台化，cline-core/opencode-sdk作为内核插件。届时如果可以Qiming提升到可以跟顶流Harness匹敌的水平，就可以把Qiming作为一个可配置项上线。

2027年上半年论文投稿目标：将1）领域Benchmark（EDA-Flow-Bench），2）领域Harness（Qiming），3）领域SLM（Baize）整合成一个大小模型协作的agent系统架构，投稿ICCAD。





