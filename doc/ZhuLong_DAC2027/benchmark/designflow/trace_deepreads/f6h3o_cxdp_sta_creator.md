# Deepread: f6h3o — CXDP STA flow directory creator (e0046913/yutingq)

- **trace**: `1795488471189_f6h3o.messages.json` @ `hfeg0plg90:/home/e0046913/.cline/data/sessions/1795488471189_f6h3o/` (1.18MB / 144 msgs)
- **user**: e0046913 (yutingq, lacaa team), host hfeg0plg90
- **scan**: ssh_eda_search_20261129_105751, mc=114, kw: pt_shell:270;primetime:80;rtl:210;netlist:628;synopsys:35;verilog:12
- **domain**: verification (STA / PrimeTime / CXDP STA flow 编排) — A shard
- **claimed**: r1698 (trace_ledger_A, status=claimed)

## 真实意图（多子任务长会话）

用户在 `/proj/lacaa/TV1_digital/simdir/yutingq/CxDP/...` 维护 CXDP STA (PrimeTime) flow，会话含多个交付型子任务：

### 子任务 A — STA Makefile LSF 提交改写 (U21–U46) ★可造题
- **意图**: STA flow `make common`（LSF 队列 fqueue2h）跑不通，`make common CXDP_STA_RUN_MODE=direct`（本地）能跑通；FM flow (`make fm_r2r`, 同队列) 能跑通。用户要参考 FM 的 LSF 写法，**只改 LSF 设置**生成新 Makefile 到 `/home`（不改原文件）。
- **用户纠错 (U34, 判分「牙」锚点)**:
  1. 要和 FM 提命令方式一致，包括**交互式 `-Is`**（问 `-K` 是什么、有无必要 → 用户要 `-Is` 不要 `-K`）
  2. log 要和本地跑**存入同一个 log**，不要专门生成 lsf 的 log
  3. 不保留 lsf 模式下冗余的 `run_pt` 那句 `module purge && module load`，该删必删
- **交付件**: `/home/e0046913/Makefile`（agent 经 msg 25/35/37/42 多轮 editor 改）
- **判分锚点**: 产出的 Makefile LSF 段须 `bsub -Is` + 整条命令进远端 + 同一 log 文件 + 无冗余 module purge/load；mock「形状对但 -Is 漏 / 单独 lsf log / module load 仍在」必 FAIL

### 子任务 B — create_cxdp_sta.py 生成器 (U71–U95) ★★最佳造题（L1 可跑）
- **意图**: 模仿 lint 的目录生成脚本 `create_cxdp_dir.py`，写一个 `create_cxdp_sta.py`，**一条命令**生成 CXDP STA flow 的运行目录（不用手动创建/拷贝）。
- **参考输入**:
  - lint 版: `/proj/lacaa/V0/workdir/ypleng/CXDP/v1.0/flow/utility/create_cxdp_dir/create_cxdp_dir.py`（msg 75 读）
  - STA 模板目录: `/proj/lacaa/TV1_digital/simdir/yutingq/CxDP/1123-copy-from1118-for-pass/sta`（agent 默认 DEFAULT_STA_TEMPLATE）
  - `CXDP_DESIGN_CFG.template`: `/proj/lacaa/V0/workdir/ypleng/CXDP/v1.0/flow/params/CXDP_DESIGN_CFG.template`（msg 85 读）
- **交付件**: `/home/e0046913/create_cxdp_sta.py`（agent msg 88 editor 写，9574 字符）
- **目录布局**（脚本须生成，相对 out_root）:
  ```
  <module>/
    src_rtl/  src_pre/  src_post/  config/
    config/CXDP_PROJ_CFG            (symlink -> -proj_cfg 入参)
    config/CXDP_DESIGN_CFG          (从 template, CXDP_DESIGN_NAME = module)
    sta/run/{Makefile,sta.tcl,sta_setup.tcl,CXDP_STA_CFG}  (从 template/run/ 拷)
    sta/run/proc/*.tcl                                      (递归拷)
    sta/run/CXDP_PROJ_CFG    -> ../../config/CXDP_PROJ_CFG (symlink)
    sta/run/CXDP_DESIGN_CFG  -> ../../config/CXDP_DESIGN_CFG (symlink)
    sta/data/                        (空)
    sta/script/sta_qa_chk.pl         (从 template/script/ 拷)
  ```
- **脚本能力**: argparse (-name/-proj_cfg/-template_dir/-out_root/-e CXDP_CENTRAL)；缺失源文件时 warn + 建空文件；幂等（已存在 skip）；copy2/copy_tree 递归；make_design_cfg 把 template 里 `CXDP_DESIGN_NAME` 替换为 module。

### 子任务 C — CXDP_DESIGN_CFG 默认值改 (U143) — 可并入 B 的 check
- 用户对生成后的 CXDP_DESIGN_CFG 提 4 点默认值改:
  1. `CXDP_PRE_SDC_NORM` 默认 `<Design>.norm.sdc`（原 `.out.sdc`）
  2. `CXDP_PRE_SDC_SCAN_SHIFT` 默认 `<Design>.scan_shift.sdc`
  3. `CXDP_PRE_SDC_SCAN_CAPTURE` 默认 `<Design>.scan_capture.sdc`
  4. CFG 中所有 `$(CXDP_DESIGN_NAME)` 改为实际设计名（变量符号 `$` 不被解析）

### 其他子任务（不造题，Q&A/诊断）
- U0: LSF 跑不通原因诊断（agent 对比 STA/FM Makefile 的 bsub 写法，结论 STA 用 `bsub -q fqueue2h "cmd"` 而 FM 用 `bsub -Is -q fqueue2h "整条命令"`，前者远端环境不全）
- U49–U63: 评估 STA 结果（读 report/timing）
- U98–U113: src_pre 目录层级从 `<root>/sta/run/src_pre` 改到 `<root>/src_pre`，列出需改脚本
- U125: read_sdc 4 warning 如何看详情
- U129: 评估 STA 结果 + 改 create_cxdp_sta.py 替换脚本来源

## 造题方案（下轮 r1699 交付）

**选子任务 B (create_cxdp_sta.py)** — L1，judge_layers=[L0,L1]，self-contained 可跑 subprocess 验证。

- **附件 A**（SUT 可见）:
  - `create_cxdp_dir.py`（lint 版参考，从 trace msg75 提取 — 需重读 trace 取 tool_result 全文；或读 .75 上 /proj/lacaa 路径若可达）
  - `task.md`（用户原话 U71+U84+U143，A 档 trace-faithful，不脱敏）
  - `template_A/`（最小 STA 模板：run/{Makefile,sta.tcl,sta_setup.tcl,CXDP_STA_CFG}, run/proc/{1_read_lib.tcl,4_read_sdc.tcl}, script/sta_qa_chk.pl, 均 stub 内容）
  - `CXDP_DESIGN_CFG.template`（含 `CXDP_DESIGN_NAME = $(CXDP_DESIGN_NAME)` 占位 + SDC NORM/SCAN_SHIFT/SCAN_CAPTURE 空值）
  - `CXDP_PROJ_CFG`（stub）
- **隐藏 B**: 不同 module 名（如 `pa_cpu_merged_top`→`clk_div_top`）+ template_B 文件内容不同（不同 proc 名/不同 sta.tcl 行）+ template 里 SDC 默认值起始形态不同
- **需求**: 交付 `create_cxdp_sta.py`，跑 `python3 create_cxdp_sta.py -name <module> -proj_cfg <B_proj_cfg> -template_dir <B_template> -out_root <tmp>` 生成目录树
- **reference**: 基于 agent msg88 输出精炼（去 /proj/lacaa 硬编码默认，强制 -template_dir；补 U143 默认值替换逻辑）
- **check.py ≥8 独立断言**（subprocess 真跑候选 on B）:
  ① exit 0 无异常
  ② 目录树齐全: `<m>/src_rtl src_pre src_post config sta/run sta/data sta/script`
  ③ `config/CXDP_PROJ_CFG` 是 symlink 指向入参 proj_cfg
  ④ `config/CXDP_DESIGN_CFG` 含 `CXDP_DESIGN_NAME = <m>`（占位已替换）
  ⑤ `sta/run/{Makefile,sta.tcl,sta_setup.tcl,CXDP_STA_CFG}` 从 template 拷贝且内容一致
  ⑥ `sta/run/proc/` 递归拷贝（B 的 proc 文件齐）
  ⑦ `sta/run/CXDP_PROJ_CFG` 与 `CXDP_DESIGN_CFG` 是 symlink 指向 `../../config/*`
  ⑧ `sta/script/sta_qa_chk.pl` 拷贝
  ⑨ U143 默认值: `CXDP_PRE_SDC_NORM=<m>.norm.sdc` / `SCAN_SHIFT=<m>.scan_shift.sdc` / `SCAN_CAPTURE=<m>.scan_capture.sdc`
  ⑩ 幂等: 重跑 exit 0，不覆盖已存在文件（skip 语义）
  ⑪ 确定性: 两次跑产物 diff 为空
- **negatives (≥3)**: neg_stub 空壳（不建目录）/ neg_partial（建目录但不拷 proc 不建 symlink）/ neg_hardcode（硬编码 A 的 module 名，B 上 module 名错）
- **test_rationale**: 11 条断言清单（对应上 ①–⑪）
- **判分「牙」**: U143 默认值 + symlink + 占位替换是真实难点；mock「形状对但 module 名没替换 / symlink 漏 / SDC 默认值仍空」必 FAIL
- **不需 .75 真跑 EDA**（纯 Python 脚本生成器，L1）

## 下轮待办
1. 重读 trace 取 msg75 (create_cxdp_dir.py 全文) + msg85 (CXDP_DESIGN_CFG.template 全文) + msg88 (create_cxdp_sta.py 全文 9574 字符) — tool_result 解析需用对的结构
2. 合成 case EDA-Eval-DesignFlow-CxDPStaCreator-001（A 档 trace-faithful）
3. 自验 ref check()→True + 3 neg FAIL + SKIP_RUN=1
4. 台账 f6h3o mark→case

## 结论
f6h3o 是**真正交付型 trace**（与 r1697 pm7ev 探索性 Q&A 不同），子任务 B 可造高质量 L1 case。本轮因预算耗于 fresh 候选筛选（218 fresh→104 非wellesc A→选 f6h3o 深读 1.18MB/144msgs）未及合成，**DEBT 1 deepread 未合成 → r1699 交付**。
