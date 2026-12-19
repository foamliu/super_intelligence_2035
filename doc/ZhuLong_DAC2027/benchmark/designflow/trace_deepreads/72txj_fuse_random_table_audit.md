# trace deepread: 1795743371562_72txj (sfeng @ hfeg0plg73, mc=83)

- 真实用户: sfeng
- host: hfeg0plg73 (10.129.8.111) / 实际文件在 hfeg0pkn005 (10.129.2.14)
- session: 1795743371562_72txj.messages.json (483KB, 73 msgs, 2026-12-01)
- keywords: verilog:1340; analog:13; cmos:10; netlist:9; lvs:2
- domain: verification (LPDDR5X/6 option-fuse 仿真回归分析)

## 三段用户意图

### 段1 (msg0-28): tm_fuse_random_table0* 分析
> 分析 /rundata/dejoa/V0/simdir/verilog/sfeng/lp6_final/Regressions/ 目录下的
> tm_fuse_random_table0* 两个文件，逐步分析这个做了什么事，每一步都需要有力的证据

agent: list_allowed_files → 找到 `tm_fuse_random_table0.inc` (111B) + `tm_fuse_random_table0.run` (1689B)；
follow `include 链 → `gen_random_file_inc.v` (41KB 生成器+typedef) + `OptionFuse_random_table/`:
- `blown_table0_inc.sv` (684KB, 13024 行, 6512 push_back)
- `check_default_table0_inc.sv` (1.7MB, 32560 行, 6512 if-check)
- `check_table0_inc.sv` (1.7MB, 32560 行, 6512 if-check)
count_fuse.py 计数确认 blown 6512 push_back / check_default 6512 if / check 6512 if。

结论: LPDDR5X/6 选项熔丝(option-fuse)随机熔化自检测试，归属 basiccheck 回归。table0 是 10 张随机表(table0~table9)里第 0 张。6 步: ① 配 TM 时序禁上电自动校准 ② 上电前验证所有 option 熔丝信号默认 0 ③ 上电进测试模式 ④ 按 random table 把 6512 根 option 熔丝一根根烧断 ⑤ 烧完逐一读回验证 0→1 ⑥ 全程关 DUT-vs-reference 自动比较(随机烧 model 必对不上)。

(用户中途 "it seems like you haven't done your answer" → agent 补完整。)

### 段2 (msg29-68): tm_fuse.run 多 task 分析
> 再看下同目录下的 tm_fuse.run 文件，文件内调用了多个 task, 分下每一步做了什么，目的是什么

agent: 读 tm_fuse.run，定位 17 个 TM_Fs* task 定义在 `patterns/cmds_testmode/cmds_alltestmodes/tm_*.v` (16) + `cmds_fuse/tm_pprblownbitsel.v` (1)。统一模板: 随机化 row/bank/bg/col → Active/Write/Read 预充 → Enable_TM → test-mode 选项 → 随机流量 → 退出 TM。逐 task 表格化配置。

### 段3 (msg69-72): TM_FuseRow.v 解析
> 解析 /proj/.../cmds_fuse/TM_FuseRow.v 文件内容

agent: 读 217 行。`task TM_FuseRow(integer entry_mode=0, integer BNK=0)` 行熔丝(冗余行 RWL)修复测试: 加载 bank 行熔丝地址表 → 随机生成行地址 → 测试模式烧录 → 使能行修复 → 期望读验证。`parameter B1_RR_TMUM=124` (一 bank 124 个行熔丝资源，一资源承 2 条 RWL)。

## 选段造题
选 **段1** 造题 (最自包含 + 有明确数字证据 6512/13024/32560 + 6 步序列):
- 真实 /rundata/dejoa 生产路径不可沙箱复现 → 抽成可复用 CLI
  `fuse_random_table_audit.py <bundle_root>` → 18 键 JSON
- A 集 visible 忠实复刻 trace (table0, 6512 pushbacks, 13024/32560 行, basiccheck, 10 tables, 6 TM 步骤)
- B 集隐藏 table5 (4280 pushbacks, 8566/21406 行, optionfuse_regr, 8 tables, 5 步骤)，每维不同
- 16 断言数据驱动(check 自带独立 parser 在隐藏 B 上复算 expected 逐字段比对)
  + 反硬编码注入闸门(向 B 副本 blown_table 追加 K=3..7 行 push_back，
    候选必须动态报 pushbacks==基线+K 而 check_ifs 不变且 parity 翻转 False)
  + 4 negative(empty/noop_print/hardcode_a/delete_core) 全 FAIL
- domain=verification, L1 synthesized, task_id=FuseRandomTableAuditProduce-001

## 其它
- 段2/段3 可作后续 case 候选 (tm_fuse.run 17-task 模板分析 / TM_FuseRow 行修复解析)，但段1 已足够。
- session 含 search_codebase 超时、SIGKILL (broad find walk) 等 agent 挫折，不影响段1 造题。
