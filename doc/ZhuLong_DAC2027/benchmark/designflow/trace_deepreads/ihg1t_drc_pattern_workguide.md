# trace_deepread 1796023656749_ihg1t — xxchen DRC pattern tool workguide 开发

- **session**: `1796023656749_ihg1t` (xxchen @ hfeg0plg09, mc=0 不在扫描 summary, 2026-11-30 新建)
- **domain**: physical_verify (DRC pattern tool 开发; 关键词扫描未命中因 session 在 summary 之后创建)
- **trace size**: 1084 msgs, 2.3 MB messages.json (过大, 本轮仅深读, DEBT 1 deepread)
- **真实用户意图**: 为 DRC pattern tool (drcpv_develop v0.7) 开发「新建 function」工作指引(workguide)系统——用户希望以现有 case NCH_W_001_00 的 workflow.html 为模板, 用占位变量 ($ruleID/$functionName/$time) 参数化, 实现表单打开/JSON数据加载/Agent回填, 并增加相似 function 检测功能。
- **用户流 (关键 user_input)**:
  - MSG 0: brainstorming 新建 function 模板
  - MSG 140: 回复 5 个设计问题 (全选 A), 要求写 spec
  - MSG 517: 以 NCH_W_001_00 的 HTML 为模板, copy 即可用
  - MSG 537: 自顶向下重来——存模板→占位变量替换→流程步骤修改
  - MSG 603: 表单按钮逻辑 (无表单→创建+打开, 有表单→打开+加载JSON)
  - MSG 649: 调整——默认表单已创建, 只需打开+加载
  - MSG 676: 两个 HTML 内容不一致的调试
  - MSG 726: Agent 注入回 HTML 方案
  - MSG 852: 回填方案定稿——人看 HTML+data, Agent 看保存的 JSON
  - MSG 996: 增加「相似 function 检测」按钮, 调 subAgent 生成报告
- **agent 工作流**: list_allowed_files → read_files (HTML/Python/JSON) → editor 改 HTML/Python → run_approved_command 跑脚本 → 产出自模板化的 workguide HTML + Python 后端。
- **可铸造子任务 (待下轮合成)**:
  1. DRC workguide HTML 模板参数化 CLI (读模板 HTML + 变量映射 → 生成实例化 workflow.html) — L1 纯标准库
  2. workguide 表单 JSON 加载/回填工具 (读 JSON data → 注入 HTML 占位 → 输出带数据的 HTML) — L1
- **r1694 深读补充（agent 产出文件结构）**: 真实 workspace `/home/xxchen/workspace/DRC_pattern_tool/0.7/drcpv_develop`。workguide 系统核心文件：`workguide/template/new_create_function/workflow.html`（占位符 `__RUN_ID__`/`__FUNCTION__`/`__RULE_ID__`/`__CREATE_TIME__`/`__UPDATE_TIME__`/`__DOWNLOAD_DIR__`）、`workguide/template/_base.js`（表单渲染/收集/buildJson/save/copyForAgent，产出 `kind=workguide/response` schema_version=1 的 JSON：route{skill,workflow,stages,gates,authority}+task_input+open_questions[{q,a,answered}]+unanswered_count+guide_html+user_note）、`workguide/gen_guide.py`（模板实例化：内联 _base.js + 替换 __DOWNLOAD_DIR__ + 注入 guide_html）、`workguide/read_guide.py`（读 JSON → ROUTE/INPUT/OPEN/NEXT 简报 + schema 校验 + unanswered_count 一致性核对）。实例：`workguide_runs/NCH_W_001_00/`（manifest.json + data/guide.json + 多阶段 HTML）。
- **合成 case（r1694 已交付）**: `EDA-Eval-DesignFlow-WgResponseBrief-001` — 取 MSG 852 定稿的 agent 侧回填方案（Agent 看保存的 JSON）。SUT 写 `wg_brief.py` CLI 读 workguide/response JSON 打印 ROUTE/INPUT/OPEN QUESTIONS/NEXT 四段简报 + schema 校验(0/2/3 退出码) + unanswered_count 一致性警告。check 15 条断言（含 3 种非法/缺失 B、--stdin、反硬编 debug≠create 提示、随机子集逐题标记核对）。L1 LIVE-NA judge=[L0,L1]。参考解=faithful 重实现 read_guide.py。
- **桩体检 / live 判定**: L1 (offline Python 处理 JSON). 不依赖真实 EDA 工具产物 → LIVE-NA (保持 [L0,L1])
- **case**: EDA-Eval-DesignFlow-WgResponseBrief-001 (已交付, r1694)
- **trace_source**: {user: "xxchen", host: "hfeg0plg09", session_file: "1796023656749_ihg1t.messages.json", match_count: 0, real_task_summary: "DRC pattern tool workguide 新建function模板系统开发(HTML模板参数化+表单JSON加载/回填+相似function检测)"}
