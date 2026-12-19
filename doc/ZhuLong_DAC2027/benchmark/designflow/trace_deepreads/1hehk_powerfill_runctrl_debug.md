# deepread — 1796200202713_1hehk (cuij @ hfeg0pkn002, mc383, 743 msgs)

## 用户与场景
用户 cuij 维护 agent skill `cxmt_cad_runPowerFill`（PowerFill 电源/地铜填充自动化 skill，双后端 pyAether/Virtuoso）。本 session 用该 skill 对 `cuij_powerfill/test_20261202` 跑 PowerFill，并迭代修复 skill 的流程控制缺陷。

## 27 轮用户意图主线（flow-driving + skill 工程修复）
1. `#0` 用 skill 对 test_20261202 跑一下
2. `#222` 能不能在询问 Q1-Q4 之前先打开 cell 的 window
3. `#268` 如果 cell 窗口已打开，则不需要重复打开
4. `#306` 再对刚才的 cell 跑一遍验证
5. `#416` test_20261202 全程只能用只读方式打开
6. `#514` 不运行完成不要退出，完成后还得提醒用户「任务已跑完」
7. `#520` 每次都是在跑完 short check 后自行退出了
8. `#536` 能不能修复一下退出问题
9. `#610` 跑完以后提示用户本次任务已跑完
10. `#717`/`#741` 再跑一遍 / 现在这个 skill 可以使用是吗

## 真实工具链
Virtuoso 会话（172.16.8.191:61074）+ pyAether（10.129.8.138:45871）双后端；skill 脚本 `/home/cuij/.cline/skills/cxmt_cad_runPowerFill/`（SKILL.md + scripts/pick_backend.py + cxmt_powerfill_preflight.il + cxmt_powerfill_insession_driver.il + wait_powerfill.sh + judge_powerfill_run.sh）。真跑链路：strmOut → short check → calibre bsub DRC → strmIn → pcell convert → FastXOR → 结果落 `test_20261202_auto_pgfill`。runDir `/rundata/lagat/V0/ver/drc/cuij_powerfill/test_20261202/genPowerFill/`。process=hl22，project=lagat，cwd=`/proj/lagat/V0/workdir/cuij`。

## 关键 bug 与修复（智力核心）
1. **env 互斥残留 bug**（`#651`）：driver `CXMTPF_setEnv` 设 `POWERFILL_OVERWRITE=1` 后，Virtuoso 会话 env 持久；下次传 `reuse_gds=1` 时旧 `OVERWRITE=1` 仍在，wrapper 报 `POWERFILL_OVERWRITE=1 and POWERFILL_REUSE_EXISTING_GDS=1 are contradictory` 拒绝执行。修法：setEnv 先清互斥变量再设当前。
2. **T0 基准 bug**（`#557`）：`wait_powerfill.sh` 取 T0 = 目录里 strmOut.log 的 mtime，但 reuse 模式不重写 strmOut.log → 误判上次运行为「已完成」。修法：T0 由调用方在发起运行前记录（`date '+%F %T'`）传入，不能从产物 mtime 推。
3. **SIGKILL 退出 bug**（`#521`/`#547`）：shell-runner 在 calibre `bsub -I` 高负载时段把连续短轮询脚本 SIGKILL（不可捕获，exec 前就杀）。修法：单次长驻 `wait_powerfill.sh` 守候，不反复轮询。
4. **窗口复用 + 只读 bug**（`#268`/`#416`）：`CXMTPF_ensureWindow`（Step 0.5）若目标 cv 已是当前窗口且 mode=`"r"` 则复用不重开；若 mode=`"a"`（可写）必须重开为只读。test_20261202 全程只读。
5. **judge 脚本硬编码路径 bug**（`#613`）：`judge_powerfill_run.sh` 默认路径写死 `/proj/dscqa/...`，跑完给 PASS 但读的是 dscqa 旧数据（13:41），与本次 lagat 运行（19:00）无关 → 误报 PASS。修法：judge 必须用调用方 T0 + 实际 project runDir，检测硬编码 stale-path 误报。
6. **完成通知缺失 bug**（`#514`/`#610`）：跑完不提示用户。修法：Step 2.5 announcer 固化「本次任务已跑完」提示 + SKILL.md 工作流开头加硬要求。
7. **reuse GDS 新鲜度 bug**：reuse 前必须核对 GDS mtime > 源 layout.oa mtime，否则基于过期几何（`#623`）。

## 离线可判分子任务（合成 case）
**PowerFill run-control planner** `plan_powerfill_run_ctrl(request, session_state, rundir_state) -> dict`：剥离 live Virtuoso/calibre 副作用，只判给定运行请求 + 会话状态 + runDir 产物状态下的流程控制决策：window_decision（REUSE/OPEN_NEW/REOPEN_READONLY + 只读强制）/ env_setup（互斥变量 clear+set）/ t0_strategy（CALLER_PRE_RUN）/ wait_strategy（SINGLE_CALL + strmOut_check_applies 视 mode）/ judge_decision（硬编码 stale-path 误报检测）/ reuse_gds_safety（GDS vs 源 mtime）/ freshness_gate_artifacts（mode 相关）/ completion_notify（Step 2.5 fire）/ summary。

A=可见（overwrite/fresh session/无窗口）；B=隐藏（reuse/env OVERWRITE 残留/窗口已开只读/GDS 新于源/judge 硬编码 dscqa）；B2=隐藏（reuse/窗口 mode=a 须重开只读/GDS 旧于源→reuse 不安全回退 overwrite/judge 硬编码）。A≠B≠B2 反硬编。

## 交付
case_id=`EDA-Eval-DesignFlow-PowerFillRunCtrlPlan-001`，domain=pg_layout，[L0,L1]，k≈13。sibling_cases=[PowerFill-001, PowerFillRunJudge-001, PowerFillBackendDetect-001, PwrFillCfgChecklist-001]（同 cuij PowerFill skill 族，不同子任务）。
