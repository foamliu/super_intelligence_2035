# 深读笔记 · ytugn — FineSim .mt0 CA→RedCP delay 解析

> trace: `1795411667344_ytugn.messages.json` · krisluo@hfeg0plg96 · mc=157 · domain=spice_sim
> 状态：r1805 已 claim（next-round 造题主线目标）；本轮预算不足以合成，记笔记备下轮

## 真实用户意图
测输入 `CA<9:4>` → 输出 `RedCP<4:0>` delay。30 组（5ns/组，共 320ns）。用户已跑完
FineSim 仿真生成大量 measure 数据（match.mt0，30 种 CA→RedCP 组合全跑），需要一个脚本
处理所有 measure 数据，逐窗口试 30 种组合、剔除无效、找最大 delay，输出结果 + CA 地址映射。
- 用户原话：「我不知道咋处理 measure 数据，就是测这两个信号的 delay」
- 输入是 6-bit counter 从 000000→111111 依次递增，窗口 w 的 counter 值=w-1 → 映射到 <9:4>
- 用户纠正过 assistant：不要预判哪个 CA 翻转（有时 1bit 有时 2bit 同时翻），要全遍历 30 组合

## assistant 产物（可作为 reference solve 蓝本）
- `parse_delay_v2.py`（/ai_sandbox/ddgoa/V0/agentdir/krisluo/）：解析 FineSim .mt0 measure
  结果 → 逐窗口试 30 种 CA→RedCP 组合 → 剔除无效(trig_fail/负值) → 找最大 delay → 输出
  `delay_results.csv` + `delay_matrix`，带 CA 地址列 + 批量扫目录模式
- 数据流：.mt0（FineSim measure 输出，多行 header + 数据行）→ 解析 measure 名/值 → 窗口聚合

## 可移植 produce kernel（L1 script_only）
- **判分对象**：candidate 脚本对隐藏 B `.mt0` 解析后的结构化 delay 报告（CSV/JSON）
- **核心子技能**：FineSim .mt0 格式解析（多行 measure 名 + 数据行）、CA<9:4> 地址映射
  （counter w→w-1→bit<9:4>）、30 组合全遍历 + 无效剔除、最大 delay 选取、批量目录扫描
- **附件设计**：A=可见 .mt0 样本（合成，忠实 FineSim .mt0 格式，含 30 组合 × 若干窗口）；
  B=隐藏 .mt0（不同窗口数/不同翻转模式/不同有效组合，规模与取值均不同）
- **check.py ≥8 断言方向**：①脚本能跑 py_compile ②B 上窗口数正确 ③每组 CA 地址映射正确
  ④无效 measure（trig_fail/负）被剔除 ⑤最大 delay 选取正确 ⑥30 组合全遍历（不预判翻转 bit）
  ⑦CSV 结构（列名/行数）⑧批量模式扫目录 ⑨anti-hardcode（A 的具体值不在 B 输出里）
  ⑩确定性（两跑字节一致）⑪退化提交 FAIL

## .mt0 格式备注
- FineSim `.mt0`：header 行以 `;` 开头列 measure 名（可能多行续 `+`），后跟数据行（数值，
  按 measure 名顺序）。真实 match.mt0 在 `/proj/ddgoa/...` 下（权限拒绝，不能直读 —
  合成时按 FineSim .mt0 标准格式构造，参考 B shard 已有 sim_mock case 的 mt0 范式）

## 下轮 ETA
- 下轮直接以此笔记合成 `EDA-Eval-DesignFlow-Mt0DelayParseProduce-001`（spice_sim, [L0,L1]），
  预计 1 轮闭环（合成+自验+negatives）。需先抓取 assistant 完整 parse_delay_v2.py 源码作
  reference（本轮已确认其在 /ai_sandbox/ddgoa/V0/agentdir/krisluo/，下轮 ssh 取）。

## 本轮其他候选扫描结论
- fresh_B_spice_r1629 池 392 条，扣除台账已动 3820 short_id 后 untouched 312；
  顶部 yfaqu(wellesc)=AutoDebug framework debug 弱族(已 parked shard D)；9djrb(joeyl)=
  Delvto/ULVT 家族已 mined(11+ cases in B, 全集群 parked 为 dup)；扣除这两弱/已mined族后
  **genuinely-fresh 217 条**，ytugn 为其中 mc 最高且意图最清晰的 spice_sim produce 候选。
