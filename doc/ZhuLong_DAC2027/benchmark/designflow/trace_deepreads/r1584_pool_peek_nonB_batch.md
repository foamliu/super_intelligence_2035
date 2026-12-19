# r1584 pool-peek batch — fresh NEW-user spice-present top-6 (0 GOLD)

**Round**: r1584 (2026-11-30) · 造题主线 pool-reverify · 0-case round
**Method**: r1583 broader hspice-present + peek-content 二次判域 (fix to r1581/r1582 first-keyword-dominant false-negative)
**Pool source**: `cands_deep.tsv` (1107 broader hspice/finesim/spectre-present) dedup vs trace_ledger_B touched (1717) → 426 fresh → 105 fresh NEW-user (user not in any B case). Sorted by spice_count desc.
**.75 reach**: eda_flow open_session r1584 秒级 (hfhds201); ssh peek 6 hosts via `python3 -` remote parse; close_session cleaned.
**Peek count**: 6 this round + 4 (r1583) = **10 cumulative ≥ §止损 peek≥10 satisfied**.

## Peek results (top 6 fresh NEW-user spice-present)

| sess | user@host | mc | spice | peek verdict | domain | ledger action |
|:--|:--|--:|--:|:--|:--|:--|
| 1795485667814_15381 | ethan1y@hfeg0plg16 | 131 | 392 | SPF parasitic cap-load doc-Q&A (aether-tool-qa / cimi-kb / RAG search_apis skills only, no sim) | eda_other (NOT B) | parked r1584 |
| 1795423914985_9zgu9 | han1liu@hfeg0plg11 | 152 | 83 | "你是否会HFSS建模" + .s30p S-param — HFSS EM modeling Q&A, EM not circuit spice | eda_other (NOT B) | parked r1584 |
| 1795664260536_86lsz | caozhang@hfhds208 | 44 | 64 | 2× finesim /rundata workdir paths + "慢的" (sim-perf debug Q&A), 22 msgs / 1 user msg, thin + /rundata EACCES risk | spice_sim (thin, NOT GOLD) | parked r1584 |
| 1792836135136_zpb6g | keviny@hfeg0plg74 | 44 | 57 | "/anasimpro-gui-start" — anasimpro GUI/tool-launch Q&A | eda_other (NOT B) | already parked (re-confirmed) |
| 1790063869978_wotp5 | e0024597@hfeg0plg89 | 136 | 36 | ERC ercSetup.tcl gen from volt.csv (physical_verify) | physical_verify (NOT B) | already parked (re-confirmed) |
| 1792135280846_sr426 | jackliu@hfeg0plg101 | 166 | 72 | ncsim .trn verilog x-state fighting debug (digital waveform) | waveform (NOT B) | already parked (re-confirmed) |

## Verdict

**0 GOLD B-spice/char candidate** in this batch. 5/6 are clearly non-B domains where hspice/finesim/spectre appears as a side keyword (SPF parasitic Q&A / HFSS EM / GUI launch / ERC tcl / verilog waveform), 1/6 (caozhang) is a thin finesim sim-perf-debug Q&A unsuitable for case synthesis (22 msgs, 1 user msg = a paste of 2 paths + "慢的", no deliverable artifact, /rundata EACCES risk).

## Methodology notes
- **Path pattern confirmed**: cline sessions live at `/home/<user>/.cline/data/sessions/<sid>/<sid>.messages.json` (per-epoch subdir). Earlier flat-path assumption wrong.
- **messages.json is an object** `{"version","messages":[...]}`, not an array — peeker must use `d["messages"]`.
- **User text wrapped in `<user_input mode="plan">...</user_input>`** tags — peeker strips tags to extract intent.
- **Dedup normalization gap**: ~3 ledger rows store session with `.messages.json` suffix in `shard_row` col; bare-slug dedup missed them. They were already parked — no harm, but ledger normalization could be tightened.
- r1581/r1582 first-keyword-dominant "exhaustion" remains a FALSE NEGATIVE (r1583 proved with uf1vg), but this batch's 6 peeks all landed non-B — consistent with "broader hspice-present pool is mostly non-B-dominant traces where spice is side keyword". GOLD B-spice finds are rare; need continued peek-content scanning of remaining ~99 fresh NEW-user candidates (or fresh scan / mc<5下沉).

## Next step
Continue peek-content scan of remaining fresh NEW-user candidates (99 left after this batch's 6), or trigger new 698-machine scan for fresh summary, or sink to mc<5. §止损 peek≥10 now satisfied (10 cumulative), so a 0-case pool-reverify round is legitimately closeable.
