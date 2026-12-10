# ABC（CAV 2010）· 回信

- 收件人：Alan Mishchenko（ABC 共同作者；UC Berkeley；B 轨 #709；DOI `10.1007/978-3-642-14295-6_5`）
- 发信时间：2026-12-08 12:05:19（+08，r371 #301，英文 169 词） · 回信时间：2026-12-09 22:36:21 −0800（≈ 2026-12-10 14:36 +08） · 延迟：约 **2.1 天**
- 回信语言：English（与发信同语言）
- 我们问的（原文摘要）：① DAG-aware AIG 重写是否有可测统计量（cut / 节点数 / 每 pass 改动比例）预测 `drw/dch/dc2` 已收敛，而非固定 pass 预算；② 顺序综合 + `fraiging` 下下游 checker 必须通过时，ABC 保留的「最小不变量」是什么，使 `cec/dsec` 不因合法顺序优化（retiming / don't-care 重写）误报；③ 用 `cec` 当判分 oracle 时，哪些失败模式导致 false-equivalence / false-mismatch。

- 对方答的（**原文关键句，逐字照抄，不翻译不改写**）：
  1. （Q1 收敛判据）`This is important to avoid runtime dependency. The simplest check is to count the moving average of the ratio of changed nodes and tried nodes. When it drops beyond certain level, we can tell that rewriting is no longer efficient.`
  2. （Q2 最小不变量 —— **重要更正**）`Currently ABC does not save synthesis history saved in any form, and so there is no guarantee that, in the end, cec/dsec will pass (and not time out). In my experience if there is no heavy arithmetic logic (in particular multipliers), cec will succeed in ~99% and dsec in ~80% of cases. Obviously this is design dependent.`
  3. （Q3 cec 真假等价）`If sequential are not changed (and no flops/memories/black_boxes/combo_loops are removed by synthesis because they do not have fanouts), cec does not have false negatives, typical of weak inductive proofs in sequential model checking.`
  - 署名：`Best wishes,` / `Alan`

- **可执行结论**（能落到动作）：
  1. **ABC 不保存综合历史 ⇒ 没有「必过」保证**：作者明确 ACK「does not save synthesis history in any form, and so there is no guarantee that cec/dsec will pass (and not time out)」。⇒ 我们的 EDA benchmark **不能**把「`cec` 必过」写成前提；判分必须把 **`cec` 超时 / 失败** 与「真不等价」分开，前者记 `harness/infra`（工具超时），后者才是能力结论。
  2. **实测经验通过率（design-dependent，作者自述、未复现）**：无重运算逻辑（尤其无乘法器）时 **`cec` ≈99%**、**`dsec` ≈80%**；有乘法器等重算术时会显著下降。⇒ 造题/判分时应把**是否含乘法器 / 重算术**作为显式变量登记，并对 `dsec` 预留更高的超时与失败容忍。
  3. **`cec` 无 false negative 的充分条件**（作者给出）：`sequential are not changed`，且综合**未移除**任何无扇出的 `flops/memories/black_boxes/combo_loops`。⇒ 判分若允许 retiming / 顺序变换，必须**单独声明**并改用顺序等价检查（`dsec`），不能拿组合 `cec` 直接判等。
  4. **重写收敛判据可测**：用「**改动节点数 / 尝试节点数 的移动平均**」跌破阈值判停，而非固定 pass 数。⇒ 我们若在 benchmark 里跑 `drw/dch/dc2` 多 pass，可据此记录**收敛统计量**（可复跑、跨版本可比），避免把「多跑几 pass」当能力差异。

- **归属线**：designflow（主：判分 oracle 设计、失败分类 `cec超时≠不等价`、重算术/顺序变换显式登记）· zhulong（次：EDA 评测的通过率与超时口径）· harness（次：工具链超时与 `cec/dsec` 调用封装）

- **建议采纳点**（写清改哪个文件/哪个判据）：
  1. `designflow`（`check.py` / 判分口径）：凡用 `cec` 作等价 oracle，**新增结果三类**——`PROVEN` / `DISPROVEN` / `INCONCLUSIVE(timeout)`；`INCONCLUSIVE` **不得**计入 fail（记 `infra/harness`）。用例若含乘法器等重算术，须在台账标注「cec 通过率可能 <99%」。
  2. `designflow`（造题）：把「是否允许 retiming / 顺序变换」「是否移除无扇出 flop/memory/black_box/combo_loop」写成题目显式约束；允许顺序变换的题，判分用 `dsec` 而非 `cec`。
  3. `zhulong`（评测报告）：pass/fail 表拆出 `cec_timeout` 一列；报告 `cec`/`dsec` 通过率时同时报「是否含重算术逻辑」。
  4. `harness`：封装 `cec/dsec` 调用时固定**版本 + 超时 + 是否 retiming** 三元组，避免版本漂移造成假差异（与 #709「ABC 版本漂移」口径一致）。

- 是否含敏感信息：否（纯技术讨论）
- 核验：INBOX 只读抓取（`select readonly` + `BODY.PEEK[]`，未改 `\Seen`），邮件 `From: Alan Mishchenko <alanmi@berkeley.edu>`、`Subject: Re: ABC: three questions on AIG rewriting and the synthesis-verification loop`、`Date: Wed, 9 Dec 2026 22:36:21 -0800`；引文为原文逐字，未改一字。
