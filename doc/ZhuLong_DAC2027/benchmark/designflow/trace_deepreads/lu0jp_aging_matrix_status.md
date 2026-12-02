# Deepread — lu0jp (tongfanl@hfeg0plg99, mc28, netlist:1299)

## Session
- 1795397018269_lu0jp.messages.json, 94 msgs, 440KB, dict 格式 (dir 嵌套 `/home/tongfanl/.cline/data/sessions/<sid>/<sid>.messages.json`)
- FRESH (4-shard ledger col1 交叉过滤确认, 全 ledger 无命中)
- D-pure: netlist:1299 主导 (aging sim 文件夹下 primesim.* 子目录的 netlist 关键词命中)

## 真实用户意图
tongfanl 在 DSCQA aging 仿真项目里, 用 skill `Aging_sim_Progress` 批量检查 MatrixRun 下多个 aging 文件夹的 job 状态. skill 触发命令 + 用户后续追问:
- msg0: skill 触发 "检查下Aging仿真的进度"
- msg76: "有啥困难吗？怎么执行的这么慢？"
- msg78: "你的表格不完整，重新看下/home/tongfanl/aging_path文件"
- msg82: "再看下"
- msg87: skill 再次触发 (aging_path 可能改了)

## skill 核心机制 (Aging_sim_Progress)
- 工具: `/home/tongfanl/bmatrix_tf` (Perl), 逐文件夹独立跑, 选项 -E(Exited)/-D(Pending)/-K(Unknown)/-R(Running)/-A(全部)/-i<dir>/-np N
- 每个 MatrixRun 文件夹下有多个 `primesim.*` 子目录 = job
- 只读依赖: 每个 job 子目录的 `bsub.log`(解析 Job id) + `si.out`/`input.out`/`stress.out`/`post.out`(判运行阶段) + LSF `bjobs`
- 状态归类: Pass/Fail=Done(已结束), Running(运行中), Pending(排队), Exited(异常退出), Unknown(无 bsub.log/无法判定)
- **三条红线**:
  1. 绝不要 `-i dir1 dir2` 一次传多文件夹 (按子目录 basename 去重覆盖, 结果错误)
  2. 逐文件夹独立跑 (cd 进文件夹不带 -i, 或每次 -i 只传一个)
  3. subprocess 调用时 `cwd=` 不更新 `$ENV{PWD}`, 必须显式传 `env["PWD"]=文件夹路径`
- 范围红线: 严格只统计 aging_path 文件里写明的文件夹, 逐条核对 basename, 其余一律不报
- 输出: 表格列 文件夹/Exited/Pending/Unknown/状态标记 + 明确哪些文件夹完全干净

## agent 行为
- 写辅助脚本逐文件夹独立跑 `bmatrix_tf -A`, 并发→SIGKILL→改串行+断点续跑+边跑边写盘
- 超大夹 HTOL_1008hr_step2_blsrs_2 用 bjobs 快速法 (遍历 primesim.*/bsub.log 取 job id → bjobs -w 分类)
- 最终出 31 文件夹逐夹状态表 (Pass/Fail/Running/Pending/Exited/Unknown 计数)

## Reframe 评估
- **L1-offline 可行且有牙**: 把 `bmatrix_tf` 的状态判定逻辑 reframe 成纯 stdlib 解析器 — 读 aging_path 文件夹清单 + matrix_root 目录, 逐文件夹遍历 primesim.* 子目录, 按 bsub.log + si.out/input.out/post.out 内容分类 job 状态, 聚合 per-folder 计数, 输出结构化 JSON
- **真跑 L2.live 不可行**: bmatrix_tf 是 CXMT 内部 Perl 工具, .75 沙盒没有; bjobs/LSF 也没有. 无法真跑
- **牙的来源**:
  1. 状态分类正确性 (6 种状态各自判据 + 优先级: Exited > post.out Pass/Fail > Running > Pending > Unknown)
  2. **cross-folder dedup 陷阱**: 两文件夹有同名 primesim.* 但不同状态, 必须逐文件夹独立计数 (红线 #1), 合并解析器会去重出错
  3. **aging_path 范围陷阱**: matrix_root 里有 aging_path 之外的文件夹, 必须不报 (范围红线)
  4. **input.out vs si.out**: Running 判据含 input.out (不只 si.out), 候选若只认 si.out 会把 input.out-only 的 Running 误判 Pending
  5. **Exited 优先级**: bsub.log 含 Exited + post.out 含 PASS → 必须判 Exited (不判 Pass)
  6. 缺失文件夹/空文件夹/all-Unknown 边界
- hidden B 用完全不同的文件夹名/job id/状态分布, A 硬编码字面量打不掉 B

## 与既有 D case 区别
- ErrPinDriverChainTraceProduce-001: 层次 Verilog 网表 pin→signal 驱动链追溯 (无 sim job 状态解析)
- NetlistStructureGraphProduce-001 / NetlistInstHierTrace-001: 网表结构图/实例层次 (无 job 状态/文件夹聚合)
- 本案: sim 文件夹批量 job 状态分类 + per-folder 聚合 + 范围/dedup/优先级陷阱; 判定对象/算法/输出 schema 全不同, 不构成重复
