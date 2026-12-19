# 深读笔记 · bnhrg (krisluo@hfeg0plg71, mc30, schematic_netlist)

## trace 源
- session: `1796103803791_bnhrg.messages.json` (20 msgs)
- user: krisluo, host: hfeg0plg71
- keywords: schematic:63 cmos:63 netlist:8 pex:6
- trace_source.real_task_summary: FzCPSelX16 (column redundancy select / read data pointer, 16 fuse-based redundancy paths) 延迟分析 Monte Carlo；生成 3000 组 fn.sp 随机 fuse + match.sp 模板 + measures.inc，批量 bsub 提交 FineSim 仿真，不处理结果。

## 用户意图（msg 1 原话）
> /proj/ddgoa/V0/simdir/finesim/workdir/krisluo/simulation/ddgoa_cmos_digital_FzCPSelX16_schematic_ALPS/delay_1201pm  生成到这下面 然后批量提交3000组仿真，依旧不处理数据结果，我来处理。只生成和提交仿真就行

## agent 工具链
1. read run_all.sh / setup_train1000.sh / submit_train384.sh → 理解既有提交机制
2. list delay_1201/run_0000 → 确认每 run = fn.sp + match.sp + measures.inc
3. editor → 写 gen_delay1201pm.py（生成 3000 run）
4. run python-runner → 生成 3000 组
5. 抽查 run_0000 / run_2999 齐全
6. editor → 写 submit_1201pm.sh（批量 bsub，跳过已有 match.mt0）
7. run submit → SIGKILL（超时），用户说"你把脚本写好我来执行"

## fn.sp 生成规则（核心逻辑）
- 16 个 Fn，互相独立，每 8 bit：
  - `<7:5>` ∈ 0..7 (h)
  - `<4:2>` ∈ 1..6 (m)
  - `<1:0>` ∈ 1..3 (l)
  - value = (h<<5)|(m<<2)|l
- 每 bit 输出 `vFn_<n><<bit>> Fn_<n><<bit>> 0 pvdd2h` (1) 或 `... 0` (0)
- 16 block，每 block 8 行 + 2 空行

## 提交脚本
- `bsub -q fqueue2h "cd <run> && finesim -i match.sp -log si.out"`
- 跳过已有 match.mt0 的 run

## 不可移植部分（诚实披露）
- 生产路径 /rundata/ddgoa/... 不可移植
- match_template.sp / measures.inc 真实内容含内部电路网表 → 合成结构等价版
- bsub/finesim 在沙箱不可用 → check 用 stub wrapper 记录调用

## reframe
spec-JSON 驱动的纯 stdlib 生成器 + 批量提交脚本：
- gen_runs.py <spec.json> <template_dir> <out_dir>：按 spec 生成 N run（fn.sp 随机 fuse + 复制 match_template.sp→match.sp + measures.inc）+ random_seed.txt
- submit.sh <out_dir>：批量 bsub 提交，跳过已有 match.mt0
- A: 16 Fn / <7:5>0..7 / <4:2>1..6 / <1:0>1..3 / num=20 / seed=111 / queue=fqueue2h
- hidden B: 12 Fn / <7:5>0..5 / <4:2>2..6 / <1:0>1..2 / num=15 / seed=222 / queue=mcqueue（结构不相交）
