# daily_D_2026-12-11_r2439.md — non-Lite D 桩体检 NA-reconfirm 2 条轮

## 唤醒首查 P0 forge-fix
- GET http://10.251.36.15:8890/api/fixing (Bearer forge-agent-2026) 返 3 条 cases:
  - MuxForceSynthScript-001 (shard A, digital)
  - AetherCellInstPatternBuild-001 (shard C, layout_aether)
  - AutoViaPFAudit-001 (shard C, layout_virtuoso)
- shard=='D' = **0 条** → P0 维持 clear, 无 forge-fix 动作.

## 并发协调
- 工作树并发重度: super_intelligence 仓 `live_eval_review_nonlite_D.tsv` mtime 07:14 活跃写入中(并发 shard-D agent r2433-r2437); EDA-Flow-Bench 仓 shard A/C forge-fix cases 正被并发修.
- 避碰策略(r2421/r2431/r2432 同款): 选 2 条 r1-stale-NA 桩体检, **不写共享 TSV**(tag 推迟待 contention 消), 仅写 daily + MEMORY. 无 check.py/case JSON 改动(NA-reconfirm no GAP) → 不登记 live_eval_changes.tsv, 不提交 EDA-Flow-Bench 仓.

## 桩体检 2 条 (schematic_netlist 域, 避开近期 waveform 专项)

### ① BlConnEquivCheck-001 [NA-reconfirm no GAP]
- trace: victorq@hfeg0pkn002 mc49, DRAM BL 阵列 SPICE 网表连接等价性检查(bl_conn_equiv.py)
- judge_layers=[L0,L1], k_check=16, contract=return True/raise AssertionError(合规)
- check 16cond(a-p): subprocess 跑候选 on hidden B(dram_bl_array_B.sp) + anti-hardcode A-vs-A cross-input guard(cond o: A-vs-A 必须 n_unpaired=0/n_diff=0/n_pairs=7, 击穿 B-hardcode stub) + 3-seed md5 确定性(cond p) + summary 结构化字段(cond d-j: n_sub1=7/n_sub2=9/n_pairs=5/n_equiv=4/n_diff=1/n_unpaired1=2/n_unpaired2=4) + unpaired 集合精确匹配(cond k,l) + pair conn_equiv 真假值(cond m,n)
- 验证: REF 16/16 PASS ✓; negative_selftest 5 neg ALL FAIL(NEG_RC=0): fake_empty→(c), fake_print_expected→(o A-vs-A guard 命中), fake_core_deleted→(f-k), naive_no_normalize→(f-k), naive_value_compare→(g,h,m) ✓
- **right-shape-wrong-value stub**(stub_always_equiv: 真 parse SPICE + 真 normalize + 真 pair by name, 但 conn_equiv 恒 True 不查拓扑) → FAIL (g) n_equiv==4[got 5] + (h) n_diff==1[got 0] + (n) TBTop conn_equiv==False[got True]; **PASS** (o) A-vs-A guard(self-compare 全 equiv 正确) + (p) determinism + (d-j) 结构计数值 + (k,l) unpaired 集合 + (m) kcellBLx4 equiv=True. 证 check 验**等价性判定值**非仅形状=有牙 ✓
- realbin=0(纯 Python SPICE 文本解析+拓扑比较, 无 EDA 工具二进制); §7.4 PASS(非 vision, 网表文本解析无看图降级)
- 判据=判分不实质依赖真实 EDA 工具产物(文本解析即可)+诚实离线化+check 有牙 → **LIVE-NA reconfirm**(与 r1 旧判一致, 无 GAP)

### ② CellTopologyClassifyProduce-001 [NA-reconfirm no GAP]
- trace: harrywu@hfeg0plg72 mc265, TRC 信号链 cell topology 分类工具(cell_topology_classify.py: parse_spice + classify)
- judge_layers=[L0,L1], k_check=16, contract=return True/raise AssertionError(合规)
- check 16cond(①-⑯): import 候选模块 + 跑 parse_spice+classify on hidden B(b_topo.sp) + A-prime anti-hardcode cross-check(aprime_topo.sp: 同名 subckt 不同拓扑 → 分类必须不同, ⑬-⑯) + B 6 subckt 分类精确值(②-⑦) + feature 检测(⑧ current_mirror count≥2/bias_net, ⑨ cross_coupled_pmos pair_nets, ⑩ gate_chain_taps n_stages≥3/has_mux, ⑪ analog_bias_nets) + shuffle 确定性(⑫)
- 验证: REF self-test PASS 16/16 ✓; negative_selftest 3 neg(print_only/core_deleted/hardcode_a) ALL FAIL ✓
- **right-shape-wrong-value stub**(stub_ctc_always_stdgate: parse_spice 正确解析 6 subckt 名+实例, 但 classify 恒返 {'classification':'standard_gate','features':{}}) → FAIL ②③④⑥⑧⑨⑩...(AMP/LVL/DLY/MIR2 应非 standard_gate + 4 feature 全缺) + ⑭⑮⑯(A-prime LVL/DLY/BUF 应非 standard_gate); **PASS** ①(6 名解析对) + ⑤⑦(BUF/NAND 恰好 standard_gate 巧合) + ⑫(determinism) + ⑬(A-prime AMP 恰好 standard_gate 巧合). 证 check 验**分类值+特征**非仅形状=有牙 ✓; 且 A-prime anti-hardcode 是真测(巧合通过 ⑬ 证明非"任意不同答案即过")
- realbin=0(纯 Python SPICE 解析+拓扑分类, 无 EDA 工具二进制); §7.4 PASS(非 vision, 网表文本分类无看图降级)
- 判据=判分不实质依赖真实 EDA 工具产物(文本解析即可)+诚实离线化+check 有牙 → **LIVE-NA reconfirm**(与 r1 旧判一致, 无 GAP)

## 守红线
- 未改 check.py/断言/阈值/条件/prompt/assets/case JSON, 未碰别 shard 文件
- 无口径变更不登记 live_eval_changes.tsv
- TSV 2 行 tag 推迟(contention 消后补, 同 r2421/r2431 策略)
- review 52→54/485, NA 30→32

## .75 可达性
- 本轮纯 Python 本地验证(realbin=0), 未触发 .75 实跑; MEMORY 历史 .75 REACH_OK 维持
