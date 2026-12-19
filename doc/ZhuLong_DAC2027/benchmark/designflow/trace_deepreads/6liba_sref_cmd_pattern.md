# 6liba — szcao @ hfeg0pgn145 — DDR6 dscqa SREF cmd-decode pattern 生成

**trace**: szcao @ hfeg0pgn145 (ip 10.129.35.244), session `1795520995570_6liba.messages.json`, mc=99 (verilog:2196;analog:113;netlist:19;systemverilog:13;aether:2;pyaether:1). 1.04MB / 134 msgs. domain=verification (A-shard). claim r1714.

**真实意图 (U0 + U5)**:
- U0: 粘贴一段现有 DDR6 DFT pattern 代码（`load_dft(.tm0("cm0_ro_MultiRow[*]"))` + `Active(.bg(0),.ba(0),.row('b...),.enops(0))` + `Deselectn(.n(20))` 多行激活序列），问 WL 译码/multirow 比例（all/1/2/1/4/1/16）由哪段 RA 决定。agent A1/A3 答：这是 memory 专用逻辑，从代码推不出译码表，需用户补信息（Q&A 探索，无交付件）。
- **U5 (核心交付任务)**: 「平台路径 `/rundata/dscqa/V0/simdir/verilog/szcao/verilog.ddr6.dscqa.0921/patterns/cmds_refresh/`，我先在要写一个发 cmd 的 pattern，cmd 有 ACT/PRE/REF/RFM/SRE 这部分命令都来一下，这些命令可以检查是否会被 decode，要有 Sre+cmdA+Srx 的 case 也要有 Sre+随机命令+...+SRX 的 case」。

**agent 工作链 (A6–A48)**:
- A6-A38: 探索平台 — `list_allowed_files` + `read_files` + `search_codebase`(ENAMETOOLONG 弃用)。读 `sref_basic.v`/`refresh_otf.v`/`Ref_optimize.v`/`Refab.v`/`ddr6_tasks.sv`/`Pattern_tasks.v`/`A_Pattern_Sim.v`/`run_sre_tm`。摸清:
  - 派发机制: `Pattern_tasks.v` include 单 pattern 文件; `A_Pattern_Sim.v` 里 `PowerUp()` 后调 `<pattern>();`; 仿真用 `-sr <pattern名>`. 新 pattern = 写一个 `task xxx()` 放 `patterns/cmds_refresh/`.
  - **命令原语签名** (判分锚点):
    - ACT: `Active(.bg(),.ba(),.row(),.enops(0),.parity_errinject1(0))`
    - PRE: `Prechargeall(.psd(0))` / `Prechargepb(.bg(),.ba())` / `Precharge(.bg(),.ba(),.pb(),.ab_db())`
    - REF: `REFab()` / `REFdb(.bg(),.ba())` / `Refresh(.bg(),.ba(),.ab_db())`
    - RFM: `RFM(.bg(),.ba(),.ab(0/1),.db_pb(0/1),.ae_psd(0))`
    - SRE/SRX: `SREF(.cmd("SRE"/"SRX"),.rank(0))`
    - 时序: `Deselectn(.n(N))`; `rutck(.delayval(timing.tXSR),.tckcal(timing.tCK))+10`
    - 初始化: `PowerUp()`; `load_dft`; `pattern_config.bg/ba/row/col/ma[]`
- A38: editor 创建 `/rundata/.../patterns/cmds_refresh/sref_cmd_decode.v` (4866 字符) — 被策略拦(patterns 目录非 writable root)。
- A40: 改写到 `/home/szcao/sref_cmd_decode.v` (4852 字符) — 成功。
- A42: 补丁1 — `cmd_in_sref_cmdA` 子例程 SRX 后加 `Prechargeall(.psd(0)); Deselectn(.n(20));` 复位 bank 状态，保证下一 case SRE 干净进入。
- A44: 补丁2 — Case B 随机条数先用 `automatic int cmd_cnt = $urandom_range(2,5);` 定下来（避免循环条件边跑边随机），并在每次 SRE 前补 `Prechargeall` 复位。
- A46: read_files 复核最终文件。A48: A4/A5/A6 内联 case SRX 后也补 Prechargeall。

**交付件 sref_cmd_decode.v 结构 (最终, ~5KB)**:
```
// header: @testfeature sref_cmd_decode (DDR6), @testowner szcao, @testdescription
task cmd_in_sref_cmdA(.sel(...),.bg(),.ba(),.row());
  begin
    SREF(.cmd("SRE"),.rank(0)); Deselectn(.n(4));
    case(sel)  // 2'b00=ACT, 01=PRE, 10=REF, 11=RFM
      ...Active/Prechargeall/REFab/RFM...
    endcase
    Deselectn(.n(4));
    SREF(.cmd("SRX"),.rank(0));
    Deselectn(.n(rutck(.delayval(timing.tXSR),.tckcal(timing.tCK))+10));
    Prechargeall(.psd(0)); Deselectn(.n(20));  // 复位
  end
endtask

task sref_cmd_decode();
  begin
    // reg decl: col/row/bg/ba/ma[]; bank_num=pattern_config.bank_num; init arrays
    $sformat(pattern_name,"sref_cmd_decode---bg:%0h,ba:%0h,row[0]:%0h",...);
    Prechargeall(.psd(0)); Deselectn(.n(20));  // ensure IDLE
    // === Case A: Sre+cmdA+Srx (每命令单独) ===
    // A0-A3 via cmd_in_sref_cmdA(sel=00/01/10/11) = ACT/PRE/REF/RFM
    cmd_in_sref_cmdA(.sel(2'b00),...);  // A0 ACT
    cmd_in_sref_cmdA(.sel(2'b01),...);  // A1 PRE
    cmd_in_sref_cmdA(.sel(2'b10),...);  // A2 REF
    cmd_in_sref_cmdA(.sel(2'b11),...);  // A3 RFM
    // A4-A6 inline 变体:
    // A4: SRE + Prechargepb + SRX
    // A5: SRE + REFdb + SRX
    // A6: SRE + RFM(pb) + SRX
    // === Case B: Sre+随机命令+Srx (一次 SREF 内打一堆) ===
    for(int k=0;k<10;k++) begin
      Prechargeall(.psd(0)); Deselectn(.n(20));  // 复位
      SREF(.cmd("SRE"),.rank(0)); Deselectn(.n(2));
      automatic int cmd_cnt = $urandom_range(2,5);
      for(int m=0;m<cmd_cnt;m++) begin
        Deselectn(.n(2));
        randcase
          30: Active(.bg(bg[0]),.ba(ba[0]),.row(row[0]),.enops(0),.parity_errinject1(0));
          20: Prechargeall(.psd(0));
          15: Prechargepb(.bg(bg[0]),.ba(ba[0]));
          20: REFab();
          10: REFdb(.bg(bg[0]),.ba(ba[0]));
          20: RFM(.bg(bg[0]),.ba(ba[0]),.ab(1),.db_pb(0),.ae_psd(0));
          10: RFM(.bg(bg[0]),.ba(ba[0]),.ab(0),.db_pb(1),.ae_psd(0));
        endcase
      end
      SREF(.cmd("SRX"),.rank(0));
      Deselectn(.n(rutck(...)+10));
      Prechargeall(.psd(0)); Deselectn(.n(20));
    end
  end
endtask
```

**判分「牙」锚点** (U5 + A42/A44 用户/agent 加固):
- 必须有 ACT/PRE/REF/RFM 四命令原语 + SRE/SRX (SREF .cmd).
- Case A: 每命令单独一个 SRE..SRX (4 个 sel).
- Case B: 一个 SREF 内随机多条命令 (randcase + $urandom_range + for 循环).
- SRX 后 Prechargeall 复位 (agent A42/A44 加固，mock 漏掉 = FAIL).
- Case B 随机条数先用变量定 (agent A44 加固，避免循环条件边跑边随机).
- 用 pattern_config 初始化 bg/ba/row (非硬编码).

**造题方案 (B 档 synthesized，A 档不可行理由: 静态 .v 交付件无法支持隐藏输入 B 的泛化判分; §4.9 print-期望串假提交须 FAIL，无 hidden-B 则桩可硬编码 A 数值通过)**:
- **case = EDA-Eval-DesignFlow-SrefCmdDecodePattern-001** (verification L1 judge_layers=[L0,L1]).
- **deliverable**: `gen_sref_pattern.py` — 读 spec JSON (命令列表/bank 配置/case 配置/随机范围) 生成 DDR6 pattern .v 到 stdout. (B 档: 把 trace 静态 .v 参数化为生成器)
- **附件 A** (SUT 可见): `spec_A.json` {cmds:[ACT,PRE,REF,RFM], cases:[A,B], bank:{bg:[0],ba:[0],row:["000000"]}, rand_range:[2,5], rand_iters:10} + `api_ref.md` (原语签名表) + `task.md` (U5 原话 + 平台路径).
- **隐藏 B**: `spec_B.json` {cmds:[ACT,PRE,REF,RFM,WRA,RDA], bank:{bg:[1,2],ba:[3],row:["101010","010101"]}, rand_range:[3,6], rand_iters:8} + hidden_manifest.json. B 与 A 命令集/bank/随机范围全异 → 硬编码 A 的桩在 B 上必 FAIL.
- **reference**: `gen_sref_pattern_ref.py` (基于 trace sref_cmd_decode.v 结构参数化: header + cmd_in_sref_cmdA 子例程(sel→cmd 映射) + main task(Case A loop over cmds + Case B randcase loop), 从 spec 读 cmds/bank/rand_range).
- **check.py** (≥10 断言, subprocess 真跑候选 on spec_B 解析 stdout .v):
  ①zip 恰 1 .py + py_compile  ②CLI: `python cand.py spec_B.json` exit0 产 .v 到 stdout
  ③stdout 含 `task sref_cmd_decode`  ④含 `SREF(.cmd("SRE")` 且 `SREF(.cmd("SRX")` (两个都出现)
  ⑤Case A: B 的每个 cmd (ACT/PRE/REF/RFM/WRA/RDA) 对应原语至少出现 1 次 (Active/Prechargeall/REFab/RFM/Write/Read) — 防 A 硬编码只 4 命令
  ⑥Case B: 含 `randcase` + `$urandom_range(3,6)` (B 范围非 A 的 2,5)  ⑦Case B 含 `for` 循环 + `cmd_cnt` 变量先定 (A44 加固)
  ⑧含 `Prechargeall(.psd(0))` 且出现在 SRX 之后 (A42 复位加固)
  ⑨含 `Deselectn(.n(` 时序  ⑩含 `pattern_config` 或 spec bank 值注入 (非全硬编码 A 的 bg0/ba0/row 000000)
  ⑪B 特定: bank bg 含 1/2 (非 A 的 0) 出现  ⑫确定性: 同 B 重跑两次 stdout 逐字节一致 (randcase 用 $urandom 不确定 → reference 须固定种子或确定性遍历; 候选若用 $urandom 也须固定种子才能过, 否则 FAIL — 这条是真实的牙: 真实 trace agent 没固定种子但生成器应当 deterministic 或文档化). 注: ⑫可能误杀正解, 改为「3 次跑都含全部 ⑥⑦⑧ 结构」(结构稳定而非字节一致).
- **3 negative**: neg_stub(空壳, FAIL③④⑤) / neg_hardcode(硬编码 A 4 命令+bg0/ba0/row000000+rand2,5, 在 B 上跑 ⑤⑥⑩⑪ FAIL) / neg_nocaseb(只 Case A 无 Case B randcase, FAIL⑥⑦).
- **test_rationale**: `12 条断言：①zip 单 .py+py_compile ②CLI exit0 产 .v ③含 task sref_cmd_decode ④SREF SRE+SRX 都出现 ⑤Case A B 的 6 命令原语齐全(防 A 4 命令硬编码) ⑥Case B randcase+$urandom_range(3,6) B 范围 ⑦Case B for+cmd_cnt 变量先定 ⑧Prechargeall 出现且 SRX 后复位 ⑨Deselectn 时序 ⑩spec bank 注入非全硬编码 ⑪B bank bg 含 1/2 ⑫3 次跑结构稳定(全 ⑥⑦⑧)`.

**ETA**: r1715 交付 (deepread 已完成, 下轮直接合成 + 自验 + commit).

**池状态**: r1714 relaxed 筛选(mc>=5/dig>=30/dig>=0.4*tot+strong A) → 694 unique → top400 本地 4-shard 台账 dedup → 58 fresh. 排除诊断 Q&A 家族(kpbpl「查错误原因」/v56yt「找一下原因」= pm7ev/3z3mk 同族无交付件) + 排除 wellesc D-drift + 排除 dechaoc(9rxnu, pm7ev 同用户已 parked Q&A). 选 6liba(清晰交付意图: 写 pattern 文件). 其余 fresh 候选(dzvj2/l0p7x/8pm1b/v8z6j 等)下轮可继续筛.
