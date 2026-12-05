# fj59h — tr/tf rail-referenced pair comparison (dsgao @ hfhds201)

- session: 1795771870410_fj59h.messages.json
- user: dsgao, host: hfhds201, match_count: 161, domain: spice_sim
- case_id: EDA-Eval-DesignFlow-TrTfRailMeasPairCmp-001 (shard B)

## Real task (529 msgs)

dsgao 做 ra_latch_check 验证：需要对一组 u/v 信号对（preeqb/eqmsab/isoab/ocenab/sanenab/sapenb）
做 rail-referenced 的 tr/tf 比较，判断每对里哪条边更快（u 还是 v）+ skew。原始信号来自
/proj/drcpa 的 FSDB 波形文件（二进制，沙箱不可达）。

Agent 产出 `measure_uv.meas` 脚本，关键工程手法：
1. `.option finesim_measout=1` —— 让 FineSim/PrimeSim 输出 measure 结果到 .lis
2. `.meas tran <rail> find v(rail!) AT=0.1n` —— 取每条 rail 在参考时刻的电压值
3. rail-referenced TRIG/TARG VAL：阈值 = rail_lo + (rail_hi-rail_lo)*pct/100，
   用 `.param trlo_<pair>=vss+(vcc-vss)*0.1` / `trhi_<pair>=...*0.9` 预算，
   再在 `.meas ... VAL=trlo_<pair>` 引用（par('...') 在 TRIG/TARG VAL 里 HSPICE 报语法错误）
4. 每对 u/v 各一行 tr（RISE=1 TRIG lo→TARG hi）+ tf（FALL=1 TRIG hi→TARG lo）
5. pair-comparison：tr_u vs tr_v → faster=argmin, skew=tr_v-tr_u；tf 同理

## Reframe kernel

/proj/drcpa FSDB（二进制，不可达）→ 自包含 RC-network HSPICE deck：
- 每对 pair 的 u/v 信号 = PULSE 源经 R 驱动 C 节点（一阶 RC，tr/tf 物理可测）
- rails = vcc/vdleq/vss（.param + 电压源）
- .meas find v(rail_node) AT=meas_time（rail 电压参考）
- .param trlo/trhi 预算阈值 → .meas tran tr/tf TRIG/TARG VAL=param（par() 不可用）
- gen_deck + run_hspice + parse_lis(regex) + build_report(skew/faster) + write_csv

## Variant A (visible) vs B (hidden)

| | A | B |
|---|---|---|
| pairs | 5 (preeq/eqmsa/isoa/ocena/sanena) | 6 (preeqb/eqmsab/isoab/ocenab/sanenab/sapenab) |
| vcc | 1.2 | 1.1 |
| vdleq | 1.0 | 0.95 |
| meas_time | 0.1n | 0.2n |
| tran tstop | 50n | 45n |
| pulse pw/per | 15n/40n | 12n/32n |

B 多一对、rail 值/时间/pulse/pair 名全不同 → 防 SUT 硬编码 A。

## L2.live (real HSPICE V-2023.12-SP1-1 on .75)

22 assertions (12 static a-l + 10 live m-v):
- static: zip 完整性 / py_compile / CLI args / subprocess+hspice / .meas find v(rail) /
  TRIG+TARG+tr_/tf_ / regex parser / skew+faster / CSV columns / anti-hardcode-A /
  non-stub / no-leak
- live: HSPICE 产 .lis / CSV 产 / 行数=B pairs / rail FIND 可解析+vcc>0 /
  tr 物理有效(>0,<1us) / tf 物理有效 / tr_faster=argmin / .lis measure 行数 /
  B pair 名在 deck+A pair 名不在 deck(anti-hardcode-B2) / determinism

## Calibration issues & fixes

1. sanenab_v (RC=2.1k·1.4p=2.94ns) 在原 pw=6n 内到不了 90% → 加宽 B pulse pw 6n→12n/per 16n→32n/tstop 25n→45n；
   同理 A sanena_v (RC=2.2k·1.5p=3.3ns) pw 8n→15n/per 20n→40n/tstop 30n→50n
2. cond u anti-hardcode-B2 原用 `pn in deck_text` 朴素子串匹配，但 B pair 名 preeqb 包含 A 名 preeq →
   修正为 `pn+'_' in deck_text`（信号名前缀），区分 preeq_u(A 泄漏) vs preeqb_u(B 合法）

## Self-verify (.75)

negative_selftest: ref PASS 22/22, 3 negs (empty_shell/print_only/hardcoded_a) 全 FAIL。✓
