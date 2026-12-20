# -*- coding: utf-8 -*-
"""2612.12725 中译：行号 -> 中文内容（行号对应 tex_src 原文）。"""

RANGES = []

# ---- 导言区：中文适配（唯一允许的新增）----
RANGES.append((27, 27, r"""% ---------------- 中文适配（唯一允许的新增）----------------
\usepackage{xeCJK}
\setCJKmainfont{Noto Serif CJK SC}[BoldFont=Noto Sans CJK SC]
\setCJKsansfont{Noto Sans CJK SC}
\setCJKmonofont{Noto Sans Mono CJK SC}
\xeCJKsetup{CJKecglue={\hskip 0.08em plus 0.04em minus 0.02em}}
\setlength{\parindent}{2em}
\setlength{\parskip}{0pt}
% ----------------------------------------------------------"""))

# ---- 标题 ----
RANGES.append((76, 77, r"""\title{什么让智能体技能真正有效？}
\subtitle{面向 LLM 编程智能体的技能组件受控留一消融研究}"""))

# ---- 摘要 ----
RANGES.append((118, 118, r"""智能体技能（agent skill）是编程智能体在开始工作前阅读的简短自然语言文档，如今已大量公开发布，但它们多凭直觉撰写，关于其中哪些部分真正提升表现的证据很少。本文对技能组件做受控的留一消融。对每个任务，先撰写一份包含四个部分（流程、示例、验证与恢复建议）的技能，再由脚本机械地派生出六种条件：完整技能、四个各恰好省略一个部分的变体，以及无技能基线。我们在 Claude Code 内用 Claude Haiku 4.5 与 Claude Sonnet 5 评测 12 个来自 SWE-bench Lite 的真实 GitHub issue，以及 12 个预先植入 QuixBugs 缺陷的专门构建仓库，每种配置重复六次试验（共 1,728 次完整记录的运行）。在 SWE-bench Lite 上，技能把 Haiku 4.5 的解决率从 30.6\% 提升到 88.9\%，把 Sonnet 5 的解决率从 80.6\% 提升到 100\%，主要机制是把智能体引导到需要修改的文件；带技能的较弱模型胜过不带技能的较强模型。在 issue 本身已点名受影响包的专门构建仓库上，技能对成功率没有可测量的影响。删除单个部分最多使通过率变化 6.9 个百分点，以 12 个任务的规模不足以分辨，但轨迹指标能把这些部分区分开：删除流程比删除任何其他部分都更延后对目标文件的首次修改（$p<0.001$），因为正是流程把已定位的缺陷转化为修复。因此，技能的有效性取决于它所提供的信息、把该信息转化为行动的有序计划，以及它所规定的动作能否在智能体的环境中执行。我们据此给出面向技能作者、面向智能体配置团队、以及面向技能评测的指导。"""))

# ---- 关键词 ----
RANGES.append((146, 146, r"""\keywords{智能体技能, 大语言模型, 编程智能体, 消融研究, 自动程序修复, SWE-bench, 提示工程, 智能体轨迹}"""))

# ---- 1 引言 ----
RANGES.append((151, 151, r"""\section{引言}"""))

RANGES.append((154, 154, r"""诸如 Claude Code 之类的大语言模型（LLM）智能体能够阅读代码库、执行命令并自主修改文件。为让这类智能体专精于某一类任务，开发者越来越多地为它提供\emph{智能体技能}（agent skill）：一份智能体在开始工作前阅读的简短自然语言文档~\cite{anthropic_skills_docs,anthropic2025introducing}。一份典型技能由四类内容组成：逐步的\textbf{流程}（procedure）、示范性的\textbf{示例}（examples）、供智能体确认自身工作的\textbf{验证}（validation）检查，以及失败后使用的\textbf{恢复建议}（recovery advice）。如今技能已大量公开发布~\cite{ling2026agentskills}，但它们通常凭直觉撰写，关于其中哪些组件提升表现、哪些冗余、哪些甚至可能适得其反，证据仍然很少。这个问题具有实际后果：技能中的每一个 token 在智能体每次阅读时都要付出成本，而设计不良的技能可能损害而非改善智能体的行为。"""))

RANGES.append((156, 156, r"""我们通过受控的\emph{留一消融}（leave-one-out ablation）来回答这一问题。对每个任务，先撰写一份技能，再由它自动生成六个变体：完整技能、四个各恰好省略一个组件的变体，以及无技能基线。其余因素（任务、模型、指令与步数预算）全部保持不变，因此结果的差异可以归因于被省略的组件。每个变体都在两套软件工程任务集上重复评测——一是植入缺陷的小型专门构建仓库，二是来自开源项目（seaborn、requests 与 sympy）的真实 issue——并使用能力不同的两个模型：Claude Haiku 4.5 与 Claude Sonnet 5。结果通过执行各项目的测试来验证，智能体的每个动作都被记录，因此分析既能解释组件\emph{是否}提升成功率，也能解释它\emph{如何}影响行为。本研究回答五个研究问题："""))

RANGES.append((159, 164, r"""
    \item \textbf{RQ1（有效性）：}与不使用技能相比，提供技能能否提升智能体的任务成功率？
    \item \textbf{RQ2（机制）：}哪些具体的技能组件（流程、示例、验证、恢复建议）驱动了观察到的增益？
    \item \textbf{RQ3（泛化性）：}技能的有效性以及驱动它的组件，能否从较简单的任务迁移到更复杂的仓库级任务——既跨任务集（从专门构建的 QuixBugs 仓库级任务到真实世界的 SWE-bench Lite issue），也在 SWE-bench Lite 内部（从较易到较难的实例）？
    \item \textbf{RQ4（效率）：}在各技能条件下，任务成功率与成本（token、工具调用、步数）之间存在怎样的权衡？
    \item \textbf{RQ5（交互）：}每个组件的贡献是否依赖于任务难度与模型能力？
\end{itemize}"""))

RANGES.append((166, 166, r"""\paragraph{主要发现。} 在真实 GitHub issue 上，技能把较弱模型的成功率从 30.6\% 提升到 88.9\%，把较强模型的成功率从 80.6\% 提升到 100\%，主要机制是把智能体引导到正确的文件；带技能的 Haiku 4.5 表现优于不带技能的 Sonnet 5。在 issue 已点名受影响包的专门构建仓库上，技能对成功率没有可测量的影响。每套任务集只有 12 个任务，组件之间的成功率差异太小而无法分辨，因此改用轨迹指标对组件排序：流程是最有影响的组件，其次是恢复建议，示例的贡献最小。"""))

RANGES.append((168, 168, r"""\paragraph{贡献。} 本研究有三项贡献："""))

RANGES.append((170, 173, r"""    \item 据我们所知，这是首个技能内部的受控消融：每种条件都由同一份标准技能机械派生，因此条件之间的差异不能归因于撰写方式的差别。
    \item 证据表明，当成功率处于或接近天花板时，由完整工具调用日志得到的轨迹指标——尤其是智能体首次修改待修文件的步数——可以对通过率无法区分的技能组件进行排序。
    \item 对技能在何种条件下才有帮助的说明：需要定位的任务、较弱的模型、较难的实例，以及技能所规定的动作确实可以执行的环境；并给出面向技能作者与智能体配置团队的具体建议。\end{enumerate}"""))

RANGES.append((175, 175, r"""本文其余部分安排如下。第~\ref{sec:related} 节回顾相关工作，第~\ref{sec:method} 节描述研究设计，第~\ref{sec:results} 节按研究问题报告结果。第~\ref{sec:discussion} 节讨论什么使技能有效及其对实践的含义，第~\ref{sec:threats} 节讨论效度威胁，第~\ref{sec:future} 节展望未来工作，第~\ref{sec:conclusion} 节总结。附录~\ref{app:skill} 复现一份示例技能，附录~\ref{app:cyber} 报告该设计向漏洞修复的初步扩展。"""))

# ---- 2 背景与相关工作 ----
RANGES.append((178, 178, r"""\section{背景与相关工作}"""))

RANGES.append((181, 181, r"""智能体技能迅速成为 LLM 智能体的基础设施层，并在 Anthropic 的 Agent Skills 规范~\cite{anthropic2025equipping,anthropic2025introducing} 中定型——本研究中的每份技能都采用该格式；然而其中哪些组件驱动表现，仍基本未被检验~\cite{ling2026agentskills}。特别地，尚无研究以受控的、技能内部的方式操纵单个技能的各组件，以隔离各自的贡献。本节回顾关于技能有效性的证据、被消融组件的来源，以及用于对照的基准与系统。"""))

RANGES.append((183, 183, r"""\subsection{关于技能有效性的证据}"""))

RANGES.append((185, 185, r"""SkillsBench~\cite{li2026skillsbench} 引出了 RQ1：在 87 个任务、18 种模型-工具框架配置上，精选技能把通过率从 33.9\% 提升到 50.5\%，但提升并不均匀（+4.1 到 +25.7 个百分点，其中 13 个任务为负），这种异质性正是 RQ5 从任务难度与模型能力角度考察的。其设计中的消融最接近 RQ2：由一至三个模块组成的技能包和紧凑技能优于更大的技能包与完备文档，说明部分技能内容是冗余的——这一假设正可由留一消融直接检验。然而，这些消融是在事后对各自独立撰写的技能分组，因而无法把内容与撰写方式分开，作者也指出增益可能部分来自额外的上下文。我们的设计通过从同一份标准技能机械派生每种条件来消除这一混淆，并采用 SkillsBench 的归一化增益以便比较。"""))

RANGES.append((187, 187, r"""EffiSkill~\cite{wang2026effiskill} 表明组件消融是可行的：它消融代码效率技能框架中的检索、相关性与组合组件，发现各组件独立贡献，且退化程度随模型骨干而异，这促使我们在两个能力不同的模型上运行每种条件。它观察到仅靠思维链指令收益甚微，这支持我们的前提：有效性取决于所编码的过程性知识，而非展开阐述——\cond{minus\_procedure} 条件正是对此的检验。"""))

RANGES.append((189, 189, r"""\citet{ling2026agentskills} 确立了该问题的现实相关性：在 40,285 份公开技能中，多数面向软件工程工作流，即我们主要实验的领域；其中位长度为 1,414 个 token，意味着每一节都会带来重复成本，这一点由 RQ4 度量；46.3\% 与另一份列表的意图重复，9\% 处于最高安全风险等级。\citet{schmotz2025injection} 与 \citet{liu2026skillsinwild} 进一步指出技能文件是提示注入的载体、技能市场可被大规模利用；因此本研究中的所有技能均由团队自行撰写，未取自公开来源。"""))

RANGES.append((191, 191, r"""\subsection{被消融组件的来源}"""))

RANGES.append((193, 193, r"""每个被消融的部分都有先例，指明删除它应当影响什么。ReAct~\cite{yao2023react} 交替进行推理与行动，这正是 Claude Code 运行的循环，因此流程一节是其中执行的有序计划；思维链提示~\cite{wei2022cot} 与自一致性~\cite{wang2022selfconsistency} 是该组件的动机来源，而思维树（Tree of Thoughts）~\cite{yao2023tot} 与由少到多提示（least-to-most prompting）~\cite{zhou2023leasttomost} 则对应每个流程所遵循的分解：检查什么、哪里错了、要改什么。Reflexion~\cite{shinn2023reflexion} 表明对失败进行反思的智能体优于不反思者，这促成了恢复建议，也促使我们在一次运行内把失败的检查输出返回给智能体——否则该节无从作用。Self-Refine~\cite{madaan2023selfrefine} 则是验证与恢复两节"检查—修改"行为的先例。"""))

RANGES.append((195, 195, r"""Voyager 的技能库~\cite{wang2023voyager}、SkillWeaver 中的自改进技能发现~\cite{zheng2025skillweaver}、可复用的隐式构件~\cite{jin2026primitives} 与 Agent Workflow Memory~\cite{wang2024awm} 都自动构建或存储技能，而本研究固定一份手写技能并消融其组件。Toolformer~\cite{schick2023toolformer} 启发了未被消融的工具使用指导组件——这里改为保持工具访问不变。\citet{wang2024survey} 的综述提供了定义这四个组件所用分类法，\citet{sapkota2025agents} 把我们的单智能体设计置于单智能体与多智能体系统的区分之中，\citet{cemri2025multiagent} 的失败模式分类法则先于我们对失败运行的规则化分类。"""))

RANGES.append((197, 197, r"""\subsection{基准与可比系统}"""))

RANGES.append((199, 199, r"""QuixBugs~\cite{lin2017quixbugs} 提供确定性的测试判定，无需 SWE-bench~\cite{jimenez2024swebench} 那样的基础设施，也不像 HumanEval~\cite{chen2021codex} 那样局限于函数级，因此构成了我们的第一条流水线。固定答案的基准有污染风险~\cite{jain2025livecodebench}，而 SWE-bench 含泄漏或描述不足的解答~\cite{aleithan2024swebenchplus}，SWE-bench Verified~\cite{chowdhury2024verified} 将其筛除；这部分促使我们使用任务专用技能（直接点名有缺陷的文件，而不依赖记忆），并用官方未修改的工具框架评分。"""))

RANGES.append((201, 201, r"""由于我们的证据大多来自 SWE-bench Lite，结果最好与那些通过脚手架而非指令改进智能体的系统对照。SWE-agent 的界面重设计~\cite{yang2024sweagent} 在模型不变的情况下把解决率从 3.8\% 提升到 12.5\%，AutoCodeRover 基于 AST 的搜索与故障定位~\cite{zhang2024autocoderover} 在 SWE-bench Lite 上达到 19\%，Agentless~\cite{xia2025agentless} 固定的"定位—修复—验证"流水线达到 32.67\%。与把定位视为明确第一步的 AutoCodeRover 和 Agentless 类似，我们的技能也在该阶段起作用，但通过提示内容实现且工具框架固定；沿用它们报告逐 issue 成本的做法，我们报告每个已解决任务的成本（RQ4）。\citet{liu2025agentsse} 对 124 篇此类论文的综述确认，多数增益来自工具框架的改动。AgentBench~\cite{liu2023agentbench} 与 WebArena~\cite{zhou2024webarena} 促使我们把该设计延伸到软件工程之外；我们以一项初步的漏洞修复研究（附录~\ref{app:cyber}）迈出第一步，其基于攻击的验证器借鉴了 \citet{zhou2024vulnrepair} 对 LLM 漏洞检测与修复的论述。"""))

RANGES.append((203, 203, r"""\paragraph{空白。} 因此，已有工作表明技能带来的帮助并不均匀、组件消融是可行的，而 SWE-bench 上的增益主要来自工具框架设计。尚待解决的是：一项受控的技能内留一消融，在记录完整轨迹的同时隔离每个组件的贡献，从而可以机制性地解释效应，而不只把它当作通过率的总体差异。"""))


# ---- 3 研究设计 ----
RANGES.append((206, 206, r"""\section{研究设计}"""))

RANGES.append((209, 209, r"""\subsection{留一消融}"""))

RANGES.append((211, 211, r"""本研究是对单一文档的受控留一消融。对每个任务，按 Anthropic 的 Agent Skills 格式~\cite{anthropic_skills_docs} 撰写一份含四节（\texttt{Procedure}、\texttt{Examples}、\texttt{Validation} 与 \texttt{Recovery Advice}）的技能；附录~\ref{app:skill} 复现其中一份。脚本 \texttt{generate\_variants.py} 解析各节标题，产生六种\emph{条件}：\cond{full}、每个部分对应的一个 \cond{minus\_*} 变体（\cond{minus\_procedure}、\cond{minus\_examples}、\cond{minus\_validation} 与 \cond{minus\_recovery}），以及 \cond{no\_skill}。由于每个变体都由同一份标准文件机械派生，任意两种条件恰好相差一节，结果的差异可归于该节而非撰写差异。图~\ref{fig:pipeline} 展示完整流水线；所有任务集共享生成器、条件集、试验结构与指标代码，因此结果可跨数据集与模型直接比较。"""))

RANGES.append((220, 220, r"""\node[wide] (skill) {每个任务的专用技能（每节都写明修复位置）：流程 + 示例 + 验证 + 恢复建议 $\rightarrow$ \texttt{generate\_variants.py}};"""))

RANGES.append((222, 227, r"""    \node[box] (noskill)  {无技能（下界）};  &
    \node[box] (minusex)  {去掉示例};    &
    \node[box] (minusval) {去掉验证};  &
    \node[box] (minusrec) {去掉恢复建议};    &
    \node[box] (minusproc){去掉流程};   &
    \node[box] (full)     {完整技能（上界）}; \\"""))

RANGES.append((230, 230, r"""    {各任务上的 Claude Code 智能体（QuixBugs 仓库级任务、SWE-bench Lite），Claude Haiku 4.5 与 Claude Sonnet 5，每种条件六次试验；失败的检查结果在步数预算内返回给智能体};"""))

RANGES.append((232, 232, r"""    {GitHub Actions：每个模型一个 workflow $\times$ 每种条件一个 job；容器化的隐藏 pytest 或官方 \texttt{swebench} 工具框架};"""))

RANGES.append((234, 234, r"""    {轨迹日志 $\rightarrow$ 通过率、归一化增益、bootstrap 置信区间、配对符号翻转检验、首次目标修改步数、成本、失败类型 $\rightarrow$ RQ1--RQ5};"""))

RANGES.append((242, 242, r"""\caption{评测流水线。由每份标准技能机械生成六种条件，智能体在每个任务上重复试验运行，在隔离容器中评分，并从完整的工具调用日志进行分析。}"""))

RANGES.append((244, 244, r"""\Description{一张流程图。描述任务专用技能与其变体生成器的方框连向六个条件方框：无技能、去掉示例、去掉验证、去掉恢复建议、去掉流程与完整技能。六个方框连向 Claude Code 智能体运行的方框，再连向 GitHub Actions 评测的方框，最后连向针对 RQ1 至 RQ5 的轨迹分析的方框。}"""))

RANGES.append((247, 247, r"""\subsection{任务集}"""))

# ---- 3.4-3.7 ----
RANGES.append((271, 271, r"""\subsection{技能撰写}"""))

RANGES.append((273, 273, r"""两项技能设计决策影响着所有结果。第一，预实验表明：每个领域一份通用技能在仓库级任务上没有可测量的改进，反而增加提示长度；因此主要任务集为每个任务使用一份\textbf{任务专用}技能，通过 \texttt{SKILL\_MODE} 设置选择，并保留通用技能作对照。由此得到的技能在 SWE-bench Lite 上长 426--822 词，在 QuixBugs 上长 461--544 词。12 份 SWE-bench Lite 技能有 10 份直接写出所需改动，而 12 份 QuixBugs 技能都只指出有缺陷的代码。"""))

RANGES.append((275, 275, r"""第二，\textbf{修复位置在每一节中都写明}。在初版（v1.0）QuixBugs 技能中，位置只出现在 \texttt{Procedure} 一节，因此删除 \texttt{Procedure} 也同时删掉了位置；由此得到的 19.4 个百分点的整体技能差距，事后证明在很大程度上是这一混淆的产物。在 1.1 版中，位置出现在全部四节，与 SWE-bench Lite 技能一致，于是每个留一成本只反映被删那节的方法内容。"""))

RANGES.append((277, 277, r"""\paragraph{预期的异质性。} 并非每个任务都需要每个组件：SkillsBench~\cite{li2026skillsbench} 报告的增益不均与小技能包优势，以及 EffiSkill~\cite{wang2026effiskill} 报告的随骨干而变的退化，都表明组件的价值可能同时依赖任务与模型。因此 RQ5 通过在同一任务集上跨两个模型、并在每个数据集内跨难度分组比较各组件的归一化增益来回答。"""))

RANGES.append((281, 281, r"""两个模型都在 Claude Code 的 ReAct 式工具循环中运行~\cite{yao2023react,xu2026responses}，仅限 \texttt{Read}、\texttt{Edit}、\texttt{Write}、\texttt{Bash} 与 \texttt{Glob} 工具，禁用网络搜索与子智能体；该工具框架在结构上与 OpenHands~\cite{wang2025openhands} 可比。步数预算在 SWE-bench Lite 上为 30，在 QuixBugs 上为 15。重复发生在两个层面。一次运行内，失败的检查输出返回给智能体，使恢复建议一节有机会起作用~\cite{shinn2023reflexion}。跨运行，每个（任务，条件）对重复六次独立\emph{试验}，每个模型每个任务集产生 432 次运行，总计 1,728 次。"""))

RANGES.append((285, 285, r"""在 Modal（无服务器平台）上的评测遇到了兼容性问题，而单台工作站的磁盘空间不足以容纳 SWE-bench Lite 的评测镜像。最终流水线运行在 GitHub Actions 上，沿两个维度并行：每个模型一个 workflow，使模型之间不共享速率限制与故障；每种条件一个矩阵 job，各自在隔离容器中针对同一判定标准评分，最后由一个 job 合并结果。"""))

RANGES.append((289, 289, r"""主要指标是通过率，并同时报告 SkillsBench~\cite{li2026skillsbench} 的归一化增益："""))

RANGES.append((293, 293, r"""它表示技能弥合了可用提升空间的多大比例。由于同一任务的各次试验高度相关，分析单元是任务：我们报告基于任务的 95\% bootstrap 区间，以及基于任务配对的精确双侧符号翻转置换检验。"""))

RANGES.append((295, 295, r"""次要指标来自每次运行的工具调用日志：步数（长的工具调用链也正是上下文管理成为瓶颈之处~\cite{liu2026context}）、工具调用数、token、卡住运行率、首次修改\emph{目标}文件（即参考修复所修改的文件）的步数、最后一次修改后是否存在可用的检查，以及\emph{死端}调用，即无法成功的命令，例如收集不到任何测试的测试调用。由于这类指标众多，孤立的 $p<0.05$ 只视为提示性证据，只有在另一数据集或模型上复现的结果才作为发现报告。失败的运行按规则分类为：从未修改、修改了非目标文件、修改了目标文件但之后没有可用检查、或检查后仍然错误。"""))

RANGES.append((297, 297, r"""\subsection{设计迭代}"""))

RANGES.append((300, 300, r"""上述若干设计选择是对研究过程中遇到的问题的回应；我们予以报告，因为它们各自影响结果的解读方式。"""))

RANGES.append((303, 308, r"""    \item \textbf{天花板与地板效应。} 在 40 个孤立的 QuixBugs 函数上，Gemini Flash-Lite 与两个 Claude 模型在所有条件下都成功，而 Qwen2.5-Coder 3B（35--42.5\%）没有表现出任何一致的条件排序，因此孤立函数无法区分各条件。研究于是转向专门构建的仓库、再转向真实 GitHub issue，加入更难的 SWE-bench 实例，并归档了孤立流水线。
    \item \textbf{试验间方差。} 把每种条件的运行分为试验 1--3 与 4--6，会使单个条件变动最多 16.7 个百分点，足以改变各节的排序。因此所有结果都使用六次试验，发现依据效应量以及在任务、数据集与模型间方向的一致性来判断，而不只看 $p$ 值。
    \item \textbf{上文所述的位置混淆}是通过比较两个数据集的技能文件发现的，并通过重写 QuixBugs 技能（v1.1）并重跑两个模型来解决。
    \item \textbf{外部依赖。} \texttt{requests} 实例上间歇性的评分失败被追查到外部 httpbin.org 服务，受影响运行在该服务恢复后重新评分。用量限制推迟了 Sonnet 5 的运行，但没有截断它。

    \item \textbf{环境不匹配。} 轨迹分析发现 QuixBugs 沙箱缺少可见测试和 \texttt{python} 可执行文件。由于所有条件都在同一环境中运行，这 864 次运行予以保留，并把该不匹配作为结果解释的一部分（RQ3）。
    \item \textbf{工具框架泄漏。} 432 次 Sonnet 5 QuixBugs 运行中有 4 次调用了允许列表之外的一个连接器工具。这 4 次全部通过，任何已报告的结果都不改变，但工具集不能称作完全受限。"""))
# ---- 4 结果 ----
RANGES.append((312, 312, r"""\section{结果}"""))

RANGES.append((315, 315, r"""本节按研究问题报告两个主要任务集最终六次试验运行的结果。表~\ref{tab:passrate} 给出 RQ1--RQ3 所依赖的通过率。"""))

RANGES.append((318, 318, r"""\caption{各条件的通过率，每格为 12 个任务 $\times$ 6 次试验。方括号给出基于任务的 95\% bootstrap 区间（在通过率为 100\% 或接近 100\% 处省略）。}"""))

RANGES.append((323, 323, r"""\textbf{条件} & \textbf{SWE-bench Lite，Haiku 4.5} & \textbf{SWE-bench Lite，Sonnet 5} & \textbf{QuixBugs，Haiku 4.5} & \textbf{QuixBugs，Sonnet 5} \\"""))

RANGES.append((335, 335, r"""\subsection{RQ1：有效性}"""))

RANGES.append((338, 338, r"""\paragraph{技能提升了两个模型在 SWE-bench Lite 上的成功率，但在 QuixBugs 上没有。} 在真实 GitHub issue 上，每种技能条件都优于 \cond{no\_skill}：对 Haiku 4.5 高出 51--58 个百分点（\cond{full}：+58.3，12 个实例中 10 个改善、无一变差），对 Sonnet 5 高出 18--19 个百分点（\cond{full}：+19.4，5 个改善、无一变差）。一种运行级置换检验——在每个实例的运行之间置换条件标签，因而使用每种条件的全部 72 次运行而不混合实例——给出两个模型的 \cond{full} 对 \cond{no\_skill} 均为 $p \le 0.0001$；它描述的是这 12 个实例而非整个 SWE-bench，任何留一比较在该检验上都不显著。技能还提升了可靠性。没有技能时，Haiku 4.5 有 6 个实例从未解出；而有任一技能时，每个实例至少被解出一次。带 \cond{full} 的 Sonnet 5 在每次试验中都解出全部 12 个实例，而不带技能时为 7 个（图~\ref{fig:passrate}）。"""))

RANGES.append((340, 340, r"""在 QuixBugs 上未观察到通过率效应：Haiku 4.5 在 \cond{full} 下为 91.7\%，无技能时 90.3\%（3 个任务改善、6 个持平、3 个变差），Sonnet 5 在全部 432 次运行中通过。QuixBugs 的持平结果掩盖了 Haiku 4.5 的两个相反效应：在 \cond{no\_skill} 仍有提升空间的 5 个任务上，\cond{full} 提升 16.7 个百分点；在总能解出的 7 个任务上则下降 9.5 个百分点。"""))

RANGES.append((376, 376, r"""\caption{SWE-bench Lite 各条件的解决率，含基于实例的 95\% bootstrap 区间。}"""))

RANGES.append((378, 378, r"""\Description{六种条件、两个模型的解决率分组柱状图。Haiku 4.5 带任一技能时为 81.9\% 至 88.9\%，无技能时为 30.6\%。Sonnet 5 带任一技能时为 98.6\% 至 100\%，无技能时为 80.6\%。}"""))

RANGES.append((381, 381, r"""\paragraph{增益的两个阶段。} SWE-bench Lite 上的增益可分解为两个阶段。第一阶段是能否产生修改：没有技能时，Haiku 4.5 只有 50\% 的运行提交了补丁，而有技能时为 85--92\%，并且其 50 次失败的 \cond{no\_skill} 运行中有 36 次以空补丁告终。第二阶段是修改一旦作出是否正确：\cond{no\_skill} 的补丁有 61\% 解决了 issue，而有技能时为 95--98\%。Sonnet 5 以更小的幅度呈现同样的两个阶段（提交补丁：90.3\% 对 100\%；补丁解决 issue：89.2\% 对 98.6--100\%）。整体技能的比较在试验之间也稳定，而单个技能条件则不稳定：Haiku 4.5 的 \cond{minus\_validation} 在试验 1--3 中为 75.0\%，在试验 4--6 中为 91.7\%，但每一项"技能对 \cond{no\_skill}"的比较在两个半区都保持方向一致。"""))

RANGES.append((383, 383, r"""\paragraph{技能的具体程度。} 解读这些结果时应注意每份技能披露了多少信息。12 份 SWE-bench Lite 技能有 10 份写出了所需改动，而 QuixBugs 技能只指出有缺陷的代码。有技能时，48\%（Haiku 4.5）与 66\%（Sonnet 5）的通过补丁与参考修复完全相同，无技能时分别为 14\% 与 28\%。因此 RQ1 的结论是针对高度具体化的技能得出的；只提供提示的技能在困难任务上能否带来可比增益，仍是开放问题。"""))

RANGES.append((385, 385, r"""\subsection{机制：定位}"""))

RANGES.append((388, 388, r"""在 SWE-bench Lite 上，技能的主要作用是引导智能体找到正确的文件。没有技能时，Haiku 4.5 在 43\% 的运行中修改了参考修复所改的文件（Sonnet 5：76\%），有技能时为 79--89\%（96--100\%）；而修改了该文件的运行有 92\%（98.5\%）通过。有技能的运行探索更少、补丁更小：没有技能时，补丁大小为参考修复中位数的 1.6 倍，且 47\% 额外修改了另一个文件，这与 SkillsBench~\cite{li2026skillsbench} 报告的模式——“比任务所需更重的做法”一致。"""))

RANGES.append((390, 390, r"""工具日志显示了智能体行为如何改变。有技能时，Sonnet 5 每次尝试的读文件与搜索调用从 3.8 次降至 1.3--1.7 次，shell 调用从 14.9 次降至 11.0--11.4 次，首次修改从中位数第 7 步前移到第 3--4 步；Haiku 4.5 的读取只从 5.2 次降至 4.0--4.3 次，可见效应在最能利用信息的模型上最强。把首次修改的延迟拆分为"找到目标文件"与"对其采取行动"两部分可以看出，技能更多帮助后者：没有技能时，Sonnet 5 仅晚一步看到目标文件，却要多花九步才修改它。修改时机解释了通过率效应的大部分：仅用首次目标修改的步数预测各条件的通过率，就能还原观测增益的 59\%（Haiku 4.5）与 72\%（Sonnet 5），其余部分来自同样时机下更常正确的修改——这正是写出修复内容的技能所应有的效果。有技能时，两个模型对同一实例写出相同补丁的比例为 49--64\%，无技能时为 14--17\%，说明技能在很大程度上决定了智能体写什么。"""))



RANGES.append((249, 249, r"""任务组织为四个子项目，在真实性与成本之间取舍（表~\ref{tab:subprojects}）。QuixBugs 仓库级任务（以下简称 QuixBugs）与 SWE-bench Lite 是主要任务集。两者都是仓库级，但前者使用专门构建的仓库（训练 SWE 智能体的程序化生成环境的小型类比~\cite{jain2025r2egym}），后者使用真实 GitHub issue；两者的比较，连同 SWE-bench Lite 较易与较难实例的比较，回答 RQ3。"""))

RANGES.append((251, 251, r"""\paragraph{SWE-bench Lite。} 选择 SWE-bench Lite 而非 SWE-bench Verified~\cite{chowdhury2024verified} 是为降低评测成本；并且，鉴于 SWE-Bench+~\cite{aleithan2024swebenchplus} 提出的数据质量疑虑，所有实例均用官方未修改的 \texttt{swebench} 工具框架评分。12 个实例跨三个库（seaborn 4 个、requests 3 个、sympy 5 个），其中两个专因难度较高而加入。"""))

RANGES.append((253, 253, r"""\paragraph{QuixBugs 仓库级任务。} 12 个仓库各自是一个 21--43 行的小型多文件 Python 包，其 issue 文本点名受影响的包，验收测试对智能体隐藏。每个仓库都仿照 QuixBugs~\cite{lin2017quixbugs}：内嵌一个带单行缺陷的小程序，多数是把某个 QuixBugs 程序改名以适配该包，并保留其原有缺陷。"""))

RANGES.append((256, 256, r"""\caption{四个子项目。两个主要任务集给出 RQ1--RQ5 的答案；孤立流水线是预实验，网络安全子项目是在附录~\ref{app:cyber} 报告的初步扩展。}"""))

RANGES.append((261, 261, r"""\textbf{子项目} & \textbf{任务} & \textbf{技能} & \textbf{判定} & \textbf{角色} \\"""))

RANGES.append((263, 267, r"""QuixBugs Agent（孤立） & 40 个单函数缺陷~\cite{lin2017quixbugs} & 通用 & QuixBugs pytest 套件 & 预实验；已归档 \\
QuixBugs 仓库级任务 & 12 个自行编写的小型仓库，各植入一个缺陷 & 专用（v1.1） & 容器化隐藏 pytest & 主任务集 \\
SWE-bench Lite & 12 个真实 GitHub issue（seaborn、requests、sympy） & 专用 & 官方 \texttt{swebench} 工具框架 & 主任务集 \\
Cybersecurity Agent & 21 个自行编写的单函数漏洞修复任务（初版设计为 5 个） & 专用（初版为通用） & 基于攻击：合法输入仍可工作且漏洞利用不再成功 & 初步（附录~\ref{app:cyber}） \\"""))


RANGES.append((392, 392, r"""\subsection{RQ2：机制}"""))

RANGES.append((395, 395, r"""\paragraph{流程是最有影响的一节，其次是恢复建议。} 以通过率排序的原计划在每数据集 12 个任务的规模下无法实现。对 Haiku 4.5 而言，删除某一节使通过率下降 0 到 6.9 个百分点（SWE-bench Lite：\cond{procedure} $-6.9$，\cond{recovery\_advice} $-5.6$，\cond{validation} $-5.6$，\cond{examples} $-1.4$；QuixBugs：$-4.2$，$-5.6$，$0.0$，$-1.4$），没有任何差异可与 \cond{full} 区分，而 Sonnet 5 处于天花板。功效分析表明，要以 80\% 的检验功效检出 \cond{procedure} 的 $-6.9$ 个百分点，大约需要 37 个实例。我们于是重新表述问题：不问哪一节提高成功率，而问哪一节改变智能体通向修复的路径，以首次修改目标文件的步数度量。该指标在全部四个数据集-模型单元中都有变异，且与成功紧密相关：一旦目标文件被修改，各单元中 92--100\% 的运行都会通过。"""))

RANGES.append((398, 398, r"""\caption{相对 \cond{full} 删除各节的效应，在四个数据集-模型单元上合并（共 48 个任务）。延迟以步数预算的百分比表示；$p$ 值来自基于任务配对的精确符号翻转置换检验。}"""))

RANGES.append((403, 403, r"""\textbf{指标} & \textbf{删除流程} & \textbf{删除恢复建议} & \textbf{删除验证} & \textbf{删除示例} \\"""))

RANGES.append((405, 405, r"""首次目标修改的延迟（占预算百分比） & \textbf{+6.7}（$p<0.001$） & +2.1（$p=0.043$） & +1.3（$p=0.30$） & +1.4（$p=0.26$） \\"""))

RANGES.append((406, 406, r"""更晚 / 相同 / 更早的任务数 & 37 / 3 / 8 & 26 / 5 / 17 & 25 / 3 / 20 & 23 / 5 / 20 \\"""))

RANGES.append((407, 407, r"""通过率变化（百分点） & $-3.1$（$p=0.15$） & $-2.8$（$p=0.22$） & $-1.7$（$p=0.46$） & $-1.0$（$p=0.71$） \\"""))

RANGES.append((412, 412, r"""删除 \cond{procedure} 使首次修改目标文件延迟了步数预算的 6.7\%，48 个任务中有 37 个的修改更晚（表~\ref{tab:sections}）。这一延迟在成对比较中超过任何其他一节（$p = 0.001$--$0.012$，经 Bonferroni 校正仍稳健），在每个单元中都最大（图~\ref{fig:delay}），并且在任取一个单元被剔除时仍显著。对延迟做分解可以定位该效应：没有 \cond{procedure} 时，智能体首个看到目标文件的时间并不晚于完整技能（+0.8\%，$p = 0.06$），因为其余各节仍然点名该文件，但对它采取行动却更慢（+5.9\%，$p<0.001$）。\texttt{Procedure} 是唯一按顺序规定"检查什么、哪里不正确、要改什么"的一节，其贡献在于把定位转化为修复。因此它决定的是智能体多快到达修复，而非是否成功（表~\ref{tab:sections} 末行）。\texttt{Procedure} 的影响足迹也最广：它是唯一在 QuixBugs 上降低 Haiku 4.5 有效测试运行数（每次尝试从 0.67 降至 0.39，低于无技能的 0.54）的删除，也是唯一在 QuixBugs 上使 Sonnet 5 明显更贵的删除，抵消了技能带来的步数与 token 节省的约一半。"""))

RANGES.append((457, 457, r"""\subsection{RQ3：泛化}"""))

RANGES.append((460, 460, r"""\paragraph{组件效应在两个维度上都能迁移；整体技能效应从较易到较难的 SWE-bench Lite 实例可以迁移，但从 QuixBugs 到 SWE-bench Lite 不能。}"""))

RANGES.append((462, 462, r"""\emph{在 SWE-bench Lite 内部}，12 个实例划分为 6 个 Hard 实例（Haiku 4.5 无技能时从未解出）与 6 个较易实例。技能在 Hard 实例上帮助更大，对 Haiku 4.5（+91.7 对 +25.0 个百分点）与 Sonnet 5（+30.6 对 +8.3）均如此；Sonnet 5 的结果不构成循环论证，因为分组源自 Haiku 4.5。两组中技能都提高了修改目标文件的运行比例，删除 \cond{procedure} 都造成最大的首次修改延迟（两模型合并：Hard 实例为预算的 +10.5\%，$p = 0.011$；较易实例为 +6.8\%，$p = 0.072$）。对 Haiku 4.5，每种删除在 Hard 实例上都损失 11--17 个百分点，但在较易实例上均无损失——那里技能的任何部分都足够。"""))

RANGES.append((464, 464, r"""\emph{从 QuixBugs 到 SWE-bench Lite}，Haiku 4.5 的每种删除在两个数据集上都不为正，两处领先的仍是同样两节，且 \cond{procedure} 的首次修改延迟在两处都最大，且都发生在看到目标文件之后。然而整体技能效应并不迁移（+1.4 对 +58.3 个百分点）。轨迹表明 QuixBugs 低估该效应有四个原因："""))

RANGES.append((466, 469, r"""    \item \textbf{提升空间有限：}在 \cond{no\_skill} 仍有改进余地的任务上，归一化增益在 SWE-bench Lite 为 0.78，在 QuixBugs 为 0.29。
    \item \textbf{没有定位问题：}QuixBugs 的 issue 点名受影响的包，因此每种条件都有 90--100\% 的运行修改了目标文件。
    \item \textbf{环境与检查步骤不兼容：}没有可见测试或 \texttt{python} 可执行文件，58--73\% 的技能条件测试调用是死端，消耗掉 15 步预算。
    \item \textbf{技能只提示而不写出修复}，如 RQ1 所述。"""))

RANGES.append((471, 471, r"""因此技能各节不能孤立地移植：它们规定的动作必须在智能体环境中可执行。"""))

RANGES.append((473, 473, r"""\subsection{RQ4：效率}"""))

RANGES.append((476, 476, r"""\paragraph{节省的性质取决于模型（表~\ref{tab:cost}）。} Haiku 4.5 在多数运行中都会耗尽步数预算，因此技能无法缩短其尝试；它转而把失败变为成功，使每个已解决的 SWE-bench Lite 实例的步数减少到 1/3.0。对 Sonnet 5，技能缩短每次尝试（SWE-bench Lite 上步数减少 24--28\%、token 减少 17--22\%；QuixBugs 上步数减少 13.5\%，其中约一半在没有 \cond{procedure} 时丧失）。几乎所有失败都是被步数预算终止的运行：814 次自行结束的运行中 812 次通过。按技能文本的字符数计，\cond{examples} 的价值最低——占文本四分之一以上却只贡献 1.4 个百分点；而最短的各节在环境支持时价值最高（SWE-bench Lite 上的 \cond{validation}，QuixBugs 上的 \cond{recovery\_advice}）。"""))

RANGES.append((479, 479, r"""\caption{按数据集与模型的技能成本。""Skill"指五种技能条件。}"""))

RANGES.append((484, 484, r""" & \textbf{SWE-bench Lite，Haiku 4.5} & \textbf{SWE-bench Lite，Sonnet 5} & \textbf{QuixBugs，Haiku 4.5} & \textbf{QuixBugs，Sonnet 5} \\"""))

RANGES.append((486, 486, r"""步数预算 & 30 & 30 & 15 & 15 \\"""))

RANGES.append((487, 487, r"""每次尝试步数，技能 / \cond{no\_skill} & 28.4--29.3 / 29.8 & 19.9--21.0 / 27.5 & 14.5--14.7 / 14.2 & 10.5--11.3 / 12.2 \\"""))

RANGES.append((488, 488, r"""耗尽步数预算的运行比例，技能 / \cond{no\_skill} & 83--96\%（所有条件） & 25--31\% / 60\% & 78--83\% / 65\% & 6--13\% / 21\% \\"""))

RANGES.append((489, 489, r"""每个已解决任务的步数，\cond{full} / \cond{no\_skill} & 32.7 / 97.5 & 20.1 / 34.2 & 15.8 / 15.8 & 10.8 / 12.2 \\"""))

RANGES.append((490, 490, r"""每个已解决任务的节省 & 3.0$\times$ & 1.7$\times$ & 1.0$\times$ & 1.14$\times$ \\"""))

RANGES.append((495, 495, r"""\paragraph{对较弱模型而言，决定成本的是步数预算而非技能。} 一旦目标文件被修改，92--100\% 的运行都会通过；而尚未修改它的运行，成功概率逐步下降：在 SWE-bench Lite 上，第 20 步仍未修改的 Haiku 4.5 运行有 45\% 通过；在 QuixBugs 上，15 步中的第 13 步仍未修改的运行几乎无法挽回（27\%，随后 0\%）。技能花在别处的每一步都取自这一余量，这解释了技能为何会降低 QuixBugs 上的通过率：它在那里发给智能体的检查指令会产生连续的死端调用，在两个模型上都有 10/12 个任务的连续失败变长。从每个通过运行最后一次修改的步数判断，把 QuixBugs 预算从 15 步降到 10 步，Sonnet 5 至多损失 2.8 个百分点，而 Haiku 4.5 会损失 12 到 36 个百分点。因此，只有当预算超过运行仍能达到首次修改的最晚步数时，该预算才经济；而更强的模型、或能把首次修改提前的技能，才允许更短的预算。以 token 计，Sonnet 5 在 SWE-bench Lite 上每个已解决实例节省 1.5 倍（188--199 对 294，按日志的相对单位）；对 QuixBugs 上的 Haiku 4.5，各条件的每次尝试 token 基本持平（150--156）。"""))


RANGES.append((448, 448, r"""\caption{按数据集与模型，删除各节时首次修改目标文件的延迟。删除流程在四个单元中都造成最大延迟。}"""))

RANGES.append((450, 450, r"""\Description{两张水平条形图，分别对应 SWE-bench Lite 与 QuixBugs，显示对每个被删小节、每个模型而言，相对完整技能的首次目标修改延迟。在 SWE-bench Lite 上，去掉流程时 Haiku 4.5 的延迟为 10.0、Sonnet 5 为 7.3；在 QuixBugs 上为 6.0 与 3.6。其他小节的延迟较小，有些略为负值。}"""))

RANGES.append((453, 453, r"""\paragraph{其余各节的作用更窄。} 删除 \cond{recovery\_advice} 使 Haiku 4.5 的卡住运行率在两个数据集上都上升 5.6 个百分点，这是复现性最强的单节效应，但它并非像 Reflexion 所设想的那样通过打破错误循环起作用~\cite{shinn2023reflexion}：没有它时，失败后的下一次调用并不会更容易失败，连续失败也不更长，两个模型都几乎不会逐字重试同一个失败调用（约每十四次失败一次）。增加的卡住运行实际是从未决定去修改的运行。\texttt{Validation} 只在测试可执行之处起作用：删除它使 Haiku 4.5 在 SWE-bench Lite 上的卡住运行率从 6.9\% 升到 18.1\%，但在 QuixBugs 上毫无影响，因为其沙箱不提供可运行的测试。\texttt{Examples} 在每一项指标上都是影响最小的一节。"""))

RANGES.append((455, 455, r"""\paragraph{各节存在重叠。} 四节中任取三节都能保留 Haiku 4.5 在 SWE-bench Lite 上增益的 88--98\%，因为每节都会重述位置，且在 SWE-bench Lite 上还会重述大部分修复内容。因此很小的留一成本说明的是与其余小节的冗余，而非无关。然而在修改时机上，\cond{procedure} 在每个单元中都是最难替代的一节：没有它，技能只保留 33--78\% 的首次修改加速，而其他不完整技能保留 77--119\%——这是独立于合并检验、通向同一排序的另一条路径。"""))


RANGES.append((497, 497, r"""\subsection{RQ5：与难度和能力的交互}"""))

RANGES.append((500, 500, r"""\paragraph{更强的模型得分增幅更小，但弥合提升空间的比例并不更小；且增益集中于最难的任 务。} 在 SWE-bench Lite 上，\cond{full} 的提升从 58.3 个百分点（Haiku 4.5）降到 19.4（Sonnet 5），且在 12 个实例中有 10 个对 Haiku 4.5 更大（$p = 0.015$）；然而归一化增益为 0.84 对 1.00。带技能的 Haiku 4.5（88.9\%）胜过不带技能的 Sonnet 5（80.6\%），弥合了两者能力差距的 78\%；在 QuixBugs 上则只弥合 14\%。就任务难度而言（图~\ref{fig:difficulty}），实例按 Haiku 4.5 的无技能结果分组，Sonnet 5 提供了非循环的检验：其提升的 79\% 落在 Haiku 4.5 无技能时从未解出的 6 个实例上。在 QuixBugs 上，Haiku 4.5 的提升随难度区间递增（$-12.5$、$0.0$、$+22.2$ 个百分点），方向一致但运行数太少，不足以定论。"""))

RANGES.append((521, 521, r"""\caption{按难度分组（分组依据 Haiku 4.5 的 \cond{no\_skill} 结果）的 SWE-bench Lite 上 \cond{full} 相对 \cond{no\_skill} 的提升。}"""))

RANGES.append((523, 523, r"""\Description{三个难度分组上完整技能相对无技能提升的分组柱状图。Hard：Haiku 4.5 为 91.7 个百分点，Sonnet 5 为 30.6。Medium：30.0 与 10.0。Easy：两者均为 0。}"""))

RANGES.append((526, 526, r"""\paragraph{能力还改变了技能消除哪些失败。} 在 \cond{no\_skill} 的失败中，78\%（Haiku 4.5）与 79\%（Sonnet 5）要么从未修改、要么改错了文件，因此技能的定位作用针对的是两个模型的主要失败类型。有技能时，Sonnet 5 剩余的失败中没有这一类（全是对正确文件的不正确补丁），而 Haiku 4.5 仍有 66\% 属于此类，多是在 30 步预算耗尽前未能修改的运行。残余失败集中在 \texttt{sympy-18199} 与 \texttt{requests-2674} 两个实例上，占 Haiku 4.5 技能条件 54 次失败中的 33 次，以及 Sonnet 5 全部 3 次失败；前者需要代码库中并不存在的算法，而非局部修改。两个模型对难度的判断只部分一致（逐实例 \cond{no\_skill} 通过率的秩相关为 0.51），因此非循环的解读依赖 Sonnet 5。"""))

# ---- 5 讨论 ----
RANGES.append((529, 529, r"""\section{讨论}"""))

RANGES.append((533, 533, r"""\caption{实践建议及其证据。所有建议都针对任务专用技能（多会写出修复），并针对同一工具框架中的两个 Claude 模型。}"""))

RANGES.append((538, 538, r"""\textbf{建议} & \textbf{证据} \\"""))

RANGES.append((540, 540, r"""\multicolumn{2}{l}{\emph{何时使用技能}} \\"""))

RANGES.append((541, 541, r"""面向需要定位的目标任务 & SWE-bench Lite：+58.3（Haiku 4.5）与 +19.4（Sonnet 5）个百分点；issue 点名包的 QuixBugs：+1.4 与 0 \\"""))

RANGES.append((542, 542, r"""预期最难任务上增益最大 & Hard 实例：Haiku 4.5 为 +91.7 对 +25.0 个百分点；Sonnet 5 提升的 79\% 落在 6 个 Hard 实例上 \\"""))

RANGES.append((543, 543, r"""技能可替代更大的模型 & 带技能的 Haiku 4.5 为 88.9\%，不带技能的 Sonnet 5 为 80.6\% \\"""))

RANGES.append((544, 544, r"""在没有可搜索内容处避免使用技能 & 初步结果（附录~\ref{app:cyber}）：在单函数安全任务上，Sonnet 5 每次试验成本约高 16\% \\"""))

RANGES.append((546, 546, r"""\multicolumn{2}{l}{\emph{如何撰写技能}} \\"""))

RANGES.append((547, 547, r"""把主要精力投入流程，写成有序步骤 & 删除后首次修改延迟最大：占预算 +6.7\%，48 个任务中 37 个更晚，$p<0.001$ \\"""))

RANGES.append((548, 548, r"""只纳入能真正运行的验证检查 & 去掉验证后，Haiku 4.5 在 SWE-bench Lite 上卡住比例从 6.9\% 升至 18.1\%；测试无法运行处无影响 \\"""))

RANGES.append((549, 549, r"""恢复建议应促使智能体决定去修改 & 去掉它后，两个数据集上卡住运行均增加 5.6 个百分点；连续失败并未变长 \\"""))

RANGES.append((550, 550, r"""首先精简示例 & 占文本四分之一以上，仅贡献 1.4 个百分点 \\"""))

RANGES.append((551, 551, r"""在每一节写明位置；保持技能紧凑 & 任取三节可保留 Haiku 4.5 在 SWE-bench Lite 上增益的 88--98\%；v1.0 的位置混淆 \\"""))

RANGES.append((553, 553, r"""\multicolumn{2}{l}{\emph{如何运行与评测技能}} \\"""))

RANGES.append((554, 554, r"""让每条规定的命令都可执行 & 测试无法运行处，58--73\% 的规定测试调用是死端 \\"""))

RANGES.append((555, 555, r"""把失败的检查输出返回给智能体 & 恢复建议与验证只对该输出起作用 \\"""))

RANGES.append((556, 556, r"""把步数预算设在最晚的首次修改之后 & QuixBugs 上从 15 步降到 10 步：Sonnet 5 至多 $-2.8$ 个百分点，Haiku 4.5 为 $-12$ 到 $-36$ \\"""))

RANGES.append((557, 557, r"""把自行结束的运行视为成功信号 & 814 次自行结束的运行中 812 次通过 \\"""))

RANGES.append((558, 558, r"""在重复运行、轨迹与大量任务上评测 & 三次而非六次试验会使某条件变动最多 16.7 个百分点；按通过率分辨流程约需 37 个任务 \\"""))


RANGES.append((563, 563, r"""\subsection{什么使技能有效}"""))

RANGES.append((565, 565, r"""综合来看，结果表明技能的有效性取决于三个属性，而分节结构只是其中之一。"""))

RANGES.append((567, 567, r"""\paragraph{智能体所缺的信息。} 整体技能效应在智能体必须自行找到代码时最大（SWE-bench Lite 而非 QuixBugs），在较弱模型与最难实例上也最大；当 issue 已点名位置时它消失；其中很大一部分反映的是写出修复内容的技能。这与 SkillsBench~\cite{li2026skillsbench} 报告的异质增益一致，也提示它报告的跨任务差异可能主要反映技能所弥合的信息缺口大小。"""))

RANGES.append((569, 569, r"""\paragraph{把信息转化为行动的有序计划。} 每一节都点名位置，但只有删除 \cond{procedure} 才持续地推迟修改，而且是在文件已被看到之后推迟。这正是 ReAct 式分解~\cite{yao2023react} 与由少到多提示~\cite{zhou2023leasttomost} 赋予显式计划的角色；它也支持一个前提——源自 EffiSkill 关于仅靠思维链指令收益甚微的发现~\cite{wang2026effiskill}——即收益在于所编码的过程性知识，而不在于展开阐述。"""))

RANGES.append((571, 571, r"""\paragraph{在智能体环境中的可执行性。} 检查指令在测试可运行处有帮助，在不可运行处则消耗预算，因此同一节可能因沙箱不同而有益或有害；而恢复建议是通过促使智能体决定去修改来起作用，而非通过使智能体反思错误。"""))

RANGES.append((573, 573, r"""各节之间的重叠也解释了紧凑技能为何优于完备技能~\cite{li2026skillsbench}：一旦位置与计划在场，其余各节在很大程度上只是重述它们。最后，这些结果把技能与第~\ref{sec:related} 节回顾的脚手架方法并列。SWE-agent、AutoCodeRover 与 Agentless 通过工具框架改进定位~\cite{yang2024sweagent,zhang2024autocoderover,xia2025agentless}；任务专用技能仅通过提示、在工具框架固定的情况下达到可比效果，但前提是其作者已经知道缺陷所在。"""))

RANGES.append((575, 575, r"""\subsection{对实践者的启示}"""))

RANGES.append((577, 577, r"""这些发现适用于三类人：把缺陷修复与 issue 处理委托给编程智能体的软件工程师（包括持续集成机器人与 issue 分诊等无人值守用法）；撰写与维护技能的实践者（无论是团队内部库还是公开市场）；以及为智能体选择模型、步数预算与工具集的团队。表~\ref{tab:guidelines} 汇总了建议及其背后的证据。"""))

RANGES.append((579, 579, r"""\paragraph{把工作委托给编程智能体的工程师。} 技能在智能体必须定位代码时最有价值，其增益集中于最难的任务（对 Haiku 4.5，在最难的 SWE-bench Lite 实例上 +91.7 个百分点，其余为 +25.0）；当 issue 已点名位置时，它主要增加的是提示长度。技能可以替代更大的模型（带技能的 Haiku 4.5 为 88.9\%，不带技能的 Sonnet 5 为 80.6\%），并产生局限于正确文件的更小补丁，便于评审。它让能力较强的模型结果可重复（Sonnet 5 在每次试验中都解出全部实例），但对较弱模型不然——后者仍有 4 个实例只在部分试验中解出——因此无人值守使用需要重试或评审。由于技能的 token 在每次运行都要付出，最好把它用于智能体本来会搜索或重试的任务：在我们初步的漏洞修复研究（附录~\ref{app:cyber}）中，单函数任务没有可搜索的内容，技能使较强模型的每次试验成本升高约 16\%。"""))

RANGES.append((581, 581, r"""\paragraph{技能作者。} 技能对某一类反复出现的缺陷有效，前提是作者能写出其位置与修复模式；写成通用形式时，它在我们的预实验中没有任何可测量的收益。流程最值得用心，因为它把已定位的缺陷转化为一次修改，最好写成有序序列：检查什么、哪里错了、改什么、如何确认。验证在其检查可运行之处每字符价值最高，删除它时较弱模型最常卡住；但在检查不可运行处它毫无价值，因此只应列出智能体能在其环境中执行的检查。恢复建议能减少较弱模型的卡住运行，其措辞应促使智能体决定去修改，而非诊断错误——我们数据中的卡住运行是从未修改的运行，而不是陷入错误循环的运行；对很少失败的模型可以省略。示例每 token 贡献最小，且由于各组件重叠，紧凑技能就足够；先精简示例可以降低每次阅读技能都要付出的成本。位置应在每个组件中都写明，使任何一个组件都不是它唯一的载体。技能披露多少修复内容是一项设计选择，在适用广度与有效性之间权衡。来自第三方的技能在使用前应经审查，因为技能文件是已被记录的提示注入载体~\cite{schmotz2025injection,liu2026skillsinwild}。"""))


RANGES.append((583, 583, r"""\paragraph{配置智能体的团队。} 技能规定的每条命令都必须在智能体环境中可运行，解释器名称与测试布局一致，因为不可运行的检查会消耗步数预算；失败的检查输出应返回给智能体，因为恢复建议与验证都作用于它；工具限制应在日志中核实——我们的运行中有 4 次使用了允许列表之外的工具。步数预算应超过运行仍能到达首次修改的最晚步数。自行结束的运行是可靠的成 功信号（814 次中 812 次通过），而被预算截断的运行值得复核。"""))

RANGES.append((586, 586, r"""\subsection{对技能评测的启示}"""))

RANGES.append((588, 588, r"""就技能评测而言，其含义是：仅凭通过率不足以衡量。接近天花板时它无法区分组件，而且它把技能内容与环境是否允许其指令被执行混为一谈。技能应在重复运行、其轨迹以及大量任务上评测，因为每条件三次而非六次试验就能使某条件变动最多 16.7 个百分点。任何关于某技能或某节有帮助的论断，都应伴随轨迹报告以及在目标环境中对每条规定命令的验证。"""))

# ---- 6 效度威胁 / 7 未来工作 / 8 结论 ----
RANGES.append((591, 591, r"""\section{效度威胁}"""))

RANGES.append((594, 594, r"""\paragraph{构念效度。} 参考修复所改的文件充当正确定位的代理，尽管有 23 次通过的 Haiku 4.5 运行从未修改它。token 计数不含提示缓存流量，只支持相对比较。多数 SWE-bench Lite 技能写出了修复（第~\ref{sec:rq1} 节），这是一种解答泄漏，类似于 SWE-Bench+~\cite{aleithan2024swebenchplus} 在 issue 文本中发现的情形。"""))

RANGES.append((596, 596, r"""\paragraph{内部效度。} 技能、工具框架与分析均由同一团队撰写，v1.0 QuixBugs 技能中的位置混淆说明撰写选择如何伪装成组件效应。QuixBugs 沙箱缺少可见测试与 \texttt{python} 可执行文件，432 次 Sonnet 5 QuixBugs 运行中有 4 次调用了允许列表之外的一个连接器工具。所有条件都在同一环境中运行，因此这两个缺陷都不偏向某一条件，但前者造成了 QuixBugs 的空结果。"""))

RANGES.append((598, 598, r"""\paragraph{结论效度。} 每数据集 12 个任务，统计功效受任务数而非试验数限制；RQ1 的运行级检验适用于这些实例而非整个 SWE-bench；分节排序依赖于一项在查看数据之后才选定的轨迹指标，因为只有它在每个单元中都有变异。"""))

RANGES.append((600, 600, r"""\paragraph{外部效度。} 同一家族的两个模型在同一工具框架中评测，代码库为三个库的 Python 仓库，另有专门构建的包。技能由团队在了解每个缺陷的前提下撰写，与实践中多数技能不同。"""))

RANGES.append((602, 602, r"""这些威胁都没有推翻任何发现，但各自限制了其适用范围。"""))

RANGES.append((605, 605, r"""\section{未来工作}"""))

RANGES.append((608, 608, r"""就所研究的任务而言，整体技能与机制方面的发现是稳健的，而组件方面的发现依赖于每数据集 12 个任务以及一项在查看数据后选定的轨迹指标。我们看 到六个方向。"""))

RANGES.append((611, 616, r"""    \item \textbf{披露修复内容 versus 传授方法。} 一个 \cond{location\_only} 条件以及 SWE-bench Lite 技能的仅提示版本，可以把 58 个百分点的效应分解为定位、披露的解答与方法三部分，并检验在不了解具体缺陷的情况下撰写的技能（如真实技能那样）在更难任务上是否仍有效。
    \item \textbf{增加任务而非增加试验。} 要在通过率上分辨各节效应，\cond{procedure} 约需 37 个实例，\cond{validation} 或 \cond{recovery\_advice} 约需 95 个，且 Sonnet 5 需要更难的实例。修正 QuixBugs 沙箱（提供 \texttt{python} 与可见测试）将允许对检查步骤做公平检验。
    \item \textbf{验证性复现。} 一项以首次修改目标文件为主要指标的预注册研究，可把 \cond{procedure} 的排序从探索性发现变为验证性发现。由于各节重叠，留一消融会低估各自的贡献；单节条件与长度匹配的安慰剂条件（网络安全生成器已支持）可以度量各自单独能达到的效果。
    \item \textbf{泛化与成本。} 在其他工具框架与模型家族上复制该设计，可确定这些发现是技能的属性还是 Claude Code 的属性。把初步漏洞修复研究（附录~\ref{app:cyber}）扩展到仓库级安全任务，加入 \cond{location\_only} 条件以及不含测试源码的重试反馈，可检验这些发现是否超出软件工程。计入提示缓存流量的 token 核算可使成本以货币形式报告。
    \item \textbf{实践者撰写的技能。} 把该设计应用于取自公开市场的技能（\citet{ling2026agentskills} 记录了其长度与冗余），可检验组件排序对智能体实际收到的那些通用、常常重叠的技能是否成立，以及把这类技能裁剪到只剩流程能否以更低成本保留其效果。
    \item \textbf{失败分析与安全。} 区分 SkillsBench~\cite{li2026skillsbench} 的三种意图级失败模式需要人工标注或经校验的模型判别器。鉴于共享技能已被记录的安全风险~\cite{schmotz2025injection,liu2026skillsinwild}，进一步的扩展是考察哪些小节同时带来风险与收益。"""))

RANGES.append((619, 619, r"""前三个扩展都可以用现有流水线完成：SWE-bench Lite 有 300 个实例，漏洞修复研究的生成器已能产生 \cond{location\_only}、单节与安慰剂条件，GitHub Actions 矩阵随实例数扩展。主要挑战是成本，以及在其他工具框架中复现同样的工具限制。因此，我们认为在约 40 个 SWE-bench Lite 实例上进行预注册复现、加入 \cond{location\_only} 与仅提示条件、并以首次修改目标文件为主要指标，是最有前景的下一步。"""))

RANGES.append((622, 622, r"""\section{结论}"""))

RANGES.append((625, 625, r"""我们提出了一种智能体技能的受控留一消融：每种条件都由同一份标准技能机械派生，在两套仓库级任务集与两个模型上评测了 1,728 次完整记录的运行。在真实 GitHub issue 上，任务专用技能把 Claude Haiku 4.5 的解决率从 30.6\% 提升到 88.9\%，把 Claude Sonnet 5 从 80.6\% 提升到 100\%，主要通过把智能体引导到需要修改的文件；在 issue 已点名位置的专门构建仓库上则没有可测量的影响。各节在通过率上的差异太小，以 12 个任务无法分辨，但首次修改目标文件的步数对分节给出一致排序：流程是最有影响的一节，因为它把已定位的缺陷转化为修复；恢复建议帮助较弱模型下定决心去修改；验证只在其检查可运行处有帮助；示例每 token 贡献最小。因此，当技能提供智能体所缺的信息、把该信息组织成计划，并规定智能体环境可执行的动作时，它才有效。相应地，技能评测应报告重复运行、轨迹与大量任务上的结果，而不只是通过率。"""))

RANGES.append((634, 634, r"""\section{示例技能}"""))

RANGES.append((637, 637, r"""图~\ref{fig:skill} 复现了本研究所用的一份任务专用技能。"""))

RANGES.append((707, 707, r"""\caption{SWE-bench Lite 实例 \texttt{psf\_\_requests-2317} 的任务专用技能，逐字复现。\texttt{generate\_variants.py} 解析的四节为 \texttt{Procedure}、\texttt{Examples}、\texttt{Validation} 与 \texttt{Recovery Advice}；每个 \cond{minus\_*} 条件删除其中一节，\cond{no\_skill} 删除整个文件。修复位置在各节中重复出现：\texttt{sessions.py} 在 \texttt{Procedure}、\texttt{Examples} 与 \texttt{Recovery Advice} 中被点名，\texttt{method} 的转换调用点则在 \texttt{Validation} 中。}"""))

RANGES.append((709, 709, r"""\Description{一份技能文件的全文，含 YAML 元信息（name、description、domain、version），后接四个 Markdown 小节：Procedure、Examples、Validation 与 Recovery Advice。}"""))


RANGES.append((712, 712, r"""\section{漏洞修复中的初步结果}"""))

RANGES.append((715, 715, r"""本附录报告该设计向第二个领域的初步扩展。这项研究不如软件工程实验成熟：任务更简单，工具框架不记录轨迹，项目过程中还重新设计过一次。因此其结果不用于回答研究问题，仅作为主要发现能否延伸到软件工程之外的第一项提示。"""))

RANGES.append((717, 717, r"""\paragraph{设计。} 该研究用更简单的工具框架遵循同样的消融。21 个任务各提供一个有漏洞的 Python 函数、一份参考修复，以及一个测试文件，其测试按类型标注：攻击测试、功能测试、docstring 蕴含的边界情形，以及任务从未说明的边界情形。漏洞类别从 SQL 注入、跨站脚本与不安全反序列化，到服务器端请求伪造、正则表达式拒绝服务、归档解压中的路径穿越与失效的授权。每个任务由一个基于攻击的判定器评分~\cite{zhou2024vulnrepair}：修复后的函数必须在合法输入上保持原有行为，且一个具体的漏洞利用不再成功。"""))

RANGES.append((719, 719, r"""每次尝试是对 Claude Code 的一次请求，要求给出完整的修正后文件，不使用工具；一次试验最多允许三次尝试，重试时会收到失败的测试输出。主要指标是严格评分下的首次尝试成功率——一次失败的尝试只有在所有失败测试都检验未说明的边界情形时才计为通过；三次尝试内的最终通过与通过所需尝试次数是次要指标。21 份技能中有 6 份在独立评审后作了修改，因此结果同时报告全部任务与 15 份未改动技能上的结果；评审把 21 份技能中的 18 份评为具体配方而非提示。最终运行包含六种条件与两个模型的六次试验，共 1,512 次试验；早期通过 API 进行的运行已归档，绝不与其合并，因为系统提示与输出上限不同。"""))

RANGES.append((721, 721, r"""\paragraph{初版设计。} 初版设计（一份通用技能、5 个任务、5 种条件）未检出组件效应：Qwen2.5-Coder 3B 在每个条件下都未通过那个唯一可区分的任务，Sonnet 5 首次尝试即通过全部 75 次试验，而 \cond{full} 消耗的 token 是 \cond{no\_skill} 的 2.5--3 倍；使用通用技能的阶段运行（17 个任务、675 次试验）同样没有首次尝试增益。研究因此重新设计，以镜像软件工程的设计。"""))

RANGES.append((723, 723, r"""\paragraph{结果。} 在严格评分下的首次尝试成功率上，完整技能使 Haiku 4.5 比 \cond{no\_skill} 提高 0.317（95\% 置信区间 0.159--0.492，$p = 0.001$；在 15 份评审后从未修改的技能上为 0.311），在原始评分下改善 10 个任务、无一致差；而 Sonnet 5 在无技能时已达 0.810，增益为 0.119（置信区间 $-0.016$ 到 $0.270$，$p = 0.126$）。三次尝试内两个模型几乎总能成功（带技能时为 0.984 与 1.000），因此技能主要节省的是重试（Haiku 4.5 每次试验少 0.45 次尝试）。最大增益出现在 Haiku 4.5 无技能时首次尝试从未解出的任务上（例如 \texttt{mid\_cors\_origin} 与 \texttt{mid\_csv\_formula\_export}，从六次试验全败变为全胜），这与 SWE-bench Lite 上集中于困难实例的现象相似；有一个任务 \texttt{mid\_open\_redirect} 对 Sonnet 5 朝相反方向变化，作为探索性个例处理。没有任何删除可与 \cond{full} 区分，尽管删除 \cond{procedure} 对两个模型都造成最大下降，与主研究一致。"""))

RANGES.append((725, 725, r"""成本剖面与 SWE-bench Lite 不同：技能没有可供削减的探索，因此它使首次提示大致翻倍；对 Haiku 4.5，避免的重试抵消了这一开销（每次试验的总 token 大致相当），但对 Sonnet 5 不然——带技能时其每次试验成本约高 16\%。"""))

# ---- 补译：小节标题与图内文字 ----
RANGES.append((279, 279, r"""\\subsection{智能体工具框架与试验}"""))
RANGES.append((283, 283, r"""\\subsection{评测基础设施}"""))
RANGES.append((287, 287, r"""\\subsection{指标与统计分析}"""))
RANGES.append((348, 348, r"""  ylabel={解决率（官方工具框架）}, ylabel style={font=\\footnotesize},"""))
RANGES.append((350, 350, r"""  xticklabels={完整, $-$示例, $-$流程, $-$恢复, $-$验证, 无技能},"""))
RANGES.append((421, 421, r"""  symbolic y coords={ex,val,rec,proc}, ytick=data, yticklabels={去掉示例, 去掉验证, 去掉恢复建议, 去掉流程},"""))
RANGES.append((446, 446, r"""\\node[font=\\footnotesize, anchor=north] at ($(swe.outer south)!0.5!(qb.outer south)$) {相对完整技能，首次修改目标文件更晚（占步数预算的百分比）};"""))
RANGES.append((510, 510, r"""  xticklabels={难（6 个实例）, 中（5）, 易（1）},"""))
RANGES.append((508, 508, r"""  ylabel={完整技能相对无技能的提升（百分点）}, ylabel style={font=\\footnotesize},"""))


# ---- 参考文献标题中文化（acmart 默认 REFERENCES）----
RANGES.append((74, 74, r"""\\AtBeginDocument{\\renewcommand{\\refname}{参考文献}\\renewcommand{\\abstractname}{摘要}\\renewcommand{\\figurename}{图}\\renewcommand{\\tablename}{表}}
\\begin{document}"""))


RANGES.append((727, 727, r"""\paragraph{局限。} 每个任务都是一个自包含的函数，不存在定位问题；工具框架每次尝试请求一个重写后的函数，因此没有轨迹指标；21 份技能中有 18 份写出修复。未运行 \cond{location\_only} 条件，且重试提示会引用失败的测试，因此最终通过率不予解读。较弱模型的整体技能增益及其集中于最难任务的现象与软件工程发现一致，但要对该领域下结论，还需要仓库级版本的研究。"""))

# ---- 行内修正（全角引号等）----
SUBS = [
    ('"检查—修改"', '“检查—修改”'),
    ('"定位—修复—验证"', '“定位—修复—验证”'),
    ('"技能对 \\cond{no\\_skill}"', '“技能对 \\cond{no\\_skill}”'),
    ('"找到目标文件"', '“找到目标文件”'),
    ('"对其采取行动"', '“对其采取行动”'),
    ('"检查什么、哪里不正确、要改什么"', '“检查什么、哪里不正确、要改什么”'),
    ('最难的任 务', '最难的任务'),
    ('成 功信号', '成功信号'),
    ('我们看 到', '我们看到'),
]

