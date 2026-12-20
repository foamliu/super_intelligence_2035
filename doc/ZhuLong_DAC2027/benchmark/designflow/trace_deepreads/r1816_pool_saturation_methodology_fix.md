# r1816 选料/止损轮 · pool-saturation + 排除集方法学修正

**日期**: 2026-12-02 · **shard**: C · **0 case** · DEBT 0

## 背景
r1815 后池饱和（高-mc C 域全 claimed）。本轮按 r1815 教训扫 .75 scan summary (20261130_041358) 查 fresh C 域候选。

## 关键发现：排除集方法学 BUG（必须修正后续轮次）

**Bug**: 此前选料排重只读 `_claimed_sessions.txt` / `_done_sessions_all.txt` / `ledger_sessions.txt`，**漏读 `trace_ledger_*.tsv`**（各 shard 台账本体）。

**后果**: 排除集缺台账真值 → 误判已 case 的 session 为 "fresh"。
- 实例: `1789526016713_0gj9q` (e0020134, layout_aether, mc763) 被误判 fresh，深读完毕后 `claim` 才发现 `REFUSED: 已在台账 status=case case_id=EDA-Eval-DesignFlow-AetherCellInstPatternBuild-001 (2026-11-28)`。
- `trace_ledger_C.tsv` 以 **bare slug**（无 `.messages.json`）存 session；`_claimed_sessions.txt` 混存 full/bare。

**正确排重集**（必读全部）:
```
glob('designflow/trace_ledger_*.tsv')   # 4 shard 台账本体，col1 = bare slug
+ _claimed_sessions.txt                  # 跨 shard claim
+ _done_sessions_all.txt
+ ledger_sessions.txt
对每个 slug 同时 add full + bare(.messages.json 去后缀) 两种形式
```
本修后排除集 size = **11618**（此前仅 9489，缺 4 shard 台账的 ~2129 条）。

## 本轮选料实测
- .75 scan summary 20261130_041358: awk 过滤 C 域 kw (calibre|virtuoso|aether|ipcustom|layout|lvs|drc|pexivirtuoso) → 40143 行（含跨 host 重复）→ dedup by session_file → **8223 unique** 候选。
- top-120 (mc≥550): 全 claimed（修前误判 12 fresh，修后 0 fresh）。
- rows 120-450 (mc 330-550): hfhds201 持久 host 29 候选 → 修后 **0 fresh**（itvhk=PowerFill-001 case, tckme=parked, 9fg5t/enh4y/wyrs2/bf4yc/ty6oq/fkprl/6mdxh/dq8bz/w2a9x/f1fik/x5tcq/nbl0h/gvm3g/vkplj/zloqs/fw07i/lj2gw/fvpye/e0mmo/soqbk/w7spy/rcx51/9iqwf/rjizk/ik2dn/qhx2f/9cg75 全在台账）。
- plg compute host 候选未验存活（r1813 trace-purge 教训：plg home NFS 轮换清掉）。

## 深读产物（已 case，不重做，留备查）
`1789526016713_0gj9q` (e0020134@hfhds201, mc763, layout_aether): Fast Channel (chan_req/chan_out 文件队列) 控制 Aether 的基础设施搭建 + msg204 创建新 cell 复制 hrz_test lib cell + 画 3 个横向 pattern (size 10-30, 不可触碰其他 lib)。session 401 msg/1.26MB，90% 篇幅在 Fast Channel insert_line 残留污染调试，layout 任务执行纠缠未净。**已 case = EDA-Eval-DesignFlow-AetherCellInstPatternBuild-001**。

## 止损决策
池饱和确认（mc≥330 hfhds201 全 claimed）。剩余可做 ≈ 3949（stats），但高-mc fresh 稀缺。下轮方向：
1. 用**修正后排除集**扫 rows 450+ (mc<330) hfhds201 fresh，或扫 plg host 先 ssh ls 验存活。
2. 把修正后排除集 (11618 slug) 落 `.75` workdir 文件，awk 一次性过滤 8223 候选 → fresh 列表，避免逐批本地核对。
3. 不强行造题（§任务初衷：质量优先，不为凑数）。

## 心跳
covered 675 不变 · DEBT 0 · WAITING 0 · 排除集 bug 已修，下轮选料用正确集
