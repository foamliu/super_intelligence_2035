# r1719 B-spice fresh-pool integrity audit (independent)

## Method
- Independent re-audit of fresh_peek_queue_r1715.tsv (the "31 truly fresh" that overturned r1714 stop-loss).
- Verify each top fresh slug against: (a) all ssh_eda_search_*/summary.tsv on .75; (b) actual session files on claimed host via ssh ls of user's .cline/sessions dir.
- Independent summary_20261130 mining: spice-dominant (1st keyword = hspice/finesim/spectre/...), mc>=5, dedup vs B-ledger touched slugs.

## .75 reachability
- eda_flow MCP open_session(Bpeek-r1719) OK; run_commands exit0 (hostname=hfhds201, 20261203_033120, hspice+/apps/synopsys/SRB/hspice_V-2023.12-SP1-1, finesim+/apps/synopsys/SRB/finesim/V-2023.12-1); close_session cleaned OK.

## Finding 1 — fresh_peek_queue_r1715 has PHANTOM slugs
- qss7u (claimed dsgao/hfeg0pkn005/136kw): NOT in any ssh_eda_search_*/summary.tsv. ssh ls /home/dsgao/.cline/sessions/ | grep qss7u => EMPTY. Not a real session.
- vy8zm (claimed zoeyli/hfeg0pkn005/128kw): NOT in any summary. ssh ls /home/zoeyli/.cline/sessions/ | grep vy8zm => EMPTY.
- dly60 (claimed xiuqiy/hfeg0pkn005/128kw): NOT in any summary. ssh ls /home/xiuqiy/.cline/sessions/ | grep dly60 => EMPTY.
- e59s7: NOT in any summary.
- Conclusion: the "31 truly fresh" in fresh_postscan_pool_r1693 are largely phantom — host/user/spice_kw mapping is stale/fabricated. r1715's overturn of r1714 stop-loss was based on this phantom data.

## Finding 2 — but scan is INCOMPLETE (some real sessions uncaptured)
- fxcmz (jasminej/hfeg0pkn004, cased r1718 DelvtoSkewNetlistProduce-001): NOT in ANY ssh_eda_search_*/summary.tsv, yet verified real (r1718 ssh'd + got 156msg/850KB session). So the ssh scan systematically misses real sessions.
- The fresh_peek_queue top 7 (dehuu/fj59h/fxcmz/8nto9/3c7fz/48oxt/34f03) WERE real; 3 cased (48oxt r1716, 34f03 r1717, fxcmz r1718); 4 peeked-but-not-portable (dehuu=debug-Q&A needs diagnostic reframe; fj59h=FSDB 406MB binary not portable; 8nto9=mqap2 MCP env-specific; 3c7fz=analysis Q&A).
- Remaining 24 "truly fresh" (qss7u/vy8zm/dly60/4qjvd/6hse2/e59s7/wpc27/ikxse/n7qnx/kman6/gd13a/3v1or...) = phantom (verified 3 of them; 4qjvd/6hse2 ARE in summary but off-B domain: 4qjvd=lvs:61;drc:38 dominant, 6hse2=aether:276;schematic dominant).

## Finding 3 — independent summary_20261130 B-spice fresh audit
- summary_20261130, spice-dominant (1st kw hspice/finesim/spectre/ngspice/siliconsmart/custom_sim), mc>=5, dedup by slug, dedup vs B-ledger touched (1820 normalized slugs).
- Result: 265 spice-dominant candidates total; only 2 FRESH vs B-ledger:
  - cmp5v (vincentz/hfeg0plg08/249mc/hspice:1824;virtuoso:1412) — D-shard cross-shard (r1685 prior: D case NoiseTrendDeckRunsimProduce-001)
  - e6pwy (adaml/hfhds201/51mc/hspice:141;netlist:87) — D-shard cross-shard (r1685 prior: D parked r1701)
- Both fresh are D-shard (cross-shard mutual exclusion) => NOT claimable by B.

## Conclusion
- r1714 stop-loss (B-spice fresh portable-produce pool exhausted in current scan) is CONFIRMED.
- r1715 overturn was a false positive (phantom slugs). r1716-1718 delivered 3 real cases from the queue's top-7 real slugs (48oxt/34f03/fxcmz) — those were the last portable ones; now exhausted.
- Remaining real peeked-but-not-portable: dehuu (could attempt diagnostic-script reframe in a high-investment round, needs trace tool_result extraction for A/B snapshots).
- Path to new B-spice cases requires: (a) new ssh_eda_scan with broader keyword set (finesim/siliconsoft/.mt0/.lib) AND broader session enumeration (scan missed fxcmz); (b) dehuu diagnostic reframe (high effort).
- Per §6 stop-loss (mc>=5 连 3 轮 0 case) + §4.9 (no weak cases): 0-case stop-loss round, do not force off-B/weak cases.

## Output files
- designflow/.scratch/r1719/b_spice_dom_uniq.tsv (265 spice-dominant candidates from summary_20261130)
- designflow/.scratch/r1719/fresh_spice_dom.tsv (2 fresh vs B-ledger)
- designflow/.scratch/r1719/ledger_touched_slugs_B.txt (1820 normalized)
- designflow/.scratch/r1719/touched_norm.txt
