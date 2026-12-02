# 72txj — tm_fuse run-script + TM_* task audit (verification, A-domain)

## trace
- session: `1795743371562_72txj.messages.json`, sfeng@hfeg0plg73, mc83, 73 msgs / 483KB
- agent: zhulong lead, Act mode
- 3 user asks (single intent cluster: verilog testmode regression script + task analysis):
  1. 分析 `Regressions/tm_fuse_random_table0.{inc,run}` 逐步做了什么 + 证据
  2. 再看 `Regressions/tm_fuse.run`，文件内调用了多个 task，分析每步做什么/目的
  3. 解析 `patterns/.../cmds_fuse/TM_FuseRow.v` 文件内容

## what agent found
### tm_fuse_random_table0 (random option-fuse blown self-test, basiccheck regression)
- `.inc` (111B): only `` `include "patterns/cmds_testmode/cmds_fuse/gen_random_file_inc.v" `` → brings in `typedef struct packed {bit[4:0] gate; bit[4:0] fba; bit[1:0] set; bit[3:0] region; bit[4:0] fa_bit;} type_fuse_info1;` (fuse physical address coord)
- `.run` (1689B): `regression_name="basiccheck"; Config_Timing(TS_TM,T_MIN,T_MIN,50); cmdtcal.timingcal="none";` verify default 0 → PowerUp → enter TM → blow 6512 option fuses (from `blown_table0_inc.sv`, 13024 lines / 6512 push_back) → verify activated (check_table0_inc.sv, 32560 lines / 6512 checks) → check_default_table0_inc.sv (6512 checks). compare_disable + model_compare_disable. table0 = 1 of 10 random tables.
### tm_fuse.run (seff_fuse regression, sequential TM_Fs* task driver)
- top config: `Config_Timing(TS_1600,T_MIN,T_MIN,50); PowerUp(); regression_name="seff_fuse"; compare_disable("all"); model_compare_disable("all"); cmdtcal.timingcal="auto"; randgencas=1'b1; randwrerr_en=0; randwrdqerr=-1; errforcebit=-1; arrayset=1'b0;`
- begin block: 17 sequential `TM_Fs*` task calls, each = enter testmode → load fuse option → random R/W traffic → exit. Tasks defined in `patterns/cmds_testmode/cmds_alltestmodes/tm_*.v` (+ `cmds_fuse/tm_pprblownbitsel.v`).
### TM_FuseRow.v (217 lines, row-fuse redundancy repair test task)
- `task TM_FuseRow(integer entry_mode=0, integer BNK=0);` `parameter B1_RR_TMUM=124;` (124 row-fuse resources/bank, each=2 RWL)
- segments: load bank row-fuse address table (row_fuse_sc0/sc1_table) → bg=BNK/4 ba=BNK%4 → gen 124 random row addrs (`rand_addr[0..16383]` shuffle, enable_bit=!rand_addr[j][5]) → baseline Write/Read → set 6400 speed + compare_disable → blow row fuses via DutRAMap → enable row repair → verify.

## case design (B-d synthesized)
- 真实 `/rundata/dejoa/.../lp6_final/` 生产路径不可沙箱复现(NFS + 专有 DRAM verilog testmode 树 + 17 task 文件分布 cmds_alltestmodes/ + cmds_fuse/). 意图核心清晰可复用: 对一个 verilog testmode `.run` 回归脚本 + 它调用的 `TM_*.v` task 定义文件做静态结构审计.
- deliverable: CLI `tm_run_audit.py <bundle_root> <out_json>` 解析 bundle:
  - 找 `.run` 文件 → regression_name / Config_Timing 参数 / PowerUp / compare_disable / model_compare_disable / cmdtcal.timingcal / randgencas / randwrerr_en / randwrdqerr / errforcebit / arrayset
  - begin 块 TM_* task 调用有序列表 + count
  - 每个 task 定位定义文件 → task 签名(params+default) / parameter 常量 / bank_map(bg=BNK/4,ba=BNK%4) / table_refs(row_fuse_sc0/sc1_table) / loop_bounds / line_count / purpose
  - summary(resolved/unresolved/unique)
- A=seff_fuse 6 tasks(TM_FuseSAhigh/TM_FsGate2Vss/TM_FsGtnoff/TM_FsHandSplit/TM_FuseDisReadDischargeThin/TM_FuseDisVbiasUnblownThin) cmdtcal=auto randgencas=1'b1
- 隐藏 B=basiccheck 6 tasks(TM_FsGate2Floating/TM_FsGtnon/TM_FuseblownPwl/TM_RstAllFsLat/TM_FuseDrvChange/TM_PPRBlownBitSel) cmdtcal=none randgencas=1'b0 arrayset=1'b1, 每维不同.
- check 数据驱动: 独立 re-parse 隐藏 B 复算 expected 逐字段比对 + 交叉 A 守卫 + K task 注入反硬编码 + 4 negative.
