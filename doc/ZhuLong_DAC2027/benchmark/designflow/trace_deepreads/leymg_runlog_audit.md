# trace_deepreads/leymg_runlog_audit.md — 1795758548264_leymg (e0039602 @ hfeg0pkn003, mc124)

## trace 概览
- agent=lead, 86 msgs, 2026-11-27 ~ 2026-11-30
- 用户 e0039602 在 hfeg0plg102 上跑自研 `run_whole.py` 流水线，把晶体管级 SPICE
  netlist 标准单元库 (drcoa_stdcellac) 经 LLM 转成 Verilog，再用 xcelium/xrun
  做开关级 + 门级验证。LSF 并行 (bsub, queue=pincheck, parallel=24)，每 cell
  「LLM 转换 → 编译 → xrun 验证」三段，失败 cell 进 AI 修复闭环。
- 多轮对话核心意图：
  - U1 比较两个项目目录 (wellesc 版 vs e0039602 Documents 版) 的差异
  - U2「在调用 LLM 生成的环节，两者有什么明显不同吗」
  - U4「我有什么办法可以把每次思考的输入和输出上下文全拿到」(debug_trace)
  - **U5「刚刚那一波过了 32 个的是哪 5 个没过」** ← 选料子任务
  - U6「我要单独再跑一下这五个，给我命令」
  - U12「请你帮我看看这一次一共跑了几个 cell，跑通了几」
  - U14「prompt 不全...规则怎么都没有了」(debug_trace 缺陷)
  - U15「啥叫确定性转换??」

## 终端日志结构 (parseable ASCII markers)
```
[run_whole] [target] block-list 37 cells -> convert module 37   # or --cells -> module 5
[run_whole]     [submit] <cell>  -> job <jobid>  submit <n>/<total> ... PASS 0, FAIL 0
[run_whole]     [conv-done] <cell>  ok|EXIT  convert <n>/<total>
[run_whole]     [verify] <cell>  PASS|FAIL  elapsed <dur>s | verified <n>/<total>  PASS <p>, FAIL <f>
[run_whole] [stream] all N cells done: FAIL=f, None=n, PASS=p
[run_whole] [pipeline] enter verify-fix phase cells(N): <list>
[run_whole] [fix] (i/N) <cell> verify result=FAIL, enter AI fix loop
```
- EXIT = 转换失败 → 无 [verify] 行 (None 类)
- ok + verify PASS = pass；ok + verify FAIL = fail (进 AI fix)
- 真实日志中文是 GBK-as-Latin1 乱码，parser 须只靠 ASCII 标记

## 造题 (RunLogAuditProduce-001, verification, L1, B档 synthesized)
- 子任务：U5「哪 5 个没过」/ U12「跑了几个通了几」→ 解析 run_whole.py 终端日志
  输出结构化审计 JSON (total / submits / conv_done / verify / stream_summary /
  pipeline_cells / fix_targets / non_pass / pass_cells)
- 与 r1820 SimStatusAuditProduce-001 区别：r1820 解析 sim_logs/<lib>/<cell>/
  result.json **目录树** (结构化 JSON)；本 case 解析 **终端 stdout 日志**
  (非结构化文本 + regex)，输入格式 / 解析逻辑 / 输出结构均不同
- B档 synthesized：真实 37-cell 日志过大且含乱码；synthesized 小日志保留
  完整标记行结构 + ok/EXIT/PASS/FAIL 分类法
- A (可见): 12 cell, block-list, 9 PASS / 1 FAIL / 2 EXIT
- B (隐藏): 10 cell, --cells, 6 PASS / 2 FAIL / 2 EXIT, cell 集 / 分布与 A 不同

## 判分 13 断言
①zip+compile+B exit0+JSON+10顶层键 ②total_cells+target_mode ③submits完整
(cell顺序+job_id int+submit_idx 1..10+首job_id) ④conv_done ok/EXIT拆分+EXIT精确
⑤verify PASS/FAIL cell精确+duration_s正整数 ⑥stream_summary精确 ⑦内部交叉一致
(stream==derived) ⑧non_pass精确+reason映射+排序 ⑨fix_targets精确顺序
⑩pipeline_cells精确+==conv ok ⑪pass_cells精确 ⑫跨输入A守卫(A≠B防硬编码)
⑬3次确定性

## 自验
- ref runlog_audit_ref.py 对 A→total12/block-list/stream{9,1,2}, 对 B→total10/cells/stream{6,2,2} ✓
- check.py 在 judge-layout (g1/g2 + hidden symlink) 下 ref PASS ✓
- 3 negative (empty/print_only/core_del) 在 judge-layout 下全 FAIL ✓
- negative_selftest OK ✓
- SKIP_RUN=1 框架部署干净: attachments=[prompt.txt,task_brief.md,runlog_A.txt] 复制 OK, workdir clean (no check.py/reference/hidden), leak 自检通过 (596 A cases) ✓
