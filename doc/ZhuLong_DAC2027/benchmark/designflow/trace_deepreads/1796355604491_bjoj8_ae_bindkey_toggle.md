# Deepread — 1796355604491_bjoj8 (legendd @ hfeg0plg89, mc393)

**Domain:** eda_other (Aether pyAether bindkey/LSW automation)
**Case built:** EDA-Eval-DesignFlow-AeBindkeyCfgToggleProduce-001 (shard A, L1 produce-task reframe)

## User intent (verbatim, U#0)
> 写两个aether 快捷键的配置，第一个， 快捷键r 功能是LSW layer set 选ALL，Used, 当前层选择 PG，
> 快捷键T， 功能是LSW layer set 选y， 当前层选择 y3, 第二个配置， 快捷键r 功能是LSW layer set
> 选HB， 当前层选择 HLP, 快捷键T， 功能是LSW layer set 选base， 当前层选择 AT4:PCH。
> 然后再写一个脚本，使用快捷键Tab , 切换前面2个快捷键配置

Two Aether bindkey configs + a Tab toggle that cycles between them.

## Assistant deliverable (trace gold)
Researched three pyAether APIs (verified signatures via search_apis/get_api_details + sandbox test):
- `aeSetBindKey(appType, key, cmd)` — bind keyboard shortcut
- `aeSetActiveLayer(layerName, purpose='drawing', isVisible=False)` — set active layer
- `lswChangeLayerSet(group, ctrl=False)` — switch LSW layer-set

Delivered 3 scripts (config1 / config2 / toggle). Sandbox-verified:
- `aeSetBindKey` binds `r`, `T`, `Tab` (returns True)
- `aeSetActiveLayer` returns True for `PG` and `AT4:PCH`
- `lswChangeLayerSet` returns False only because no layout open in sandbox (signature correct)
- Tab correctly cycles cfg1 -> cfg2 -> cfg1 -> cfg2

## Configs (A, from trace)
| config | key | layer_set | current_layer |
|--------|-----|-----------|---------------|
| cfg1   | r   | ALL,Used  | PG            |
| cfg1   | T   | y         | y3            |
| cfg2   | r   | HB        | HLP           |
| cfg2   | T   | base      | AT4:PCH       |
toggle key = Tab

## Case reframe (§5 produce-task)
Generalized to a parameterized module `bindkey_config_tool.py` exposing:
- `setup_bindkey_configs(configs, toggle_key="Tab", app_type="layout") -> int`
- `toggle() -> None`
- `get_current_config_name() -> str|None`

check.py injects a STUB `pyAether` (records aeSetBindKey/aeSetActiveLayer/lswChangeLayerSet),
imports the SUT module, drives setup + toggle on hidden `configs_B.json` (3 configs metal/via/poly,
keys q/w, toggle F5 — tests wrap-around), and asserts the recorded call sequence.

## Hidden B
3 configs (A has 2 → tests wrap): metal(q/w→M1set,M1/M2set,M2), via(→V1set,V1/V2set,V2),
poly(→POset,PO/GTset,GT). toggle=F5. A-specific values (PG/y3/HLP/AT4:PCH/ALL,Used/HB/base/y/Tab)
must NOT leak; B-specific values must appear.

## Self-verify
- reference_submit.zip: 16/16 PASS
- negatives (empty/print_only/core_removed/hardcoded_a): all FAIL (exit 1)
- §4.9 trio (empty/print_only/core_removed) all FAIL
- inlined `test` field byte-identical to reference check.py

## Why this trace (selection rationale)
Clean single-deliverable intent (3 small scripts), fully checkable via API-call recording,
generalizes cleanly to hidden B (parameterized configs). Avoided the sprawling high-mc A-pool
traces (STD_Check cross-lib refactor, weekend auto-pipeline, DRC pattern tool, virtuoso CP analysis)
which are multi-step debug/refactor sessions unsuited to a 40-min single-deliverable case.
