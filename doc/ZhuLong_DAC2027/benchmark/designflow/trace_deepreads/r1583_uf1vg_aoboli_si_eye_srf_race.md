# r1583 deepread — aoboli/uf1vg (SI eye tool .srf cache race fix)

**Session**: 1795767205090_uf1vg.messages.json · aoboli @ hfeg0plg11 (172.16.8.177) · mc20 · 71 msgs / 168KB
**Scan**: ssh_eda_search_20261130_041358, broader hspice-present + peek-content rescan (r1583 methodology fix to r1581/r1582 first-keyword-dominant false-negative).
**Domain verdict**: B-spice (spice_sim). Real hspice SI eye-diagram sim tool; .srf cache-race diagnosis+fix+verify flow.

## User intent (this session)
1. (context summary continuation) overall si-eye-autotest tool build
2. "之前srf竞争abort是什么原因" — diagnose .srf race
3. "按照这样修改" — apply fix
4. "重新跑一遍验证" — re-run verify

## Root cause & fix
- hspice derives rational-fit `.srf` cache filename from S-param **model name** (`S_DRAMPKG`→`s_drampkg.srf`).
- Old templates hardcoded `S_DRAMPKG`/`S_SOCPKG` → all 16 netlists shared 2 cache names → parallel LSF first-build race → `**error** writing to .../s_drampkg.srf ***** job aborted`.
- Fix: inject `@@SRF_TAG@@` = `<DIR>_CH<X>_B<0|1>` per netlist → model names `S_SOCPKG_<TAG>`/`S_DRAMPKG_<TAG>` → unique `.srf` per netlist → no race.
- Edits: generate_netlists.py (SRF_TAG mapping), DX5_RD/WR_tmpl.sp (mname+.Model use @@SRF_TAG@@), SKILL.md doc.
- Verify: re-ran generate_netlists.py → 16 netlists in netlist_srfverify/; _check_srf.py confirms 2 models/file, mname==.Model, unique tags; run_sim.py --generate-only → spice_LSF.py; bsub + poll → 16/16 .tr0 generated, no abort.

## Artifacts retrieved (from host via ssh)
- 16 netlists in /rundata/SIPI/aoboli/ai_test/netlist_srfverify/ (accessible, not .75 EACCES)
- grep of mname/.Model across all 16 confirmed unique SRF_TAG per netlist (RD_CHA_B0..WR_CHD_B1)
- 2 full netlists grabbed (RD_CHA_B0, WR_CHD_B1) as structure anchors

## Reframe (produce case)
SI 网表 S-param 模型标签唯一性审计器 (SiSpiceSrfTagAuditProduce-001, spice_sim [L0,L1], 14 conds):
- parse .Model/mname/filename → check model_count(==2)/mname-.Model-consistent/tag-format/tag-filename-match/no-residual/cross-file-uniqueness → audit_report.json
- visible A = 8 real-structured DX5 netlists (all correct); hidden B = 8 netlists with 6 isolated bug classes (no-tag/mismatch/residual/tag-mismatch/missing-model/collision)
- check.py 14 assertions on hidden B; REF PASS + 4 negs FAIL (distinct first-fails); §4.9(a)(b)(c) all FAIL
- SKIP_RUN=1 build pipeline OK (B.jsonl 648→649, attachments copied, workdir leak self-check passed)

## Methodology note
r1581/r1582 declared B-spice NEW-user pool exhausted via first-keyword-dominant filter. r1583 broader hspice-present + peek-content fix FOUND uf1vg (first kw=netlist but trace is genuine hspice SI tool) → exhaustion conclusion was a false-negative. Pool NOT exhausted; peek-content is required for B-domain judgment.
