# trace deepread: 3c7fz (seanlee@hfeg0plg76, mc203) — DRAM tOC edge dvbl FineSim

## trace 链
- session: `1795403148417_3c7fz` (seanlee, hfeg0plg76, summary match_count=203)
- 源: `/rundata/sim_cloud/CRG/maplez/Sim_SM/SM_OneMat_DRGQA/tOC_Edge/dvbl`
- archive msgs=169, live msgs=64(末态 compact)
- brand-new user (seanlee 不在任何 shard 台账) → genuinely fresh

## 用户真实意图（U#0 compact 全 user message 提取）
分析源目录文件 → 对比 8 个结果目录 → 解释仿真耗时 → 解释 cc 初态(.IC/KCBG/KCT) →
bla_sec1<373> cc 初态 → SIM_OneMAT_SM_edge_OC 三段 pin 本质不同 + 波形为何完全不同 →
Short/Long BL cap 在哪个 view(VCT_ARRAY_E_TV2) → 对比 kcellBLx16BGmdl_fbcc_TV2 vs kcellBLx16mdl_fbcc_TV2 →
**拷贝全部 .sp 到 /proj/drgqa/V0/workdir/seanlee/simulation/toc_noise → 写一键脚本提交 4 仿真 → 提交(改动只在 target dir) → 确认完成 + 报 dvbl 结果**

## 关键技术点
- FineSim SPICE 瞬态, V-2023.12-1, `finesim <netlist>.sp -o <out>/<base> -format fsdb -np N`
- dvbl = v(bla_sec1<373>) - v(blb_sec2<373>) @40ns, temp=-40°C, pvcc=0.98V, toc=1.32n
- 4 配置: floating_dum/shielding × D0/D1
- `.measure tran dvbl_bl373 param='v_bla373-v_blb373'`
- 完成标记: `FineSim Successfully Completed` (在 log)
- 真实 dvbl 结果: floating_D0=-69.35mV / D1=+80.77mV / shielding_D0=-68.57mV / D1=+81.54mV
- LD_PRELOAD libstdc++ 污染断 FineSim → clear LD_PRELOAD + prepend finesim lib/linux64

## assistant 交付件 (MSG#132 editor write_to_file)
`run_toc_all.sh`: TESTS=(toc_floating_dum_D0 toc_floating_dum_D1 toc_shielding_D0 toc_shielding_D1);
per base: `mkdir -p <base>`; `"$FINESIM" "$sp" -o "${base}/${base}" -format fsdb -np $NP > log 2>&1 &`;
wait pid; grep "FineSim Successfully Completed" → SUCCESS; SUMMARY: SUCCESS=$ok FAILED=$fail;
exit $fail; 支持 NP=/FINESIM=/DRYRUN=1 覆盖. (脚本本身不解析 .mt0 dvbl, dvbl 报告是后续单独动作)

## 合成决策
- portable kernel = 一键提交脚本 + dvbl 解析报告 (忠实用户"报 dvbl 结果"意图)
- L1 (offline finesim stand-in) — 真实 finesim 在 .75 可达, 可后续扩 L2.live
- A (visible, trace-faithful): 4 .sp with DVBL_VAL=-69.35m/+80.77m/-68.57m/+81.54m
- B (hidden, anti-hardcode): 4 .sp with DVBL_VAL=-72.10m/+78.40m/-65.20m/+83.95m
- finesim stand-in: 读 .param DVBL_VAL → 写 <base>.mt0 (sci volts) + <base>.log (marker)
- check 12 断言: zip/shebang/syntax/exit0/4 calls 契约/-o per config/4 SUCCESS/SUMMARY/dvbl 独立重解析一致/反硬编码/确定性

## 自验
- reference run_toc_all.sh → check.py PASS (12/12)
- negative_selftest: naive(hardcode A值)/stub(空NA)/deleted(不解析.mt0) → 3/3 全 FAIL
- SKIP_RUN 部署: attachments 复制 OK, workdir 无 leak, infra_fail=0, build_jsonl B=744(+1)
