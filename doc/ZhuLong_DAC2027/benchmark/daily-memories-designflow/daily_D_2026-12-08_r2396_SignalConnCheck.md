# daily_D 2026-12-08 r2396 (SignalConnCheck) — LIVE-UPGRADE Lite-500 D SignalConnCheckProduce-001

> 与并发 shard-D 会话同轮：r2395 (MosfetBlockInventoryQA / DLLCtrl)、r2396 (StdcellVariantSpecExtract REGISTRATION-FIX) 由其他会话产出。本会话产物 = SignalConnCheckProduce-001，落 r2396。本 daily 用唯一后缀名避免 daily 文件并发覆盖。

## 一句话
LIVE-UPGRADE Lite-500 D `EDA-Eval-DesignFlow-SignalConnCheckProduce-001` (schematic_netlist test-mode signal connectivity checker), ncvlog-LIVE-ONLY-C-oracle for signal-conn-check family, k 15->19, Lite-D L2.live 54->55/66 剩余 11。

## trace
jinhaoli@hfeg0pgn145 mc390, session 1794185877917_jkvft.messages.json。用户要求对 s 信号列表中每个 test-mode 信号在 V0_WOWTOP 门级网表中找出对应的输出信号并检查连接性。deliverable = `signal_conn_check.py` CLI（signal_list + netlist -> stdout JSON：per-signal driver cell/inst/pin + module + has_driver/has_load/multi_driver + status ND>MD>NL>OK, summary total/ok/nd/nl/md）。

## tongbing-A gap（静态牙空）
15 static a-o：d-n 在 hidden B（dq_*/DQTOP/T_DQ_ary/LatDqAry/Nor2Lx1/InvLx2/Nand2Lx1/BufLx2/Mux2Lx2，_gt_parse 独立重解析）上跑 candidate，o 检查 SUT 自带 A report（cm1_*/WOWTOP/T_CmFsLatchX6L_Ary/nor2Lx2/invLx1/nand2Lx1/bufLx1/mux2Lx1，A_GOLD_SUMMARY 硬编码）。judge 用独立 _gt_parse 重算真值，但 candidate 实际不必解析任何东西 —— dual A+B memoriser（detect cm1_/WOWTOP->emit A 12-sig report；detect dq_/DQTOP->emit B 10-sig JSON；unseen->empty）过全 15 static（d-n on B, o on A）而无一行真实网表解析。

## L2.live tooth = ncvlog-LIVE-ONLY-C-oracle
.75 hfhds201 real ncvlog (Cadence Incisive 15.20.024) 编译 judge-built LIVE-ONLY C Verilog 网表（token-disjoint：top ZTOP vs A WOWTOP / B DQTOP；leaf masters Zinv/Znand2/Znor2/Zbuf/Zmux2 vs A nor2Lx2/invLx1/.. / B Nor2Lx1/InvLx2/..；signals zs_* vs A cm1_* / B dq_*；cellpinout header 同格式 `// cellpinout: Zinv=Y Znand2=Y Znor2=Y Zbuf=Y Zmux2=Z`）rc0 no *E = ground-truth C 真实结构 Verilog。9 zs_* signals：6 OK（zs_ok1..zs_ok6）/ 1 ND（zs_nd0 never driven, 1 load）/ 1 NL（zs_nl0 1 driver no load）/ 1 MD（zs_md0 2 drivers U_zmd0.Y + U_zmd1.Y）=> C_GOLD summary total=9 ok=6 nd=1 nl=1 md=1。

## 4 live conds p-s
- **p** env-skip 守卫（sess None / ncvlog missing / infra -> env_skip，tongbing-E 不算 candidate FAIL）+ ncvlog probe
- **q** ncvlog 编译 C rc0 no *E（证 C 真实结构 Verilog，让 judge _gt_parse(C) oracle 可信）
- **r** MAIN 齿：candidate 在 C 上跑出 JSON summary==C_GOLD(9/6/1/1/1) + 9 zs_* 全 present + zs_md0 multi_driver=true + zs_nd0 has_driver=false + zs_nl0 NL + zs_ok1 status OK driver cell==_gt truth(Zinv) + every signal status==_gt_parse(C) truth + A/B-only token 零泄漏 + C-only tokens（zs_/ZTOP）present [击败 dual A+B memoriser：C 未见表 zs_/ZTOP -> emit A/B -> token leak+错信号->FAIL；empty->no zs_*->FAIL]
- **s** 控制：损坏 C（删首 endmodule -> nested module/EOFMOD）必被 ncvlog 拒（rc!=0 *E）；若接受 -> env_skip 牙空

## live_neg = live_neg_dual_ab_memorise
embed exact A+B _gt_parse JSON（build 时用 judge 自己 _gt_parse(A/B) 算出正确 JSON 硬编码进 memoriser），unseen C -> empty。过全 15 static a-o（tongbing-A gap confirmed）BUT check_live FAIL cond-r [C empty no zs_*]。

## 非侵入包装（只增不减）
- `check` -> `_check_static_impl`（15 conds a-o 一字不动，_fail/AssertionError fail-fast 保留）
- `check_static` 3-tuple（catch AssertionError -> (False, msg, "L1.semantic")；pass -> (True, "", "")）
- `_check_live_impl` / `check_live`（env_skip aware，sess None / ncvlog missing / infra -> env_skip tongbing-E）
- `check()` compat dict（`{'pass': True}` / `{'pass': False, 'reason', 'fail_stage'}`）
- `__main__ --live`（EDASession + check_static + check_live）
- tongbing-B：candidate subprocess abspath no cwd switch
- tongbing-D：return (False, ..., 'L2.live') 3-tuple not RuntimeError
- tongbing-E：env_skip not _fail
- `negative_selftest.py` 不变（3 static-neg empty/print_only/core_deleted ALL-FAIL distinct b/f/f；live_neg 经 live_selftest.py 单独测）
- 新增 `live_selftest.py`（.75 e2e 4/4）

## .75 e2e self-verify（全绿）
live_selftest.py via EDASession 4/4：
1. REF check_static 15/15 PASS
2. REF check_live PASS [p env-skip guard / q ncvlog C rc0 no *E / r candidate C 9 zs_* all-match _gt_parse(C) truth incl zs_md0 U_zmd0.Y+U_zmd1.Y + zs_nd0 ND + zs_nl0 NL + zero A/B leak / s corrupt C rc1 *E EOFMOD rejected]
3. live_neg check_static 15/15 PASS（tongbing-A gap confirmed）+ check_live FAIL cond-r [C empty]
4. check_live(sess=None) env_skip tongbing-E

## SKIP_RUN=1 deploy verify
workdir clean（attachments=signal_list_A.txt/netlist_A.v/task_brief.md，no check.py/reference/hidden）hook_blocks=0 no-leak。

## 3-way sync
JSON.test == disk check.py == metadata.test_sha8 = `11a0a8bc`。

## 元数据变更
- judge_layers [L1] -> [L1, L2.live]（top-level + metadata）
- k_check / k_rationale 15 -> 19（only-increase：15 static + 4 live）
- test_rationale 15 -> 19 append ⑯p/⑰q/⑱r/⑲s
- level = L2.live

## oracle family
ncvlog-LIVE-ONLY-C-oracle for signal-conn-check family（NEW：real ncvlog elaborates judge-built LIVE-ONLY C Verilog as independent ground-truth + candidate cellpinout-header parse + driver/load/status classify must generalize to unseen C top/cell/signal names；defeats dual A+B memoriser that passes 15 static since static only runs A+B）。同 NetlistSignalHierTrace r2394 ncvlog-elaborate+derive_truth oracle family 但 deliverable 不同：此处 signal-conn-check（driver cell/inst/pin + has_load NL status + JSON report）vs r2394 hier-driver-leaf-path-trace（OK/NO_DRIVER/MULTI_DRIVER full dotted path）。

## 登记
- `designflow/live_eval_changes.tsv` 追加 1 行（D, SignalConnCheckProduce-001, L1->L1,L2.live, sha8=11a0a8bc, r2396）
- EDA-Flow-Bench commit 1fbca814b（case JSON + reference check.py + live_selftest.py）
