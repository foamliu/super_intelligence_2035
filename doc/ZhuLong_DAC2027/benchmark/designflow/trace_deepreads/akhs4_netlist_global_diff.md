# trace_deepread: 1796095711328_akhs4 — HSPICE netlist header .GLOBAL diff

- **user/host**: gyzhou @ hfeg0plg99 (brand-new user, 不在任何 shard 台账)
- **mc**: 143; keywords: netlist:333;hspice:25;pyaether:22;cadence:11;aether:5;.spi:3
- **session file**: `/home/gyzhou/.cline/data/sessions/1796095711328_akhs4/1796095711328_akhs4.messages.json` (546KB, 172 msgs)
- **model**: glm-5.3-flash

## 用户意图（3 轮迭代）
1. U#0: 对比 `/proj/ddgoa/V0/workdir/gyzhou/zpower/` 下 2 个文件从 `.GLOBAL` 开始后面的区别，整理成文档，文件名后缀表 DDGOA/DDJOC 两项目。
2. U#87: 改成 3 列表格（net | DDGOA | DDJOC），共有网络优先排前两列 √，仅一侧在对应列 √。
3. U#111/113: 新增仅 zpower（网络含字母 z）对照表，新 md 不覆盖原表。
4. U#119/138: 导出到 workspace 笔记（非可移植，排除）。

## 真实输入
- `netlistHeader_DDGOA` (ddgoa_top/WOWTOP): 1303 全局网络, 23 .GLOBAL 行
- `netlistHeader_DDJOC` (ddjoc_top/LP5TOP): 614 全局网络, 10 .GLOBAL 行
- 共有 298 / 仅 DDGOA 1005 / 仅 DDJOC 316 / 并集 1619
- zpower 子集: DDGOA 1176 / DDJOC 574 / 共有 264

## assistant 交付链
list_allowed_files 找文件 → ask_question 用户给路径 `/proj/ddgoa/V0/workdir/gyzhou/zpower/` → read_files 读两文件 → editor 写 compare_netlist_headers.py（解析 .GLOBAL token→集合对比→md 表，family_of/family_display 归并族名，多轮优化 Far/Near 归并、单成员族显示名、√ 标记）→ run_approved_command 跑脚本 → 验证数字守恒 → U#87 重写为全量 3 列表 → U#111 独立 zpower 脚本 → U#119/138 wscli 上传+创建笔记+拆分表格(2000 单元格限制)。

## 可移植内核（本 case 抽取的）
对比器脚本 `compare_netlist_headers.py <fileA> <fileB> <out_dir>`：解析 .GLOBAL token 集合 → 3 列 md 表（共有→仅A→仅B，各组升序，√ 标记）+ zpower 子集表。L1 script_only，无需真 SPICE。

## 合成
- A (visible): netlistHeader_DDGOA(1300)/DDJOC(615), 共有 300/并集 1615
- B (hidden): netlistHeader_ProjX(900)/ProjY(420), 共有 180/并集 1140, 网络/数量全不同 (anti-hardcode)
- reference: compare_netlist_headers.py; check.py 15 断言; 3 negatives (naive_hardcode/stub_empty/deleted_core) 全 FAIL
- 自验: ref PASS 15/15, negatives 3/3 FAIL, SKIP_RUN infra_fail=0, build_jsonl B 746→747

## 复用提示
- 文件路径: session 是**目录**，messages 文件在目录内同名 `.messages.json`。
- gyzhou 其他 session (akhs4.json mc2) 太小不用。
