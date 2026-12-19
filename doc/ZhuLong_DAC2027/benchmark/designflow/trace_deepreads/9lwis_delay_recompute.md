# Deepread — 9lwis (krisluo / hfhds201) — spice_sim delay recompute

> r1679 peek+claim, r1680 完整深读 + 合成 GOLD 兑现 EDA-Eval-DesignFlow-FuseHitDelayRecomputeProduce-001 (cases/B +1). 本笔记为中间产物, 非交付.

## 来源
- session: `1796103095317_9lwis` (krisluo @ hfhds201 = .75 本机, 免 ssh 直读)
- 路径: `/home/krisluo/.cline/data/sessions/1796103095317_9lwis/1796103095317_9lwis.messages.json`
- 大小 1.5MB / 201 msgs / spice-keyword hits=193
- **live-find**: 不在 20261130 scan summary.tsv (session 创建于 scan 之后), 经 r1679 read-only `find -newermt` + grep spice 关键词在 hfhds201 上发现
- 台账: claimed r1679 (mc=193 proxy=spice kw hits; 真实 scan mc 不可得因 post-scan)
- krisluo B 史: 1 prior entry (parked dup), 实质 fresh user

## 用户意图 (msg0 / msg28)
- 工作目录: `/proj/ddgoa/V0/simdir/finesim/workdir/krisluo/simulation/ddgoa_cmos_digital_FzCPSelX16_schematic_ALPS/train1000`
- 任务: 「这是之前的算法给我算出来的数据，现在我想要重新来算 delay 的时间」—— 基于已有 FineSim 仿真输出数据, 重新计算 delay
- 纠正 (msg28): 「40n-45n 这个区间内 我之前算法也会测到下降沿对吧…但是这个区间内的数据就应该没有，他不算 delay 的时间」—— 旧算法把 40n-45n 区间的下降沿测进去了, 该区间不应计入 delay

## 内核 (待 r1680 完整深读确认)
- FineSim 仿真数据 → delay 重算, 含「特定时间区间(40n-45n)下降沿不计入 delay」的排除逻辑
- 可能内核: 解析 FineSim .mt0/.tr0/measure 输出 → 按边沿(rise/fall)+时间窗排除 → 重算 delay
- 与已有 case 区分: FineSimMt0CornerReportProduce(r1670)=多角 delay 表+Gap/Ratio 统计; FineSimMeasureDeckGenProduce(r1664)=生成 measure deck; 本 case=已有数据的 delay 重算+区间排除, 内核不同 (待确认)

## portability-reframe (待 r1680)
- 活体 /proj/ddgoa + FineSim license 不便携 → 抽 sim 输出数据(.mt0/measure result) + delay 重算+区间排除 内核为便携 produce (L1 纯文本解析, 无 EDA binary)
- hidden B 需不同 net/corner/区间

## r1680 ETA
- 下轮: 完整深读 201 msgs → 确认内核 → 合成 GOLD (assets A + hidden B + reference + check.py ≥8 cond + 3 neg + negative_selftest + §4.9 三假) → 自验 → cases/B/<task_id>.json

## r1679 发现 (重要, 推翻 r1678「池近枯竭」结论)
- r1678 判 B-spice fresh 池 near-exhausted 是基于 **20261130 scan** (stale 2 天)
- r1679 在 hfhds201 上 read-only `find -newermt '2026-11-30 05:00' -size +20k` + grep spice 关键词 → **18 FRESH spice 候选** (post-scan, 跨4-shard 5212 used-set 去重后):
  - 7583i(yinyus 340hit,但 yinyus 10 prior B 重 dup 风险)/a3ff8(adaml 260)/2foni(gallopc 223)/qb11s(e0029308 194)/9lwis(krisluo 193,本轮 claim)/05yyw(krisluo 167)/ohryu(e0048306 104,bridge-debug 雷区 跳)/cw3hf(zhililu 78)/j65an(e0025768 38)/3b23q(my7li 37)/473ni(jiashengz 35)/2zt29(jason17w 26)/v7jbk(kaixuanx 20)/v4cxj(e0046686 18)/qy1nh(lenali 17)/r8wsr(xxchen 11)/yzd66(xydou 11 fresh-user)/csl92(colinxu 9)
- **结论**: fresh 池并未枯竭, r1678 结论受 stale scan 误导. hfhds201 单机即出 18 fresh; 698 机全量 rescan 必出更多. 建议触发新 summary.tsv 全量重扫(scan 已 2 天).
- 注: 这仅 hfhds201(1 台) 的 post-scan 新增; 698 台其它机的 post-scan 新增未探(需 ssh 批量, 超本轮预算).
