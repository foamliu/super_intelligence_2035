# trace_deepread: 24xwl — VPC task name 重复审计

- session: `1796028100902_24xwl.messages.json` (jason17w@hfeg0pkn004, agent=lead Act mode, 12 msgs/6user/6assist/123KB)
- match_count: 1456 (A-domain keyword density, post-scan fresh from r1862 probe pool on pkn004)
- 选料: r1871 重探 pkn004 post-scan fresh pool (ts>1795000000000), 15 个未 probe 候选 grep A-domain keyword, 24xwl(jason17w 123KB 1456 hits) 最干净聚焦. 已有 19 个 jason17w case (SimBundleComplexityAudit/RunRegrSubmit/PerlRegrSplit...), 本 case 是 VPC task name 查重, 意图不同(查重审计 vs 复杂度/提交流程), 低 dup.

## 用户意图链 (1 条 user, 极聚焦)

- U#1 (msg_mx30rckm, ts=1796028101734): `<user_input mode="act">检查一下这个vpc文件内的task name有同名的吗：/rundata/dscqa/V0/simdir/verilog/leo_yao/verilog.ddr6.dscqa.vps_test/run_new_xrun.vpc</user_input>`

单轮单意图: 查 VPC 文件内 task name 是否同名.

## assistant 工具链 + 交付

1. `read_files` 读 `/rundata/.../run_new_xrun.vpc` (首段 1-472 行)
2. `read_files` 续读 473-1033 行 (文件超 1000 行)
3. `read_files` 续读 975-1033 行 (尾部确认)
4. `editor` 写 `/home/jason17w/check_vpc_dup.py` (Python 查重脚本: 正则 `^\s*name\s*=\s*"(.*)"\s*$` + `case_name`, 逐行扫, `[[tasks]]` 切块, Counter 统计)
5. `run_approved_command` 跑 check_vpc_dup.py

assistant 最终交付 (msg_ZC): 结论表
- 共 78 个 task, 69 个唯一名, 3 个 task name 各重复 4 次:
  - `cmd_ignore_loop_MD_16b_X2P3_11600` ×4 (行 45,84,123,162)
  - `cmd_ignore_loop_MD_8b_A_X2P3_11600` ×4 (行 58,97,136,175)
  - `cmd_ignore_loop_MD_OFF_X2P3_11600` ×4 (行 71,110,149,188)
- `case_name` 同步重复 (name 把第一个 `_MD_` 换 `.MD_` 得 case_name)
- 4 份「名字相同内容不同」variant 分析:
  1. 基础: `-l full_regression_1031`, 无 `--psdr`, `-d "USESDFX POST SS SHORTSIM MD_xx"`
  2. `--psdr`: 加 `--psdr`, 目录仍 `full_regression_1031`
  3. SC1: `--local` 无 `--psdr`, 目录改 `full_regression_1031_SC1`, `-d` 加 `DQSEL_HL`
  4. SC1+psdr: `--psdr` + `full_regression_1031_SC1` + `DQSEL_HL`
- 1+2 份 case 目录相同 → 后处理日志路径会撞
- 建议: 改名区分 `_psdr` / `_SC1` 后缀

## 为何 B 档

真实 `/rundata/dscqa/V0/simdir/verilog/leo_yao/verilog.ddr6.dscqa.vps_test/run_new_xrun.vpc` 生产路径不可沙箱复现 (1078 行 VPC + /proj/dscqa 工具链). 但查重核心逻辑清晰可复用: 解析 `[[tasks]]` 块 + 提取 name/case_name/run_cmd + 行号 + 按 run_cmd 抽 variant signature (psdr/outdir/defines/corner/seq/mode) 区分同名异配 + 重复组归因. 抽成自包含 VPC bundle (A 集 visible 20 task 17 unique 2 dup 组 / B 雐藏 18 task 12 unique 3 dup 组, 每维不同).

## 合成要点

- A 集: 15 unique + scan_chain_integ x3 (base/psdr/SC1) + read_write_basic_OFF x2 (base/psdr) = 20 task, 17 unique, 2 dup 组
- B 集: 9 unique + mpr_read x4 (base/psdr/SC1/SC1+psdr) + write_leveling x2 + gate_train x3 (base/SC1/SC1+psdr) = 18 task, 12 unique, 3 dup 组
- variant signature 6 字段: psdr(--psdr) + outdir(-l) + defines(-d sorted tokens) + corner(-b) + seq(-sr) + mode(-o)
- check.py 13 断言数据驱动 (独立 re-parse 隐藏 B 计算 expected) + 反硬编码随机化闸门 (注入 K=3..7 额外 [[tasks]] 复用 dup 组 name + 全新 variant, 必须 count==基线+K 且 >=K 新 signature) + 4 negative 全 FAIL
- 核心巧思 = 数据驱动重复组归因 + variant signature 区分同名异配 + 随机 K 注入击穿 hardcode-A/noop-print/delete-core
