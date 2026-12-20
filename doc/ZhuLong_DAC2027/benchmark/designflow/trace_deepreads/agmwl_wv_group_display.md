# Deepread: 1796201230181_agmwl (chengk @ hfeg0pfn104, mc111, waveform)

## Trace
- skill: waveview-tcl-dev (Custom WaveView / WaveView ACE -ace_no_gui Tcl 脚本开发)
- 198 msgs, 1.6MB messages.json
- user chengk 为 DDR6 read-path ECC 电路做 setup/hold 眼图分析，5 组信号对 g_po1..g_po5

## 用户真实意图 (msg86/msg129/msg175)
1. 5 组信号对，每组 base=带通配层级路径(如 `xi76.xi68.xi_rweccut_w.v(po1<*>)`), ref=单信号(如 `xi76.xi68.v(rdecctoctrli)`)
2. 每个 group 一个 wv 窗口, 命名 group1..group5
3. 每窗口两 panel: 上=单 ref 信号, 下=base 信号组
4. 每窗口两 cursor, 时刻 = out.csv 的 min_setup_at_t1_s / min_hold_at_t3_s
5. msg175 修正: cursor 需跨 panel 同步(原来只在上 panel 移动)

## 真实工具产物
- assistant 写 displayGroups.tcl (proc displayGroups: 读 sig list + fsdb + times csv + save path)
- 生成 groups_display.sx (含 waveview_begin/waveview_end 块, name=groupN, panel, signal, cursor)
- 经 sx_load_session 验证可加载; msg164 修正 out.csv + 清理空 waveview 块

## Reframe 决策 (诚实离线化)
- 真实 trace 用 WaveView Tcl proc + fsdb 波形文件(生产路径, 不可移植)
- reframe 为纯 stdlib Python gen_groups_sx.py: 读 INI group spec + CSV 时刻, 生成结构化 .sx
- 不降级"看图"题(AGENTS §7.4 红线): 本任务本质是 WaveView Tcl 脚本**编写**任务, 不是波形图像读取; 离线化脚本生成器不违反 vision 红线
- check 在隐藏 B 上 subprocess 跑生成器, 解析 .sx 结构(窗口数/命名/panel/cursor time/cursor_link/反硬编码)

## 去重核查
- 全 D shard 无 WaveView .sx group-display 生成类 case (最近似 SweepNetlistTreeProduce/SweepParamTreeGenProduce 是参数扫描树, 不同意图)
- FRESH: agmwl 在 A/B/C/D 4 ledger 均 0 命中

## 自验
- ref solver 在 B 上 check PASS
- 4 negative (empty/print_only/hardcode_a/core_deleted) 全 FAIL = §4.9 三假 + core_deleted 全 FAIL
- 12 断言, judge_layers [L0,L1]
