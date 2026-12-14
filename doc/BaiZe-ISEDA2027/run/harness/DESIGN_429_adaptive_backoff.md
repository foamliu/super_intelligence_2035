# 429 自适应回退机制 · 设计（2026-12-14 用户令 · 最新）

> 用户令：「白天所有 key 都可能 429 ⇒ 回退（降并发/暂停）+ 标记 infra 空 patch 重跑；
> 429 消失 ⇒ 加大并发，直到找到【最优】并发；目标是每组实验尽快成功完结。」
> 先设计（本文件 + MEMORY），再落地（adaptive_concurrency.py 升级 + watcher + scan_rerun_queue）。

---

## 1. 核心概念

| 概念 | 定义 |
|:--|:--|
| **run_tag 状态** | 每组实验（一个模型 × 一个评测集）一个独立状态文件，互不污染。429 是**按 key**（=按 run_tag）独立发生的，不是全局。 |
| **fast 本地回退** | 进程内 `AdaptiveConcurrency`：429 ⇒ 立即减半（floor 1），冷却期内只降不升。**毫秒级**反应，无需重启。 |
| **slow 持久决策** | `adaptive_concurrency.py`：跨重启/跨 arm 的持久状态，产出「下一轮应 `--workers` 多少」+ 饱和点 + 时段自适应。 |
| **饱和点 saturation** | 「再加就 429、减了浪费吞吐」的临界值。主动探测到后**锁住**，不再盲目试探，直到时段/条件变化。 |
| **主动探测 probe** | 稳定在当前并发一段时间后，试探 +1；clean 则保持并继续爬，立刻 429 则回落并记饱和点。 |

## 2. 状态文件（per run_tag，落 NFS，机器态）

- `manifests/adaptive_concurrency_<run_tag>.json`（状态）
- `manifests/adaptive_concurrency_<run_tag>_events.jsonl`（事件审计：429/ok/probe/饱和）

状态字段：
```json
{
  "run_tag": "1213_deepseek6x500",
  "current": 8,           // 当前建议并发（下一轮 --workers）
  "mode": "work",          // work / off（长鑫 08:30-17:30 Mon-Fri）
  "cap": 4,                // 本时段上限
  "saturation": null,      // 本时段饱和点（锁住不再试探；时段切换时清空）
  "last_429": null, "last_ok": null, "last_change": null, "last_probe": null,
  "429_total": 123,
  "probe_history": [ {"ts":"...","from":8,"to":9,"result":"429"} ],
  "cooldown_until": null
}
```

## 3. 决策规则（decide，每 tick 一次）

优先级从高到低：

1. **时段压顶**：off→work 切换且 current>work_cap ⇒ 压到 cap，并**清空 saturation**（条件变了，允许重探）。
2. **429 冷却**：距 last_429 < COOLDOWN_MIN(20m) ⇒ 只降不升（返回 max(floor, min(cur,cap))）。
3. **防抖**：距 last_change < DWELL_MIN(10m) ⇒ 不动。
4. **饱和锁**：saturation 非空 且 距 last_probe 未过本时段 ⇒ 保持 current（不再 +1 探测）。
5. **爬坡**：无 429 持续 CLEAN_MIN(20m) 且 current<cap ⇒ +1（普通爬坡）。
6. **主动探测（找最优）**：普通爬坡到某值后稳定 DWELL_MIN 且无 saturation ⇒ 试探 +1；
   - 试探后若 PROBE_CONFIRM_MIN(5m) 内 clean ⇒ 采纳 +1，继续；
   - 试探后立刻 429 ⇒ 回落至试探前值，记 `saturation = 试探前值`，锁住。

## 4. 降/暂停（429 命中时）

- 任一 429 ⇒ `current = max(1, current//2)`，进入 COOLDOWN_MIN 冷却。
- 冷却期内**连续**再 429 ⇒ 降 floor(1)，并写 `cooldown_until`（暂停窗口 5-10min，期间 current 保持 floor）。
- 记录 `429_total` + 事件。

## 5. infra 空 patch 标记 + 重跑（防伪）

- 429/quota 导致的空 patch：`predict_one` 已写 `_rate_limited`/`_quota_blocked` + `classification=infra`（能力结论排除）。
- `is_predicted()` 已保证 429-poison 空 patch（empty + usage 缺失/0 token）**不判 predicted**，进重跑。
- 补 `scan_rerun_queue.py`：扫 predictions，把「empty + (_rate_limited|_quota_blocked|零 usage)」汇总成重跑清单；报告单列 infra。
- 报告：429/quota 命中数、并发调整历史、饱和点曲线全部可追（从 events jsonl 生成）。

## 6. 落地分工

| 组件 | 动作 | 状态 |
|:--|:--|:--|
| `adaptive_concurrency.py` | 升级：`--run-tag` per-state 文件 + saturation/probe 状态机 + pause 窗口 | ✅ 已完成 |
| watcher（launch 脚本旁挂） | 轮询 `/tmp/gw_proxy_<run_tag>_arm*.log` 的 429 计数 → `adaptive_concurrency.py record --run-tag` | ✅ `adaptive_429_watcher.py` |
| `run_verified_full.py` | 进程内 `AdaptiveConcurrency.floor` 2→1、读 per-run_tag 起始值 | ✅ floor=1 + `adaptive_starting_n()` |
| `scan_rerun_queue.py` | 生成 infra 重跑队列 | ✅ 通用化 delete_quota_blocked 逻辑 |

## 7. 验证对象

- 当前 deepseek-v4-pro（1213，429 最重）作为首个验证组：记录「当前并发 clean X 分钟 → +1 立刻 429 → 回落记饱和点」的观测证据，证明找到的是**最优**而非震荡偶然值。

## 8. 判据（D 目标）

- 一组 500 题在最优并发下墙钟最短；infra 空 patch（429 污染）占比可控且**全部重跑补齐**；调整历史全程落盘可审计。
