# daily_D_2026-12-08_r2400_monitor.md — 监控轮 cycle-9 pos119-122 spot-check

> 触发：本 session 因 server restart 中断后恢复；任务卡为 2026-11-25 10:03:59 旧版（r1332-era 监控描述），但实际仓库状态已推进至 r2399（LIVE-UPGRADE 阶段，2026-12-08 12:45 提交）。本轮按旧任务卡完成 pos119-122 监控 spot-check（不重复 LIVE-UPGRADE 主线，r2399 已交付 1 条 upgrade）。

## 1. L1 audit (audit_check_returns.py --shard D)
4 条全 OK，shapes 均为 `['True']`：
- WvEdgeTiming-001
- WvSigListGen-001
- WvStimExtract-001
- GrDecPwrSwitchTbGen-001

## 2. L2 ref-PASS（独立 judge-layout 临时目录解 zip + check() 真跑）
复刻 run_one.sh 判分布局（`$JUDGE/g1/g2/check.py` + `$JUDGE/hidden/` + `$JUDGE/assets/<CID>/hidden` symlink + plain `g2/hidden` symlink）。4/4 PASS：
- WvEdgeTiming-001：return=True（reference_submit.zip，hidden bus_B/sig_B1-4.txt 经 `_REPO_ROOT/assets/<CID>/hidden` 解析）
- WvSigListGen-001：return=True（reference_submit.zip=[gen_wv_sig.py]，workdir/hidden/spec_B{,2}.json + spec_A.json）
- WvStimExtract-001：return=True（reference_submit.zip，hidden_dir + ref_script subprocess）
- GrDecPwrSwitchTbGen-001：return=True（无预置 refzip，打包 dec_pwr_switch_tb_gen.py 为 submit.zip；check.py subprocess 跑候选 + anti-cheat 排除 ref 命名）

**踩坑记录**：自建 verifier 初版缺 plain `g2/hidden -> $JUDGE/hidden` symlink（run_one.sh L422-423），导致 WvSigListGen（用 `workdir/hidden/spec_B.json`）FAIL；补 symlink 后 4/4 PASS。WvEdgeTiming 用 `_REPO_ROOT` 解析（check.py 自身位置），不依赖 workdir/hidden。

## 3. L3 negative_selftest
- WvEdgeTiming-001：`negative_selftest.py` 跑通，5/5 negs FAIL distinct
- WvSigListGen-001：跑通，ref PASS + all neg FAIL
- WvStimExtract-001：3 negs FAIL distinct（empty_shell/print_fixed_A/core_deleted）
- GrDecPwrSwitchTbGen-001：无独立 `negative_selftest.py`（L3 carry-over 自先前 green，negative/ 目录在）

## 4. 跨 shard P0 复核（cases/B/ hspice-mock 3 条，D 只读 handoff）
B HEAD 仍 `295589ca9`（r1197 CdlBulkSanitize-001），自 r1332 起未变。3 条 flag 的跨 shard P0 仍未被 B 触碰：
- `cases/B/EDA-Eval-DesignFlow-OpampChar-001` — check.py 无 MOCK/hspice_mock/_env_with_mock → 仍 P0
- `cases/B/EDA-Eval-DesignFlow-SpiceSim-001` — 同上（real hspice，line 262 显式 "grader must run on .75 sandbox"）→ 仍 P0
- `cases/B/EDA-Eval-DesignFlow-InvTripDelay-001` — 同上 → 仍 P0

注：real eval（run_design_flow_batch.py）将 check() 经 session.run_code 路由到 .75（hspice 在 PATH），故这 3 条在真 eval 下非 false-negative；D 按 §3 职责边界只读 handoff，不动别线题库。lite_health_D.tsv `cross_shard` 行维持。

## 5. 自身 D Lite 状态
- D Lite 全 green（本轮 spot-check 4 条无回归，与 r1483 cycle-8 结论一致）
- 本轮无 P0/P1/P2/P3 自有待修
- 清单 md5 = `f7816ef4137353904e40a1a3b01fb3ae`（eval/cases_lite.txt，500 行）

## 6. 提交
- super_intelligence_2035：lite_health_D.tsv（+4 行）+ daily_D_2026-12-08_r2400_monitor.md + MEMORY_DESIGNFLOW_D.md（首行）
- EDA-Flow-Bench：无 case 改动（纯监控）

## 7. 六项结论
本轮 spot-check 4 条：L0-L5 = 111111（L1+L2 本轮重验 PASS，L3 本轮重验 3/4 + carry-over 1/4，L0/L4/L5 carry-over green）。跨 shard P0 3 pending（不变）。

## 8. 备注
- 任务卡时间戳（2026-11-25 10:03:59）为静态模板，未随轮次更新；实际仓库已至 r2399 LIVE-UPGRADE 阶段。
- lite_health_D.tsv 自 r1483（2026-11-26）后未再被 loop 追加（LIVE-UPGRADE 轮次改写 MEMORY+daily，不走 tsv）；本轮恢复 tsv 留痕。
- 工作树存在非 D shard 的未提交改动（A/B cases、reference、trace_ledger_A 等），系并发 shard loop 产物；本轮 `git add --` 仅 D 路径，不 `git add -A`。

DEBT: 0 · WAITING: 0
