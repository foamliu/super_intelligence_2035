# -*- coding: utf-8 -*-
"""2010.03768 (ALFWorld) 中译：行号 -> 中文内容（行号对应 tex_src/main.tex，1-based）。"""

RANGES = []

# ---- 导言区：中文适配（唯一允许的新增）----
RANGES.append((39, 39, r"""\usepackage{hyperref}
% ---------------- 中文适配（唯一允许的新增）----------------
\usepackage{xeCJK}
\setCJKmainfont{Noto Serif CJK SC}[BoldFont=Noto Sans CJK SC]
\setCJKsansfont{Noto Sans CJK SC}
\setCJKmonofont{Noto Sans Mono CJK SC}
\xeCJKsetup{CJKecglue={\hskip 0.08em plus 0.04em minus 0.02em}}
\setlength{\parindent}{2em}
\setlength{\parskip}{0pt}
\AtBeginDocument{\renewcommand{\abstractname}{摘要}}
\renewcommand{\refname}{参考文献}
% ----------------------------------------------------------"""))

# ---- 标题 ----
RANGES.append((179, 180, r"""\title{\env：对齐文本与具身环境\\ 以支持交互式学习
}"""))

# ---- 兼容补丁（fdsymbol 与 fontspec 的 \mathdollar 冲突）+ 正文开始 ----
RANGES.append((196, 196, r"""\makeatletter\let\mathdollar\relax\makeatother
\begin{document}"""))

# ---- 摘要 ----
RANGES.append((203, 206, r"""给定一个简单的请求，比如\textit{把洗过的苹果放进厨房冰箱}，人类可以在纯抽象层面推理：想象动作序列并评估其成功可能性、典型性与效率，而无需动一根手指。一旦我们看见实际的厨房，就能更新抽象计划以适配场景。
具身智能体也需要同样的能力，但现有工作尚未提供同时支持抽象推理与具体执行的基础设施。为弥补这一不足，我们引入 \env{}：一个模拟器，使智能体能够在 \tw~\citep{cote18textworld} 中学习抽象的、基于文本的策略，然后在丰富的视觉环境中执行来自 ALFRED 基准~\citep{ALFRED20} 的目标。
\env{} 促成了一个新的 \model 智能体：它在 \tw 中习得的抽象知识直接对应具体、视觉接地的动作。我们进一步通过实验表明，这比仅在视觉接地的环境中训练带来了更好的智能体泛化能力。
\model 简单而模块化的设计对问题做了分解，使研究者能够专注于改进流水线每一部分的模型（语言理解、规划、导航与视觉场景理解）。"""))

# ---- 图 1 题注 ----
RANGES.append((220, 221, r"""\caption{\env：交互式对齐的文本与具身世界。
左侧为高层文本动作、右侧为低层物理动作的示例。}"""))

# ---- 1 引言 ----
RANGES.append((213, 213, r"""\section{引言}"""))
RANGES.append((226, 231, r"""设想帮一位朋友在一栋陌生的房子里准备晚餐：
当朋友请你为一道开胃菜清洗并切片一个苹果时，你会如何着手？
直觉上，人们可以先做抽象推理：(1) 找到苹果 (2) 在水槽中洗苹果 (3) 把干净的苹果放到砧板上 (4) 找到一把刀 (5) 用刀切苹果 (6) 把苹果片放进碗里。
即便在陌生环境中，抽象推理也能借助语义先验帮助完成目标。
例如\textit{物体的位置}——苹果通常在厨房里，与清洗和切片的器具放在一起；\textit{物体的可供性}——水槽适合洗苹果而冰箱不适合；\textit{前置条件}——最好先洗苹果再切片，而不是相反。
我们假设：学习使用抽象语言（不受物理世界细节约束）来求解任务，能让智能体借助由抽象与交互暴露出来的语义先验，在新环境中完成具身任务。"""))

RANGES.append((237, 243, r"""为检验这一假设，我们构建了全新的 \env 框架——首个将文本描述与命令同物理具身机器人仿真对齐的交互式并行环境。
我们在两项先前工作之上构建 \env：\tw~\citep{cote18textworld}——交互式文本游戏引擎，以及 \alfred~\citep{ALFRED20}——面向具身环境中视觉-语言指令跟随的大规模数据集。
\env 为同一底层世界提供两种视图与两种交互模式：
\tw 是抽象的、基于文本的环境，生成世界的文本观测并响应高层文本动作；
\alfred 是具身模拟器，
以高维图像渲染世界，并像机器人那样响应低层物理动作（\figref{fig:teaser}）。"""))

RANGES.append((245, 251, r"""机器人控制等领域使用
MuJoCo~\citep{todorov2012mujoco} 之类的仿真器
通过交互提供无限数据，
但
——除非全天候雇佣真人——
一直没有类似的机制
为具身智能体提供语言反馈与标注。
\tw{} 通过智能体探索期间提供程序化且对齐的语言信号弥补了这一差距。
据我们所知，这促成了首项工作：具身智能体直接通过交互学习用语言表达的复杂多步策略的含义。"""))

RANGES.append((255, 259, r"""依托 \env 框架，我们提出 \model（\textbf{B}uilding \textbf{U}nderstanding in \textbf{T}extworld via \textbf{L}anguage for \textbf{E}mbodied \textbf{R}easoning，借助语言在文本世界中建立理解以支持具身推理），它先在 \tw 中通过模仿学习（IL）学习执行抽象任务，再把学到的策略迁移到 \alfred 的具身任务。
在具身世界中运行时，\model 利用从 \tw 获得的抽象理解生成基于文本的动作；这些动作作为高层子目标，帮助低层控制器生成物理动作。
总体而言，我们发现 \model 能以零样本方式从 \tw 泛化到未见的具身任务与场景。
结果表明，先在抽象文本环境中训练不仅快 $7\times$，而且比在具身世界中从零训练表现更好。
这些结果支持如下假设：求解抽象语言任务有助于建立先验，使智能体能够泛化到不熟悉的具身环境。"""))

RANGES.append((262, 269, r"""我们的贡献如下：\\[-15pt]
\begin{enumerate}[leftmargin=*,itemsep=0em]
\item[\S~\ref{section:background}] \textbf{\env 环境：}首个并行的交互式文本与具身环境。
\item[\S~\ref{section:method}] \textbf{\model 架构：}一个用语言学习高层策略的智能体，其策略可迁移到低层具身执行，且其模块化组件可以独立升级。
\item[\S~\ref{section:experiments}] \textbf{泛化性：}我们通过实验证明，在抽象文本域中训练的 \model 在未见具身设定上的泛化优于从示范语料训练、或在具身世界中从零训练的智能体。
\end{enumerate}"""))

# ---- 2 对齐 ALFRED 与 TextWorld ----
RANGES.append((281, 281, r"""\section{对齐 \alfred 与 \tw}"""))
RANGES.append((289, 289, r"""        任务类型 & \hspace{-5pt}\# \ct\train & \hspace{-6pt}\# \cs\seen & \hspace{-5pt}\# \cu\unseen\hspace{-7pt} \\"""))
RANGES.append((291, 297, r"""        拾取并放置           & \ct790  & \cs35  & \cu24\\
        在光照下查看        & \ct308  & \cs13  & \cu18 \\
        清洁并放置          & \ct650  & \cs27  & \cu31 \\
        加热并放置          & \ct459  & \cs16  & \cu23 \\
        冷却并放置          & \ct533  & \cs25  & \cu21 \\
        拾取两件并放置      & \ct813  & \cs24  & \cu17 \\
        全部                     & \ct3,553 & \cs140 & \cu134 \\"""))
RANGES.append((299, 299, r"""    \caption{六种 \alfred 任务类型及其留出的已见与未见评测集。}"""))

RANGES.append((302, 307, r"""\textbf{\alfred 数据集} \citep{ALFRED20} 建立在 \thor 仿真器~\citep{kolve2017ai2} 之上，是一个学习使用自然语言指令与第一人称视觉观测完成具身家务任务的基准。
如图~\ref{fig:teaser}（右）所示，\alfred 任务在高度保真的仿真环境中对智能体提出具有挑战性的交互与导航问题。
任务带有描述目标的目标描述标注（例如 \goaltext{把平底锅放到餐桌上}）。
我们同时考虑基于模板的目标与人工标注的目标；目标规范的更多细节见附录~\ref{appendix:goal_descs}。
智能体通过高维像素图像观察世界，并用低层动作原语交互：
\lowlevelnav{MoveAhead}、\lowlevelnav{RotateLeft/Right}、\lowlevelnav{LookUp/Down}、\lowlevelnav{Pickup}、\lowlevelnav{Put}、\lowlevelnav{Open}、\lowlevelnav{Close} 与 \lowlevelnav{ToggleOn/Off}。"""))

RANGES.append((309, 310, r"""\alfred 数据集还包含诸如“转身走到微波炉旁”这样的众包语言指令，以逐步方式说明\textit{如何}完成目标。
我们与 \alfred 挑战赛不同：省略这些逐步指令，专注于仅使用指明\textit{需要达成什么}的目标描述这一更难的问题。"""))

RANGES.append((312, 316, r"""我们对齐后的 \env 框架采用六种不同难度级别的 \alfred~\prep{task-types}（表~\ref{tab:stats}）。
任务首先涉及\textit{寻找特定物体}，这通常要求智能体打开并搜索
抽屉或柜子之类的容器。
随后，除“拾取并放置”外的所有任务都需要与物体进行某种交互，例如加热（把物体放入微波炉并启动）或清洁（在水槽中清洗物体）。
为完成任务，物体必须被放到指定位置。"""))

RANGES.append((319, 327, r"""在每个任务类别内部存在显著变化：
具身环境包含 120 个\room{房间}（30 厨房、30 卧室、30 浴室、30 客厅），每个房间动态地填充一组可移动的\obj{物体}（例如苹果、马克杯）与静态的\recep{容器}（例如微波炉、冰箱）。
对每种任务类型，我们构造一个更大的 \train 集，以及 \seen 与 \unseen 验证评测集：\\
\textbf{(1):} \seen 由已知任务实例 \{\prep{task-type}, \obj{object}, \recep{receptacle}, \room{room}\} 组成，其中的 \room{房间}在训练中见过，但\obj{物体}的位置、数量与视觉外观有不同的实例化（例如货架上两支蓝色铅笔，而非训练时抽屉里的三支红色铅笔）。\\
\textbf{(2):} \unseen 由新的任务实例组成，可能包含已知的 \obj{object}-\recep{receptacle} 对，但总是在训练任务中未见的\room{房间}中，且\recep{容器}与场景布局不同。

\seen 集用于衡量分布内泛化，\unseen 集衡量分布外泛化。
\alfred 中的场景在视觉上高度多样，因此即便同一任务实例也可能对应差异很大的任务，例如不同颜色的苹果、不同形状的雕像或有不同纹理的柜子。
因此，诸如第~\ref{sec:unimodal_baselines} 节中的单模态基线这类纯视觉智能体，往往难以泛化到未见的场景与物体。"""))

RANGES.append((330, 335, r"""\textbf{\tw 框架}~\citep{cote18textworld} 程序化地生成文本环境，用于训练与评测基于语言的智能体。
为扩展 \tw 以给每个 \alfred 场景创建基于文本的对应物，我们采用一个表示仿真世界状态的公共隐式结构。
\env 使用 PDDL——规划域定义语言~\citep{mcdermott1998pddl} 描述每个 \alfred 场景，并用 \tw~引擎构造等价的文本游戏。
每个游戏的动力学由 PDDL 域定义（更多细节见附录~\ref{appendix:tw_engine}）。
图~\ref{fig:teaser} 所示的文本观测由模板生成，模板采样自为 \alfred 环境设计的上下文敏感文法。
在交互方面，\tw 环境使用以下高层动作："""))

RANGES.append((352, 357, r"""其中 \obj{\{obj\}} 与 \recep{\{recep\}} 分别对应物体与容器。
注意 \cmd{heat}、\cmd{cool}、\cmd{clean} 与 \cmd{goto} 是高层动作，对应若干低层具身动作。

\textbf{\env} 总之是一个跨模态框架，具备多样的具身任务及对应的文本对偶任务。
由于两个组件都完全可交互，智能体可以在语言世界或具身世界中训练，并在任一模态的留出测试任务上评测。
我们认为跨模态间物体与交互的等价性使 \env 成为研究语言接地与跨模态学习的理想框架。"""))

# ---- 图 2 题注 ----
RANGES.append((373, 373, r"""    \caption{\textbf{\model 智能体}由三个模块化组件构成。1) \brain：用 \tw 引擎（黄色虚线框所示）预训练的文本智能体，该引擎模拟具身世界的抽象文本等价物。随后应用于具身任务时，它生成指导控制器的高层动作。2) \vision：状态估计器，在每个时间步用预训练的 \mrcnn 检测器把具身世界的视觉帧 $v_{t}$ 翻译为文本观测 $o_{t}$。生成的观测 $o_{t}$、初始观测 $o_{0}$ 与任务目标 $g$ 被文本智能体用于预测下一个高层动作 $a_{t}$。3) \body：控制器，把高层文本动作 $a_{t}$ 翻译为一个或多个低层具身动作序列。}"""))

# ---- 3 介绍 BUTLER ----
RANGES.append((377, 377, r"""\section{介绍 \model：一个具身多任务智能体}"""))
RANGES.append((384, 386, r"""我们研究在泛化到具身设定\textit{之前}，先在抽象语言模态中学习。
\model 智能体使用三个组件跨越语言与具身模态：\brain——抽象文本智能体，\vision——语言状态估计器，以及 \body——低层控制器。
\model 的概览见图~\ref{fig:full_pipeline}，下面分别描述各组件。"""))

RANGES.append((388, 388, r"""\subsection{\brain（文本智能体）$: o_0, o_t, g \rightarrow a_t$}"""))
RANGES.append((395, 395, r"""\caption{\brain：文本智能体接收初始/当前观测 $o_0$/$o_t$ 与目标 $g$，逐词元生成文本动作 $a_{t}$。}"""))
RANGES.append((398, 410, r"""\brain 是一种新的基于文本的游戏智能体，它像面向对话~\citep{sharma2017relevance}与摘要~\citep{gehrmann2018bottom}的自然语言生成（NLG）方法那样，逐词元生成高层文本动作。
智能体的架构概览见图~\ref{fig:daseq}。
在游戏步 $t$，编码器接收初始文本观测 $o_0$、当前观测 $o_t$ 与目标描述 $g$ 作为输入，生成当前可观测游戏状态的上下文感知表示。
观测 $o_0$ 明确列出场景中所有可导航容器，目标 $g$ 采样自一组语言模板（见附录~\ref{appendix:goal_descs}）。
由于游戏是部分可观测的，智能体只能获得描述其上一动作效果与当前位置的观测。
因此，我们引入两种记忆机制为智能体注入历史：
(1) 循环聚合器，改编自 \cite{yuan2018counting}，把编码状态与上一游戏步的循环状态 $h_{t-1}$ 结合；
(2) 观测队列，输入最近 $k$ 条不重复的文本观测。
解码器逐词元生成动作句子 $a_t$ 与游戏交互。
编码器与解码器
基于带指针 softmax 机制的 Transformer Seq2Seq 模型~\citep{gulcehre2016pointing}。
我们利用预训练的 BERT 嵌入~\citep{sanh2019distilbert}，并将输出嵌入与输入嵌入绑定~\citep{press2016using}。
该智能体在模仿学习设置下使用 DAgger~\citep{ross2011reduction} 与专家示范进行训练。完整细节见附录~\ref{appendix:daseq}。"""))

RANGES.append((413, 417, r"""求解任务时，智能体可能因各种失败（例如动作语法不正确、物体名错误）而卡在某些状态。
失败动作的观测不包含任何有用反馈，因此完全确定性的执行器往往会反复产生同一个错误动作。
为解决这一问题，在 \tw 与 \alfred 的评测中，\brain 在动作失败时使用束搜索（Beam Search）~\citep{reddy1977speech} 生成备选动作句子。
否则为了提高效率，它贪心地选取最优词序列。注意束搜索并非像先前工作~\citep{wang2019reinforced} 那样用于优化具身交互，
而只是在失败期间改进生成的动作句子。"""))

# ---- 3.2 Vision ----
RANGES.append((424, 424, r"""\subsection{\vision（状态估计器）$: v_t \rightarrow o_t$}"""))
RANGES.append((426, 433, r"""测试时，具身世界中的智能体必须完全依赖视觉输入运行。
为此，\vision 的语言状态估计器充当描述生成模块，把视觉观测 $v_{t}$ 翻译为文本描述 $o_{t}$。
具体而言，我们使用预训练的 \mrcnn 检测器~\citep{he2017mask} 识别视觉帧中的物体。该检测器在监督设置下用来自 \alfred~训练场景的随机帧另行训练（见附录~\ref{appendix:maskrcnn}）。对每个帧 $v_{t}$，检测器生成 $N$ 个检测 $\{(c_{1}, m_{1}), (c_{2}, m_{2}), \dots, (c_{N}, m_{N})\}$，其中 $c_{n}$ 是预测的物体类别，$m_{n}$ 是逐像素物体掩码。
这些检测用模板格式化为一个句子，例如~\texttt{On table 1, you see a mug 1, a tomato 1, and a tomato 2}。
为处理物体的多个实例，每个物体关联一个类别 $c_{n}$ 与一个编号 ID，例如~\texttt{tomato 1}。
命令 \cmd{goto}、\cmd{open} 与 \cmd{examine} 生成检测列表，而所有其他命令在动作成功时生成肯定响应，例如~$a_{t}$: \cmd{put} \obj{mug 1} \prep{on} \recep{desk 2} $\rightarrow$ $o_{t+1}$: \texttt{You put mug 1 on desk 2}，否则产生 \texttt{Nothing happens} 表示失败或状态未变。
完整模板列表见附录~\ref{app:obs_templates}。
虽然本文呈现的是基于模板描述的初步结果，未来工作可以用预训练图像描述模型~\citep{johnson2016densecap}、视频动作描述框架~\citep{sun2019videobert} 或场景图解析器~\citep{tang2020unbiased} 生成更具描述性的观测。"""))

# ---- 3.3 Body ----
RANGES.append((435, 435, r"""\subsection{\body（控制器）$: v_t, a_t \rightarrow \{\hat{a}_1, \hat{a}_2, \dots, \hat{a}_L \}$}"""))
RANGES.append((437, 440, r"""控制器把高层文本动作 $a_{t}$ 翻译为可在具身环境中执行的 $L$ 个低层物理动作序列 $\{\hat{a}_1, \hat{a}_2, \dots, \hat{a}_L \}$。控制器处理两类命令：操作与导航。
对于操作动作，我们使用 \alfred~API 与模拟器交互，提供 API 动作以及基于状态估计阶段产生的 \mrcnn 检测 $m_{n}$ 的逐像素掩码。
对于导航命令，每个回合初始化时都带有一张预构建的场景网格地图，其中每个容器实例关联一个容器
类别以及一个交互视点 $(x, y, \theta, \phi)$，其中 $x$ 与 $y$ 表示二维位置，$\theta$ 与 $\phi$ 表示智能体的偏航旋转与相机俯仰。\cmd{goto} 命令调用 A* 规划器寻找两个视点之间的最短路径。规划器输出以运动原语表示的 $L$ 个位移序列：\lowlevelnav{MoveAhead}、\lowlevelnav{RotateRight}、\lowlevelnav{RotateLeft}、\lowlevelnav{LookUp} 与 \lowlevelnav{LookDown}，并通过 \alfred API 以开环方式执行。注意给定预构建的容器位置网格地图是一个很强的先验假设，但未来工作可以引入视觉-语言导航文献中的现有模型~\citep{anderson2018vision, wang2019reinforced} 实现无地图导航。"""))

# ---- 4 Experiments ----
RANGES.append((442, 442, r"""\section{实验} \label{sec:results}"""))
RANGES.append((448, 448, r"""我们设计实验回答以下问题：(1) \textit{交互式}语言环境相比静态语料有多重要？(2) 在 TextWorld 中学到的策略能迁移到具身环境吗？(3) 策略能泛化到人工标注的目标吗？(4) 在抽象文本环境中预训练能否使具身世界中的泛化更好？"""))
RANGES.append((452, 452, r"""\subsection{交互式语言的重要性} \label{sec:res_transfer}"""))
RANGES.append((454, 459, r"""第一个问题针对我们的核心假设：在交互式 \tw 环境中训练智能体比用静态语言语料训练智能体能带来更好的泛化。
为检验这一假设，我们使用 \dagg \citep{ross2011reduction} 在 \tw 中训练 \brain 智能体，并与 \CEmbSeqtoseq 比较——后者是用同等规模专家示范语料做行为克隆训练的同构智能体。
示范来自相同的专家策略，我们控制回合数以保证公平比较。
\tabref{tab:zeroshot} 给出在 \tw 中训练、随后以零样本方式在具身环境中评测的智能体结果。智能体既在单个任务上独立训练，也在全部六种任务类型上联合训练。
对每个任务类别，我们选取在 \tw 中评测表现最好的智能体（来自 8 个随机种子）；对 \seen 与 \unseen 划分分别进行。
这些最佳智能体随后在留出的 \seen 与 \unseen 具身 \alfred 任务上评测。对于具身评测，我们还报告目标条件成功率——\alfred~\citep{ALFRED20} 提出的衡量部分目标完成度的指标。"""))
RANGES.append((461, 464, r"""比较 \CEmbMCNNAStar 与 \CEmbSeqtoseq，我们看到在所有已见任务类型与七种未见任务类型中的五种上都取得了提升，支持了交互式 \tw 训练是泛化到未见具身任务的关键组件的假设。
交互式语言不仅让智能体探索并理解成功动作模式，还能从错误中恢复。
通过试错，\model 智能体学到任务引导的启发式规则，例如搜索厨房所有抽屉以寻找刀。
如表~\ref{tab:zeroshot} 所示，这些启发式随后更有能力泛化到具身世界。\tw 训练与泛化性能的更多细节见第~\ref{appendix:tw_pretraining} 节。"""))

# ---- Table 2 caption ----
RANGES.append((481, 482, r"""    \caption{\textbf{零样本域迁移}。
    \textit{左}：仅在 \tw 中评测的最佳 \brain 智能体成功率百分比。\textit{中左}：零样本迁移到具身环境后的成功率百分比。\textit{中右}：配预言机状态估计器与控制器的 \model 成功率，作为上界。\textit{右}：配人工标注目标描述的 \model 成功率，这是额外的泛化难度来源。所有成功率在三次评测运行上平均。目标条件成功率~\citep{ALFRED20} 在括号中给出。\CEmbSeqtoseq 基线用标准监督学习从预录专家示范在 \tw 中训练。\CEmbMCNNAStar 是使用 \mrcnn 检测器与 A* 导航器的主模型。\CEmbOracle 使用带真值物体检测的预言机状态估计器与在位置间直接传送的预言机控制器。}"""))

# ---- 4.2 Transferring ----
RANGES.append((488, 488, r"""\subsection{迁移到具身任务}"""))
RANGES.append((490, 491, r"""由于 \tw 是具身世界的抽象，跨模态迁移需要克服真实世界存在而 \tw 中不存在的\textit{域差距}。
例如，物体与容器的物理尺寸必须被尊重——\tw 允许把某些物体放进任何容器，而在具身世界中可能无法把较大的物体放入较小容器（例如把大锅放进微波炉）。"""))
RANGES.append((493, 497, r"""随后，\tw 训练出的智能体解决具身任务的能力受到这些域差距的阻碍。
因此，为单独研究文本智能体的可迁移性，我们在表~\ref{tab:zeroshot} 中引入 \CEmbOracle，它是 \model 的预言机变体，使用完美的状态估计、物体检测与导航。
尽管有这些优势，我们仍观察到从 \CTextworld 到 \CEmbOracle 的显著性能下降。
这一性能差距源于上述域差距，以及 \mrcnn 的误检与碰撞导致的导航失败。
未来工作或可通过缩小两种环境之间的域差距，或在具身设定中做额外微调来解决。"""))
RANGES.append((499, 499, r"""补充视频包含 \model 智能体在未见环境中求解任务的定性示例。它展示了在 All Tasks 上训练的仅 \tw 智能体的 3 个成功与 1 个失败案例。在 \goaltext{把怀表放进保险箱} 中，智能体从未见过“怀表”-“保险箱”组合作为目标。"""))

# ---- 4.3 Human goals ----
RANGES.append((503, 503, r"""\subsection{泛化到人工标注目标}"""))
RANGES.append((505, 508, r"""\model 使用模板化语言训练，但在真实场景中，目标常以开放式自然语言提出。
在表~\ref{tab:zeroshot} 中，我们给出 \model 在人工标注 \alfred 目标上的 \CEmbMCNNAStarHumanGoals 结果，这些目标包含 66 个未见动词（例如 `wash'、`grab'、`chill'）与 189 个未见名词（例如 `rag'、`lotion'、`disc'；完整列表见附录~\ref{appendix:goal_descs}）。
令人惊讶的是，我们发现了不可忽视的目标完成率，表明某些任务类别（如拾取并放置）对自然语言具有相当好的泛化性。
虽然这些自然语言的初步结果令人鼓舞，我们期望未来工作能用合成到真实的迁移方法~\citep{marzoev2020unnatural} 增强模板化语言，以获得更好的泛化。"""))

# ---- Table 3 caption ----
RANGES.append((521, 521, r"""    \caption{\textbf{训练策略成功率}。在 All Tasks 上训练 50K 回合，并用预言机状态估计器与控制器在具身场景中评测。}"""))

# ---- 4.4 Pretrain ----
RANGES.append((526, 526, r"""\subsection{是否应在 \tw 中预训练？}"""))
RANGES.append((527, 528, r"""鉴于 \tw 与具身世界之间的域差距，\textit{为什么不直接在具身世界中从零训练来消除这一差距？}
为回答这个问题，我们研究三种训练策略：(i) \MEmbOnly：纯具身训练；(ii) \MTWOnly：纯 \tw 训练后零样本迁移到具身；(iii) \MHybrid：在两种环境间切换训练，以 75\% 概率选 \tw、25\% 选具身世界。"""))
RANGES.append((529, 529, r"""\tabref{tab:training_schemes} 给出这些在 All Tasks 上训练并评测的智能体成功率。所有评测均使用预言机状态估计器与控制器。为公平比较，每个智能体训练 50K 回合，并记录每种策略的训练速度。我们报告每个划分的峰值性能。"""))
RANGES.append((531, 536, r"""结果表明，\MTWOnly 对未见环境的泛化更好，而 \MEmbOnly 很快对已见环境过拟合（即便有完美的物体检测器与传送导航器）。
我们假设，抽象的 \tw 环境让智能体专注于快速学习任务，而无需应对具身环境固有的物理约束导致的执行失败与专家失败。
\tw 训练还快 $7\times$，因为它不需要像具身设定那样运行渲染或物理引擎。
关于在 \tw 中训练好处的更多定量评估见第~\ref{app:benefits_of_tw} 节。"""))

# ---- 5 Ablations ----
RANGES.append((545, 545, r"""\section{消融实验}"""))
RANGES.append((549, 549, r"""我们进行消融研究以进一步考察：(1) \brain 在 \tw 环境内的泛化性能；(2) 单模态智能体直接通过视觉观测或动作历史学习的能力；(3) 各种超参数与建模选择对 \brain 性能的重要性。"""))
RANGES.append((551, 551, r"""\subsection{\tw 内的泛化}  \label{appendix:tw_pretraining}"""))
RANGES.append((552, 554, r"""我们在覆盖表~\ref{tab:stats} 中六种任务以及 All Tasks 的抽象 \tw 环境中训练并评测 \brain。
与第~\ref{sec:res_transfer} 节中的零样本结果类似，
All Tasks 设置展示了\textit{单一}策略能在 3,553 个不同任务构成的大集合上学习并泛化的程度，但这里无需应对具身执行中的失败。"""))
RANGES.append((557, 557, r"""我们首先尝试用强化学习（RL）训练 \brain，在完成目标后给予奖励。由于第~\ref{appendix:action_vs_template} 节所讨论的候选命令或命令模板不可行，RL 智能体必须逐词元生成动作。随机碰巧生成语法正确且上下文合法的动作的概率极低（序列长度 10 时为 $7.02\mathrm{e}{\textrm{-}44}$），因此 RL 智能体难以取得任何有意义的进展。"""))
RANGES.append((559, 560, r"""在确认当前强化学习方法在我们的训练任务集上不成功后，我们转向由基于规则的专家辅助的 \dagg \citep{ross2011reduction}（详见附录~\ref{sec:rule-based-expert}）。
\brain 使用与训练游戏集交互收集的数据训练 100K 回合。"""))
RANGES.append((562, 566, r"""表~\ref{tab:ablation} 的结果表明：(i) 训练成功率依任务类别从 16\% 到 60\% 不等，说明在每个类别内求解数百到数千训练任务具有挑战性。
(ii) 从训练迁移到留出测试游戏通常会降低性能，其中未见房间导致最大性能下降。显著例外包括加热与冷却任务——其未见性能超过训练性能。
(iii) 束搜索是测试性能的关键贡献因素；消融它会使 All Tasks 的 \seen 划分性能下降 21\%。
(iv) 进一步消融 \dagg 策略、直接用预录专家示范训练 Sequence-to-Sequence（Seq2Seq）模型，会使 All Tasks 的 \seen 划分性能下降 30\%。
这些结果表明，由 \dagg 学习与束搜索促成的在线环境交互，对于从错误与次优行为中恢复至关重要。"""))
RANGES.append((581, 585, r"""    \caption{\textbf{\tw 环境内的泛化：}我们在每种 \tw 任务类型上独立训练 \brain，并在同类的留出场景上评测。\lowert/\lowers/\loweru 分别表示在 \train/\seen/\unseen 任务上的成功率。所有 \lowers 与 \loweru 分数均使用在每类任务上产生最佳最终训练分数的随机种子（共 8 个）计算。
    \model 用 DAgger 训练，并在评测中执行束搜索。
    不用束搜索时，\modelg \textit{贪心}解码动作，会卡在重复失败动作上。进一步去掉 \dagg 并以 Seq2Seq 方式训练模型导致更差的泛化。
    注意 \model 的 \lowert 分数低于 \lowers 与 \loweru，因为它们是在不用束搜索时计算的。
    }"""))

RANGES.append((590, 590, r"""\subsection{单模态基线} \label{sec:unimodal_baselines}"""))
RANGES.append((596, 596, r"""\textbf{智能体}          & \cs\begin{tabular}[c]{@{}c@{}}\seen \\（成功率\%）\end{tabular} & \cu\begin{tabular}[c]{@{}c@{}}\unseen\\（成功率\%）\end{tabular} \\ \hline"""))
RANGES.append((604, 604, r"""    \caption{\textbf{单模态基线}。在 All Tasks 上训练 50K 回合，并在具身环境中评测。}"""))
RANGES.append((608, 616, r"""\tabref{tab:unimodal_baselines} 给出与 \model 比较的单模态基线结果。
对所有基线，动作空间与控制器固定，但状态空间被替换为不同模态。
为研究智能体学习单一策略以泛化到各种任务的能力，我们在 All Tasks 上训练并评测。
在 \MVisionOnlyResnet 中，来自状态估计器的文本观测被替换为视觉帧的 ResNet-18 \texttt{fc7} 特征~\citep{he2016deep}。
类似地，\MVisionOnlyMCNN 使用状态估计器的预训练 \mrcnn 提取整幅图像的 FPN 层特征。
\MActionOnly 在没有任何视觉或文本反馈的情况下行动。
我们报告每个划分的峰值性能。

视觉模型倾向于对已见环境过拟合，对不熟悉环境泛化差。在文本空间运行能更好地迁移策略，而无需学习对视觉多样环境稳健的状态表示。零性能的 \MActionOnly 基线表明记忆动作序列对智能体而言是不可行的策略。"""))

RANGES.append((622, 622, r"""\subsection{模型消融}"""))
RANGES.append((626, 626, r"""\caption{All Tasks 上的模型消融。x 轴：0 到 50k 回合；y 轴：归一化成功率 0 到 75\%。}"""))
RANGES.append((630, 640, r"""图~\ref{fig:ablation_4in1} 说明了影响 \brain 性能的更多因素。三行图分别展示训练曲线、\seen 与 \unseen 设置下的评测曲线。
所有实验均在 All Tasks 上用 8 个随机种子训练与评测。

第一列展示使用不同观测队列长度 $k$ 的效果（如第~\ref{section:text_agent} 节所述），其中长度 0 表示不向智能体提供任何观测信息。
第二列考察显式保留初始观测 $o_0$ 的效果——$o_0$ 列出场景中所有容器。
保留初始观测 $o_0$ 有助于解码器在未见任务上更准确地生成容器词，但在已见环境中可能没有必要。
第三列表明，聚合器中的循环组件有助于基于历史做决策，尤其是在需要跟踪物体位置的已见环境中。
最后，第四列表明，使用
更多训练游戏能在 \seen 与 \unseen 设置下都带来更好的泛化性。
较少的训练游戏会因迅速过拟合而取得高训练分数，但导致评测分数为零。"""))

# ---- 6 Related work ----
RANGES.append((660, 660, r"""\section{相关工作}"""))
RANGES.append((664, 665, r"""在具身环境中接地语言学习的长期目标~\citep{Bisk2020} 催生了大量交互式环境工作。
\env 以完全交互的对齐环境扩展了这些工作：把文本交互与照片级真实渲染及物理交互并列对齐。"""))
RANGES.append((671, 671, r"""\textbf{交互式纯文本环境}：我们建立在 \tw~\citep{cote18textworld} 与 Jericho~\citep{hausknecht19} 等文本环境工作之上。这些环境虽支持文本交互，但未接地于视觉或物理模态。"""))
RANGES.append((673, 673, r"""\textbf{视觉与语言}：虽然视觉-语言表示学习已有大量工作，例如 MAttNet~\citep{yu2018mattnet}、CMN~\citep{hu2017modeling}、VQA~\citep{VQA}、CLEVR~\citep{johnson2017clevr}、ViLBERT~\citep{lu2019vilbert}，但它们缺乏具身或序贯决策。"""))
RANGES.append((675, 675, r"""\textbf{具身语言学习}：为解决具身领域的语言学习，已有若干交互式环境被提出：BabyAI \citep{babyai_iclr19}、Room2Room \citep{mattersim}、\alfred \citep{ALFRED20}、InteractiveQA \citep{gordon2018iqa}、EmbodiedQA \citep{embodiedqa} 与 NetHack \citep{kuttler2020nethack}。这些环境用语言向智能体传达指令、目标或查询，但未把语言作为完全交互的文本模态。"""))
RANGES.append((677, 681, r"""\textbf{用于状态与动作表示的语言}：
另一些工作把语言用于目标规范之外的用途。\cite{schwartz2019language} 把语言作为中间状态在 VizDoom 中学习策略。
类似地，\cite{narasimhanJAIR2018} 与 \cite{zhong2020rtfm} 用语言作为跨不同环境迁移策略的中间表示。
\cite{hu2019} 用自然语言指导者命令低层执行器，\cite{jiang2019language} 用语言作为分层 RL 的抽象。然而这些工作没有用于在抽象文本空间中预训练智能体的交互式文本环境。\cite{zhu17} 使用类似 \env 的高层命令，通过 IL 与 RL 微调在 THOR 中求解任务，但其策略因基于视觉的状态表示而只能泛化到少量任务。
用符号表示状态与动作也是任务-运动规划~\citep{kaelbling2011hierarchical,konidaris2018skills} 与符号规划~\citep{asai2017classical} 工作的内在特征。"""))
RANGES.append((683, 683, r"""\textbf{世界模型}：把 \tw 当作表示世界的“游戏引擎”这一概念，与逆向图形学~\citep{kulkarni2015deep} 与逆动力学~\citep{wu2017learning} 广义相关——这些工作中抽象视觉或物理模型被用于推理与未来预测。类似地，认知科学的一些结果提示人类把语言当作感觉运动仿真的更廉价替代~\citep{banks2020linguistic,dove2014thinking}。"""))

# ---- 7 Conclusion ----
RANGES.append((695, 695, r"""\section{结论}"""))
RANGES.append((697, 699, r"""我们提出了 \env：首个带对齐具身世界的交互式文本环境。\env 让智能体在文本环境中探索、交互并学习抽象策略。
在 \tw 中预训练我们提出的 \model 智能体后，我们展示了向 \alfred 数据集中具身任务的零样本泛化。
结果表明，相比视觉等其他模态，在文本空间中推理能带来对未见任务更好的泛化以及更快的训练。"""))
RANGES.append((701, 706, r"""\model 由模块化组件设计，未来可以升级。
例如，基于模板的状态估计器与 A* 导航器可以替换为学习得到的模块，从而实现整条流水线的端到端训练。
未来工作的另一个方向是通过环境交互学习“文本动力学模型”，类似于基于视觉的世界模型~\citep{ha2018worldmodels}。
这样的模型将便于为新的领域构造文本引擎，而无需访问 PDDL 之类的符号状态描述。
总体而言，我们对对齐文本与具身环境带来的挑战感到兴奋，
它们有助于更好的跨模态学习。"""))
RANGES.append((709, 709, r"""\section*{致谢}"""))
RANGES.append((710, 711, r"""作者感谢 Cheng Zhang、Jesse Thomason、Karthik Desingh、Rishabh Joshi、Romain Laroche、Shunyu Yao 与 Victor Zhong
的深刻反馈与讨论。本工作完成于 Mohit Shridhar 在 Microsoft Research 实习期间。"""))

# ---- Appendix A ----
RANGES.append((721, 721, r"""\section{\brain 的细节}"""))
RANGES.append((724, 724, r"""本节中，我们用 $o_t$ 表示游戏步 $t$ 的文本观测，$g$ 表示游戏提供的目标描述。"""))
RANGES.append((726, 727, r"""我们用 $L$ 表示线性变换，$L^{f}$ 表示其后接非线性激活函数 $f$。
括号 $[\cdot;\cdot]$ 表示向量拼接，$\odot$ 表示逐元素乘法。"""))
RANGES.append((729, 729, r"""\subsection{观测队列}"""))
RANGES.append((731, 735, r"""如第~\ref{section:text_agent} 节所述，我们使用观测队列缓存最近见过的文本观测。
由于初始观测 $o_0$ 描述房间的高层布局（包括当前游戏中存在的容器），我们让它对 \brain 在所有游戏步可见，不论观测队列长度如何。
具体而言，观测队列有一个额外位置存储 $o_0$：在每个游戏步，我们先拼接队列中所有缓存观测，再把 $o_0$ 前置，构成编码器输入。
我们发现这很有帮助，因为它便于解码器中的指针 softmax 机制（下文描述）指向观测中的容器词。
相关消融研究见第~\ref{section:ablation} 节。"""))
RANGES.append((738, 738, r"""\subsection{编码器}"""))
RANGES.append((739, 740, r"""我们使用基于 Transformer 的编码器，由嵌入层与 Transformer 块~\citep{vaswani17transformer}组成。
具体而言，嵌入初始化为预训练的 768 维 BERT 嵌入~\citep{sanh2019distilbert}。所有设置下训练期间嵌入保持固定。"""))
RANGES.append((742, 746, r"""Transformer 块由 5 个卷积层组成的堆叠、一个自注意力层，以及中间带 ReLU 非线性的 2 层 MLP 构成。
块中每个卷积层有 64 个滤波器，每个卷积核大小为 5。
自注意力层中，我们使用块隐藏尺寸 $H=64$ 以及单头注意力机制。
块内每个组件之后应用 Layernorm~\citep{ba16layernorm}。
按照标准 Transformer 训练，我们在每个块的输入中加入位置编码。"""))
RANGES.append((748, 748, r"""在每个游戏步 $t$，我们用相同的编码器处理文本观测 $o_t$ 与目标描述 $g$。得到的表示为 $h_{o_t} \in \mathbb{R}^{L_{o_t} \times H}$ 与 $h_{g} \in \mathbb{R}^{L_g \times H}$，其中 $L_{o_t}$ 是 $o_t$ 的词元数，$L_g$ 表示 $g$ 的词元数，$H = 64$ 是隐藏尺寸。"""))
RANGES.append((752, 752, r"""\subsection{聚合器}"""))
RANGES.append((754, 754, r"""我们采用问答文献中的上下文-查询注意力机制~\citep{yu18qanet} 聚合两个表示 $h_{o_t}$ 与 $h_g$。"""))
RANGES.append((756, 757, r"""具体而言，用三线性相似度函数计算 $h_{o_t}$ 中每个词元与 $h_g$ 中每个词元之间的相似度。
于是 $h_o$ 中第 $i$ 个词元与 $h_g$ 中第 $j$ 个词元的相似度（为简洁省略游戏步 $t$）计算为："""))
RANGES.append((761, 762, r"""其中 $W$ 是三线性函数中的可训练参数。
对每个 $h_o$ 与 $h_g$ 对应用上述计算，得到相似度矩阵 $S \in \mathbb{R}^{L_o \times L_g}$。"""))
RANGES.append((764, 765, r"""沿两个维度（目标描述词元数 $L_g$ 与观测词元数 $L_o$）对相似度矩阵 $S$ 计算 softmax，分别得到 $S_g$ 与 $S_o$。
随后两个表示按如下方式聚合："""))
RANGES.append((774, 776, r"""其中 $h_{og} \in \mathbb{R}^{L_o \times 4H}$ 是聚合后的观测表示。

接下来，线性变换把聚合表示投影到尺寸 $H=64$ 的空间："""))
RANGES.append((781, 782, r"""为融入历史，我们使用循环神经网络。
具体而言，我们使用 GRU~\citep{cho2014gru}："""))
RANGES.append((789, 789, r"""其中均值池化沿词元数维度进行，即 $h_{\text{RNN}} \in \mathbb{R}^{H}$。$h_{t-1}$ 是游戏步 $t-1$ 的 GRU 单元输出。"""))
RANGES.append((792, 792, r"""\subsection{解码器}"""))
RANGES.append((794, 795, r"""我们的解码器由嵌入层、Transformer 块与指针 softmax 机制~\citep{gulcehre2016pointing}组成。
我们先拼接 $h_{og}$ 与 $h_t$ 得到源表示 $h_\text{src} \in \mathbb{R}^{L_o \times 2H}$。"""))
RANGES.append((797, 805, r"""与编码器类似，嵌入层用预训练 BERT 嵌入初始化后被冻结。
Transformer 块由两个注意力层与一个中间带 ReLU 非线性的 3 层 MLP 构成。
第一个注意力层
计算输入嵌入 $h_\text{self}$ 的自注意力，作为目标词元的上下文编码。
第二个注意力层随后计算源表示 $h_\text{src}$ 与 $h_\text{self}$ 中第 $i$ 个词元之间的注意力 $\alpha^i_\text{src} \in \mathbb{R}^{L_o}$。
于是第 $i$ 个目标词元由 $h_\text{src}$ 的加权和表示，权重为 $\alpha^i_\text{src}$。
这生成源信息感知的目标表示 $h_\text{tgt}' \in \mathbb{R}^{L_\text{tgt} \times H}$，其中 $L_\text{tgt}$ 表示目标序列的词元数。
接着，$h_\text{tgt}'$ 送入带中间 ReLU 激活函数的 3 层 MLP，得到 $h_\text{tgt} \in \mathbb{R}^{L_\text{tgt} \times H}$。
该 Transformer 的块隐藏尺寸为 $H=64$。"""))
RANGES.append((807, 808, r"""以 $h_\text{tgt}$ 为输入，带 tanh 激活的线性层把目标表示投影到与嵌入相同的空间（维度 768），随后预训练嵌入矩阵 $E$ 生成输出 logits~\citep{press2016using}，输出尺寸与词表大小相同。
得到的 logits 再由 softmax 归一化，生成词表上所有词元的概率分布："""))
RANGES.append((813, 813, r"""其中，$p_a(y^i)$ 是生成（抽离式）概率分布。"""))
RANGES.append((815, 816, r"""我们使用指针 softmax~\citep{gulcehre2016pointing} 机制在生成词元 $y^i$（来自词表）与指向源文本中的词元之间切换。
具体而言，指针 softmax 模块在每个生成时间步 $i$ 计算标量开关 $s^i$，并用它插值词表上的抽离式分布 $p_a(y^i)$（式~\ref{eqn:p_a}）与源文本词元上的抽取式分布 $p_x(y^i)=\alpha^i_\text{src}$："""))
RANGES.append((820, 820, r"""其中 $s^i$ 以注意力加权源表示 $\sum_j\alpha^{i, j}_\text{src} \cdot h_\text{src}^j$ 与解码器状态 $h_\text{tgt}^i$ 为条件："""))
RANGES.append((824, 824, r"""其中，$L_1 \in \mathbb{R}^{H \times 1}$、$L_2 \in \mathbb{R}^{2H \times H}$ 与 $L_3 \in \mathbb{R}^{H \times H}$ 是线性层，$H = 64$。"""))

# ---- Appendix B ----
RANGES.append((831, 831, r"""\section{训练与实现细节}"""))
RANGES.append((834, 834, r"""本节给出超参数与其他实现细节。"""))
RANGES.append((836, 837, r"""所有实验中，我们使用 \emph{Adam}~\citep{kingma14adam} 作为优化器。
学习率设为 0.001，梯度范数裁剪为 5。"""))
RANGES.append((839, 843, r"""用 \dagg 训练时，我们使用批量大小 10 在每个游戏步 $t$ 收集转移（元组 $\{o_0, o_t, g, \hat{a}_t\}$），其中 $\hat{a}_t$ 是基于规则专家提供的真值动作（见第~\ref{sec:rule-based-expert} 节）。
我们从每个游戏回合收集一条转移序列，并把每条序列压入容量为 500K 回合的回放缓冲区。
我们设每回合最大步数为 50。
若智能体用完该预算，游戏回合被强制终止。
我们在 50K 回合的窗口内把专家辅助比例从 100\% 线性退火到 1\%。"""))
RANGES.append((845, 848, r"""每收集 5 步数据后更新智能体。
我们从回放缓冲区采样一批 64 个数据点。
在带循环聚合器的设置中，每个采样数据点是 4 个连续转移组成的序列。
沿用循环 DQN 文献中的训练策略~\citep{hausknecht2015deep,yuan2018counting}，我们用前 2 个转移估计循环状态，用后 2 个转移更新模型参数。"""))
RANGES.append((850, 851, r"""\brain 逐词元学习生成动作，我们将最大词元长度设为 20。
当解码器生成特殊句尾词元 \texttt{[EOS]} 或达到词元长度上限时停止生成。"""))
RANGES.append((856, 856, r"""\caption{用于恢复动作的束搜索。}"""))
RANGES.append((860, 864, r"""当使用束搜索启发式从失败动作中恢复时（见 \figref{fig:beamsearch}），我们使用束宽 10，取排名前 5 的输出作为候选。
我们按排名顺序遍历候选，直到其中一个成功。
该启发式并非总能成功，但我们在多数情况下发现它很有帮助。
注意为效率起见，在训练过程中评测时（例如图~\ref{fig:ablation_4in1} 所示的 \seen 与 \unseen 曲线）我们不采用束搜索。
我们取表现最好的检查点，并在评测时应用该启发式，在表格中报告最终分数（例如表~\ref{tab:zeroshot}）。"""))
RANGES.append((866, 870, r"""除非另有说明（消融实验），默认我们使用每种任务类型中所有可用的训练游戏。
我们使用观测队列长度 5 并使用循环聚合器。
模型用 \dagg 训练，评测时应用束搜索启发式以产生报告的分数。
\tw 中所有实验设置均用 8 个随机种子运行。
所有文本智能体训练 50,000 回合。"""))

# ---- Appendix C TextWorld Engine ----
RANGES.append((873, 873, r"""\section{\twengine} \label{appendix:tw_engine}"""))
RANGES.append((878, 878, r"""在内部，\twengine 分为两个主要组件：规划器与文本生成器。"""))
RANGES.append((882, 882, r"""\paragraph{规划器} \twengine 使用 Fast Downward~\citep{helmert-jair2006}——一个领域无关的经典规划系统——维护并更新游戏当前状态。状态由一组谓词表示，这些谓词定义游戏中实体（物体、玩家、房间等）之间的关系。状态可通过应用与表~\ref{tab:obs_templates} 中动作对应的产生式规则来修改。所有变量、谓词与规则均用 PDDL 语言定义。"""))
RANGES.append((884, 884, r"""例如，下面是一个简单状态，表示玩家站在一个关闭且内含马克杯的微波炉旁："""))
RANGES.append((891, 892, r"""其中符号 $\otimes$ 是线性逻辑的\emph{乘法合取}算子。
给定该状态，一个合法动作可以是 \cmd{open} \entity{microwave}，它将通过把 $\predicate{closed}(\entity{microwave})$ 替换为 $\predicate{open}(\entity{microwave})$ 来变换状态。"""))
RANGES.append((894, 894, r"""\paragraph{文本生成器} \twengine 的另一组件是文本生成器，它使用为 \alfred 环境设计的上下文敏感文法。该文法由类似表~\ref{tab:obs_templates} 所列的文本模板组成。需要时，引擎根据给定上下文（即当前状态与上一动作）采样一个模板，然后用当前状态中的谓词实现该模板。"""))

RANGES.append((896, 896, r"""\section{\mrcnn 检测器} \label{appendix:maskrcnn}"""))
RANGES.append((898, 898, r"""我们使用在 MSCOCO~\citep{lin2014microsoft} 上预训练的 \mrcnn 检测器~\citep{he2017mask}，并用来自 \alfred 训练场景的额外标签微调。为生成额外标签，我们重放 \alfred 的专家示范，并在完成每个高层动作（例如 goto、pickup 等）后从模拟器（\thor）记录真值图像与实例分割对。我们生成 50K 张图像的数据集，以批量大小 8、学习率 $5e\text{-}4$ 微调检测器 4 个 epoch。检测器识别 73 个物体类别，每类可有 1-10 个实例。由于厨房中的示范通常更长（涉及加热、清洁等复杂序列），标签略偏向厨房物体。为抵消这一点，我们平衡从每个房间（厨房、卧室、客厅、浴室）采样的图像数量，使物体类别分布在整个数据集中均匀。"""))

RANGES.append((901, 901, r"""\section{基于规则的专家}"""))
RANGES.append((903, 903, r"""为在模仿学习（IL）设置下训练文本智能体，我们使用基于规则的专家进行监督。给定任务被分解为子目标序列（例如加热并放置：找到物体、拾取物体、找到微波炉、用微波炉加热物体、找到容器、把物体放入容器），一个闭环控制器尝试依次执行这些目标。我们注意到，虽然为 \env~设计基于规则的专家相对直接，但直接运行在具身设定中的专家（如 \alfred 中使用的 PDDL 规划器）容易因物理不可行性与基于物理的环境中的非确定性行为而失败。"""))

RANGES.append((905, 905, r"""\section{在 \tw 中训练相比具身世界的好处} \label{app:benefits_of_tw}"""))
RANGES.append((907, 907, r"""在 \tw 中预训练相比直接在具身环境中训练有多项好处。\figref{fig:domain_analysis} 展示专家（智能体被训练来模仿它）在各种环境中的性能。抽象文本空间因导航与操作子程序成功而带来更高的目标成功率。\tw 智能体也不受物体误检与执行速度慢之苦。"""))
RANGES.append((912, 912, r"""    \caption{\textbf{域分析：}专家在各种环境中的性能。}"""))

RANGES.append((918, 918, r"""\section{观测模板} \label{app:obs_templates}"""))
RANGES.append((921, 921, r"""以下模板由状态估计器用于生成文本观测 $o_{t}$。物体 ID \tvar{obj id} 对应 \mrcnn 物体检测或真值实例 ID。容器 ID \tvar{recep id} 基于初始观测 $o_{0}$ 中列出的容器。失败动作与无状态变化的动作产生 \texttt{Nothing happens}。"""))
RANGES.append((959, 959, r"""\caption{\env 支持的高层文本动作及其观测模板。}"""))

RANGES.append((965, 965, r"""\section{目标描述} \label{appendix:goal_descs}"""))
RANGES.append((967, 967, r"""\subsection{模板化目标}"""))
RANGES.append((969, 969, r"""训练游戏的目标指令用以下模板生成。这里 \obj{obj}、\recep{recep}、\obj{lamp} 分别指与特定任务相关的物体、容器与灯类别。对每个任务，两个对应模板以相等概率采样。"""))
RANGES.append((1003, 1003, r"""\caption{任务类型及对应的目标描述模板。}"""))
RANGES.append((1007, 1007, r"""\subsection{人工标注目标}"""))
RANGES.append((1008, 1008, r"""评测期间使用的人工目标描述相对于训练时使用的模板化目标指令包含 66 个未见动词与 189 个未见名词。"""))
RANGES.append((1010, 1010, r"""\paragraph{未见动词：}"""))
RANGES.append((1013, 1013, r"""\paragraph{未见名词：}"""))

RANGES.append((1017, 1017, r"""\section{动作候选与动作生成}"""))
RANGES.append((1020, 1020, r"""\brain 以逐词元方式生成动作。先前的基于文本的智能体通常使用来自游戏引擎的候选命令列表~\citep{adhikari2020gata} 或填充命令模板列表~\citep{ammanabrolu2020graph}。我们最初用来自 \twengine 的候选命令训练智能体，但它们很快过拟合，且没有学到可供性、常识或前置条件，在具身迁移上性能为零。在具身设定中，由于无法访问 \twengine，除非手工设计带有强先验与常识的启发式集合，否则难以生成候选动作。我们也尝试填充命令模板列表，但发现这不可行，因为某些场景每个游戏步会填充 1000 多个动作。"""))

RANGES.append((1023, 1023, r"""\section{\alfred 任务描述}"""))
RANGES.append((1025, 1025, r"""以下描述说明六种 \prep{task-types} 各自涉及的过程："""))
RANGES.append((1028, 1033, r"""\item 拾取并放置（例如~\goaltext{把盘子放到咖啡桌上}）——智能体必须找到所需类型的物体，拾起它，找到正确的位置放置它，并把它放下。
\item 在光照下查看（例如~\goaltext{在灯下查看一本书}）——智能体必须找到所需类型的物体，在手持该物体时定位并打开光源。
\item 清洁并放置（例如~\goaltext{清洁刀并放进抽屉}）——智能体必须找到所需类型的物体，拾起它，走到水槽或水池，通过打开水龙头清洗物体，然后找到正确位置放置并放下它。
\item 加热并放置（例如~\goaltext{加热马克杯并放到咖啡桌上}）——智能体必须找到所需类型的物体，拾起它，走到微波炉，打开微波炉加热物体，然后找到正确位置放置并放下它。
\item 冷却并放置（例如~\goaltext{把冷瓶子放到台面上}）——智能体必须找到所需类型的物体，拾起它，走到冰箱，把物体放入冰箱冷却，然后找到正确位置放置并放下它。
\item 拾取两件并放置（例如~\goaltext{把两支铅笔放进抽屉}）——智能体必须找到所需类型的物体，拾起它，找到正确位置放置并放下它，然后寻找另一个所需类型的物体，拾起它，返回先前位置，并把它与另一物体一起放下。"""))

RANGES.append((1042, 1042, r"""\section{\env 文本游戏示例}"""))
RANGES.append((1044, 1044, r"""三个 \env 文本游戏通关示例："""))
