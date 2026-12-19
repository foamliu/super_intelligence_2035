# Deepread: 1795758514305_rq7g2 — CXMTAutoTMScan RecursionError + notFound dedup fix

- trace: `1795758514305_rq7g2.messages.json` (zixuguo @ hfeg0pkn005 / 10.129.2.14, mc175, 228 msgs / 1.7MB)
- domain: physical_verify (pyAether schematic net-trace / TM-scan)
- kw: pyaether:879;dbget:452;lvs:385;rtl:86;schematic:85;aether:66;cmos:63;netlist:51
- session path (.75 ssh): `/home/zixuguo/.cline/data/sessions/1795758514305_rq7g2/1795758514305_rq7g2.messages.json`
- uploads (real attachments): `CXMTAutoTMScan_V19.py` (1187 lines, broken), `CXMTAutoTMScan_V16.py` (1213 lines, older working)
- both uploads scp'd to .75 workdir `shardC-r1853` as V19.py / V16.py (also re-fetchable from host)

## User real task (trace-faithful)
zixuguo 维护 CXMT AutoTM-Scan pyAether 脚本 `CXMTAutoTMScan_V19.py`（在 Aether 里跑 schematic 层次化 net-trace，找 test-mode 信号的有效 module+port）。V19 跑时抛 `RecursionError: maximum recursion depth exceeded`（traceback 顶在 `CXMTseGetCmModuleAndPort_loop` line 757，根因 pyAether pyaedb 的 hash→str→_hasPyAetherLic 自递归 + loop 在环状 net 上无限递归）。用户原话要点：
- msg0: 贴 V19 + 报 RecursionError
- msg92: 贴 V16「这一版就没这个问题」（V16 没有 _visited_sigs 机制但用户加了 floating 标记）
- msg102: 「我加那几行是为了加上一个 floating 的标记，用户要求把 notFound 的 net 情况细分，不能直接删除，有修复的办法吗」
- msg166: 「第二次进入 (CellA, cm0_ts_IsmSel<0>) ← sigB 绕回来的 → 发现已在 _visited_sigs 中 → 直接 return 什么都不做，将直接 return 变为 print 具体是哪根 net」
- msg172: bug 报告「cm1_ag_VpgintcoreOpenGlbFBBG 既找到生效 module 又报 notFound_no_connect，为啥」
- msg206: 明确要的修法 `has_real_data = any(not str(info).startswith("notFound") for info in resultInfoList); if has_real_data and str(resultInfo).startswith("notFound"): continue`
- 多轮要求完整版、缩进修复、确认逻辑、最终版

## V19 三个 bug（已读源码确认）
1. **环检测未全路径传播 `_visited_sigs`** — `CXMTseGetCmModuleAndPort_loop` (L751) 已有 `_visited_sigs` set + guard (L755-761)，但若干递归调用点没把 `_visited_sigs=_visited_sigs` 传下去：
   - L704（外层 `CXMTseGetCmModuleAndPort` 的入口调用）— 入口可不传（默认 None 重建），OK
   - **L820**（down-branch inst 递归）— ❌ 没传 → 该分支遇环时 visited set 重置 → 无限递归
   - **L1021**（deep down-branch 递归）— ❌ 没传
   - L869/L923/L960/L995 — ✅ 传了
   修法：把 L820 / L1021（及任何 loop body 内的递归调用）都加 `_visited_sigs=_visited_sigs`
2. **guard 静默 return 不打印** — L759-760 `if cell_sig_key in _visited_sigs: return` 用户要求改成先 print 具体哪根 net 再 return（msg166）
3. **notFound 覆盖真实数据** — 结果写入循环（L724-735 区域）里，`has_no_connect` 时 L1030 `result_table[num][hierNetPath] = ["notFound_no_connect"]` 会覆盖已找到的真实 module；且写入时没去重。用户要的修法（msg206）：在写入循环加 `has_real_data = any(not str(info).startswith("notFound") for info in resultInfoList); if has_real_data and str(resultInfo).startswith("notFound"): continue`

## 合成计划（下轮交付，DEBT）
- task_id: `EDA-Eval-DesignFlow-CxmtTmscanRecurFix-001`
- domain: physical_verify, judge_layers: [L0, L1] (LIVE-NA — 全量跑需真 pyAether schematic，r1292 先例沙盒缺 API → L1-boundary)
- attachments: `CXMTAutoTMScan_V19.py`（真实 V19，1187 行）
- prompt: 真实场景（zixuguo / CXMT AutoTMScan / RecursionError / floating 标记不能删 / msg166 print net / msg206 has_real_data dedup），交付 `CXMTAutoTMScan_V19_fixed.py`
- check() L1 结构化 AST + py_compile + 可选 mock 跑：
  - ① py_compile 通过
  - ② AST: loop body 内所有对 `CXMTseGetCmModuleAndPort_loop` 的递归调用都传 `_visited_sigs`（V19 有 2 处漏传 → 修后应 0 处漏传）
  - ③ AST/text: guard `if cell_sig_key in _visited_sigs:` 与 `return` 之间存在 print(netName)（用户明确要）
  - ④ AST/text: 存在 `has_real_data = any(not str(info).startswith("notFound") for info in resultInfoList)` 且 `if has_real_data and str(resultInfo).startswith("notFound"): continue`
  - ⑤ floating 标记逻辑保留（"notFound_floating" 字面量仍在）
  - ⑥ 核心函数名 `CXMTseGetCmModuleAndPort_loop` 仍在
  - ⑦ 反硬编码 A：候选与 V19 字节不同（确实改了）
  - ⑧ 可选 runnable：mock `ae` 模块建 2-cell 环图 import 候选调 loop，断言无 RecursionError + cycle print（mock 复杂，若时间不足则靠 ②-④ 结构闸门）
- hidden-B：结构化 judge 下，B = 不同的环图 mock 配置（3-cell 环 + 混合 real+notFound 数据）跑候选 loop；若纯结构 judge 则 B 体现为对 V19 做不同 patch 形态的断言集
- negative: naive_stub（只加注释不改逻辑）/ silent_return_stub（guard return 不 print）/ partial_dedup_stub（只修 dedup 不修 _visited_sigs 传播）/ drop_floating_stub（删 floating 标记换取消除递归）全 FAIL

## DEBT
- 1 deepread 未合成（rq7g2），下轮直接交付 case（笔记已完备，V19/V16 可从 host 10.129.2.14 重 scp 或从 .75 workdir shardC-r1853 取）
- 预计下轮合成 ~25 min（ref 解直接对 V19 应用 3 fix，check.py AST 闸门为主）
