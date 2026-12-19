# daily_A 2026-12-11 r2221 — AUDIT-SELF 2case + 选料 (.75 infra timeout 降级轮)

## 本轮成果

### P0 forge-fix
- GET /api/fixing shard A=0 ✅ (仅 1 case 为 shard C 非本线)
- P0 清空, 回到原工作流

### .75 infra timeout (铁律2 降级)
- eda_flow MCP 全线 timeout: open_session / run_commands / close_session 均 600s timeout
- timeout 前成功跑 1 次 run_commands(A-domain candidate filter on scan 20261210_083538)
- 后续 SSH deepread (otncg trace 787KB) 命中 Python JSON parse on remote → sandbox 挂死
- 按 infra 纪律降级: case-making 跳过, 下轮重试, 🚫 不写成能力结论

### 选料 (timeout 前完成)
- A-domain filter: mc>=10, 排 C-domain keywords (drc/calibre/virtuoso/schematic/spectre/gds/pex/lvs)
- 得 3 fresh 候选 (未在 4-shard ledger 中):
  1. **otncg** (1793756736642_otncg) — e0019581@hfeg0plg49 — mc182 — verilog:233;systemverilog:1 (digital)
  2. qgobo (1796376830949_qgobo) — e0021050@hfeg0pkn005 — mc94 — rtl:347;verilog:33;synthesis:6 (digital)
  3. y052o (1796124068217_y052o) — e0021050@hfeg0pkn005 — mc89 — rtl:391;verilog:56 (digital)
- claim otncg (e0019581/hfeg0plg49, mc=182, digital) — 留下轮深读
- trace 路径: /home/e0019581/.cline/data/sessions/1793756736642_otncg/1793756736642_otncg.messages.json (787KB)

### AUDIT-SELF 2 case (infra 降级后并行完成)
1. **CrcErrBitDiag-001** (digital, L1, k=14) = **S3**
   - 诊断逻辑 + 分类规则全规格化预喂: DQ 重排 D[24n+j]=dq[n][j] / pad 段 / CRC 嵌入 crc[i]→DQ5 UI(16+i) / 注错 $urandom_range / dqmode→valid_crc_bit_range / classification(clean/single/multi) 全在 prompt 给出
   - 任务缩水为「按规格实现解析器」, 非真实诊断推理
   - 不构成 S2: 6×24 bit 矩阵重排 + diff_bits 集合计算 + hidden-B k=14 跨输入守卫 (DQ 重排在通用数据位验证 + pad all_zero + expected_crc + is_single_bit_error + classification)
   - 不阻塞, 不修

2. **DftTestmaxLaunchFlow-001** (eda_other, L1+L2, k=21) = **S3**
   - 题面过薄 (353字): 用户 2 句 + 括号说明列输出文件名
   - check.py 21 断言期望的具体名未在 prompt/spec/demo 给出:
     - alias dft/tmax/go_dft (go_dft 非标准约定)
     - 函数 run_dft_compile/run_atpg/run_simulation
     - 子命令 all/check/dft_only/atpg_only/simulate
     - 彩色 print_ok/print_warn/print_err/print_header
   - spec_a.json 提供 testmax_home/vcs_home 等值可推导 env var; demo 项目提供 DFT 流程结构
   - 不构成 S2: spec 值可推导 + 输出文件名列出 + DFT 流程可推导 + hidden-B 通用化
   - 不阻塞, 不修; 建议升级时在 task_brief 补期望名

### 累计审计进度
- 14/108 抽查 · S1=1(retired) · S2=0 · S3=5(观察项) · OK=8

## 纪律
- 0 碰 jsonl / 别 shard / 降断言 / 删条件
- .75 infra timeout 按铁律2 记 infra 降级, 🚫 不写成能力结论
- shared-tree hazard: 3+ 并发 A session 活跃, 仅提交 MEMORY_A + audit report
