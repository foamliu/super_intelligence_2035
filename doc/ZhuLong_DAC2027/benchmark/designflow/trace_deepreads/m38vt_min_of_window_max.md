# 深读 m38vt — krisluo FzCPSelX16 FineSim .mt0 min-of-window-max

## trace 溯源
- session: 1795762889730_m38vt.messages.json
- user: krisluo @ hfeg0pkn002 (10.129.2.11) / hfeg0plg96 (10.129.8.228)
- mc=116, keywords: schematic:596 / cmos:596 / netlist:4 / pex:3 → D-pure (schematic_netlist/waveform)
- 166 msgs, 1.03MB, dict 格式 (version/messages/system_prompt)

## 用户真实意图
krisluo 对 schematic `ddgoa_cmos_digital_FzCPSelX16_schematic_ALPS` 跑 FineSim 仿真,
每个 pattern(run) 产出 `match.mt0` 测量文件。他要算一个时序指标 **「每个窗口最大值的最小值」(min-of-window-max)**:

1. 64 个 5ns 窗口 (w1~w64, 对应地址 CA<9:4>=0~63)
2. 参考边 = CA 上升沿 (CA_BITS=[9,8,7,6,5,4], 过 0.5*pvcc, 窗口内第1次上升)
3. 被测边 = RedCP 上升沿 (RED_BITS=[0,1,2,3,4]), 可选 +下降沿(--both)
4. delay = t(redcp) − t(ca), CA 与 RedCP 须落在同一 5ns 窗口 (±0.2ns 容差)
5. 每个窗口内所有有效组合 delay 取 **最大** → 64 个「窗口最大 delay」
6. 再在 64 个窗口最大值里取 **最小** → 该 run 的 min-of-window-max
7. MIN_PS=350 过滤: delay < 350ps 视为毛刺/伪延时, 剔除

agent 写了 `find_min_of_window_max.py` (310行) + `make_pattern_table.py`, 跑通 train1296/384/1000/train_new(784组).

## .mt0 格式 (从 agent parse_mt0 逆推)
- 行首 `$`/`.` 跳过 (注释/头)
- 第一行含 `t_(ca|redcp)\d+(_f)?_w\d+` token → names 行
- 之后所有 token 为值 (秒为单位, 或 "failed"/"not_found" 等失败标记)
- NAME_RE = `^t_(ca|redcp)(\d+)(_f)?_w(\d+)$`
- names 与 values 位置对齐 zip

## reframe
- 任务: 给 FineSim `.mt0` 测量文件, 写 `mt0_min_win_max.py` 解析并计算 min-of-window-max, 输出结构化 JSON 报告
- L1-offline 纯 stdlib (无 EDA 工具依赖, 无 --both, 仅上升沿, 同 train1296 measures.inc 口径)
- A(可见): mt0_A.mt0 + task_brief.md (含完整算法规格)
- B(hidden): B_primary.mt0 / B_filter.mt0 / B_anti.mt0 — 不同窗口集/数值, 测 MIN_PS 过滤+容差+空窗口
- check.py 跑 candidate 于 3 个 B 文件, 断言 JSON 字段精确值

## 与既有 D case 区别
- Mt0SpecCheckProduce-001: finesim .mt0 多角 duty/trtf **合规阈值**判定 (角×指标布尔 PASS/FAIL)
- 本案: .mt0 **min-of-window-max 几何指标计算** (窗口聚合 max→min, 无角概念, 输出连续数值+per-window 明细)
- 输入格式相同(.mt0)但判定对象/算法/输出 schema 全不同, 不构成重复
