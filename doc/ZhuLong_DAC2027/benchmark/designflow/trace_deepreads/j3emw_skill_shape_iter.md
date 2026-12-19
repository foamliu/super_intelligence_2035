# Deepread: 1795658883411_j3emw (e0048306@hfeg0plg88, mc117, layout_virtuoso)

## Trace flow
- user: "ni xianzai you naxie skill?" → agent lists available skills (eda_agent/virtuoso/spectre/argus-tool-helper/search/skill-creator...)
- user: "diaoyong search skilllai bianxie yige keyi zai virtuoso zhong yunxin de skill jiaoben" (use search skill to write a SKILL script runnable in Virtuoso)
- agent invokes `search` skill, builds local SQLite index (virtuoso_bridge.unified_search, 7312 doc entries), queries SKILL API docs
- agent picks feature: create layout shapes (rect+polygon+label) in cellview via dbCreateRect/dbCreatePolygon/leCreateLabel; verifies API signatures via RAG_MCP get_api_details
- user gives target: lacaa_adc/ADC_SAR_CDAC/schematic
- agent probes cellview via SandBox run_code SKILL: ddGetObj succeeds, cell has views (symbol/schematic_pcell/schematic_noparasitic/schematic/layout)
- agent flags mismatch (schematic vs layout), asks user; pivots direction to "iterate shapes/stats by layer/purpose"
- **session INCOMPLETE**: ends at msg 79 with agent searching APIs for shape iteration (search_apis "get all shapes in a cellview"). No final SKILL script delivered.

## Verdict: PARKED (not synthesized)
- incomplete session (no delivered reference script)
- L2.live verify blocked: SKILL sandbox (eda_flow run_code lang=skill host=virtuoso) init flaky — project `/home/e0031982/eda_sandbox_flow/skill_work` missing, `*Error* lowerCase: argument #1 should be string/symbol - nil` on startup, process exits before running probe code. Cannot reliably create/count cellview shapes for anti-hardcode verification.
- Could synthesize a self-contained L1 (Python parses cellview dump attachment) but diverges from trace's SKILL intent. Not pursued this round.

## Keywords (genuine C-domain, no false-match)
virtuoso:387 cellview:131 schematic:82 dbCreateRect:29 dbGet:26 lang:skill:7 dbShape:2 — real layout/SKILL session.
