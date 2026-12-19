# Deepread: kwbc0 — _delvto netlist drop diagnosis + HSPICE empirical verification

**Trace**: 1796021291959_kwbc0 (adaml @ hfhds201, mc=188, spice_sim)
**File**: /home/adaml/.cline/data/sessions/1796021291959_kwbc0/1796021291959_kwbc0.messages.json (1.24MB, 221 msgs)

## User intent (verbatim)
> 我给device加的property，为什么抽网表的时候抽不出来

adaml (m2701 DDR4 project, HLMC 22nm ULL) added `_delvto` property to MOSFET instances in Virtuoso schematic (Test/invFx10, TSPC_RVT). Netlister drops it silently. Wants root cause + fix.

## Agent tool chain (key turns)
1. **msg0-29**: Probe pyAether/Aether env — locate `pythone` interpreter at `/apps/empyrean/tools/aether_new/bin/pythone`, fix LD_LIBRARY_PATH pollution, import `pyAether`, init `emyInitAether`
2. **msg30-79**: Open OA design via pyAether `openDesign` — discover `lib.defs` is 0-byte empty file, use tmp workdir with correct lib.defs. Read instance properties on Test/TSPC_RVT/schematic (~100 props per MOSFET)
3. **msg80-130**: CDF audit — dump CDF `instParameters` whitelist for hspiceD. Compare instance props vs whitelist. **Root cause found**: `_delvto` NOT in CDF instParameters → netlister silently drops it. CDF has `delvto_user` (dead param, model doesn't recognize it)
4. **msg131-155**: Screenshot reading — see Virtuoso Schematic Editor editing `Test invFx10`, confirms NM0 (nlvt_ckt) has `_delvto = nVth_shift` property
5. **msg155-190**: User correction: "m2701 model默认调整Vth的参数是_delvto". Agent verifies model files: `delvto_user` grep = 0 hits, `_delvto` appears in 20 `main ... delvto = _delvto` pass-through lines. `nlvt_ckt` subckt formal params: `l w multi nf` (no `_delvto`)
6. **msg195-220**: **HSPICE empirical verification** — 3 experiments:
   - RUN1: per-instance `_delvto=0.05` → X1 id=101.33µA vs X2 baseline=123.51µA (18% drop, Vth up)
   - RUN2: global `.param _delvto=0.05` → X1=X2=101.33µA (matches per-instance)
   - RUN3: per-instance `_delvto=nVth_shift` (variable) → same as RUN1
   - Conclusion: HSPICE accepts instance-line `_delvto` even though not formal subckt param

## Root cause
PDK CDF `instParameters` whitelist for hspiceD doesn't include `_delvto` → netlister drops it. CDF has `delvto_user` (which model doesn't recognize) — PDK CDF ↔ model card mismatch. PDK lib owned by `lpdkadmin`, adaml has no write access.

## Key deliverable (trace)
Diagnostic report + 3 HSPICE test decks at `/home/adaml/_delvto_test/` (deck_inst.sp, deck_global.sp, deck_var.sp + .lis outputs). Evidence for PDK team ticket.

## Reframe kernel (benchmark case)
**Empirical parameter-acceptance probe via HSPICE**: Given a self-contained SPICE model file (subckt with `_delvto` → `delvto` internal pass-through) and candidate param names, write a tool that runs paired HSPICE decks (baseline vs with-param) and classifies each param as accepted (Id changes beyond threshold) or rejected (no effect). This captures the core EDA skill from the trace: using HSPICE to empirically verify which non-formal params the model actually accepts.

## Portability
- Model file: self-contained Level-1 NMOS (built-in HSPICE model, no external lib). `_delvto` → `delvto` pass-through preserved from real trace.
- HSPICE: available on .75 sandbox (V-2023.12-SP1-1, license 14875/15000)
- No project-specific paths needed
- L2 (real HSPICE sim)

## Hidden B design
- Different subckt (nrvt_ckt vs nlvt_ckt), different Vto/W/L
- Extra accepted param `_dwfac` (W scaling factor, w_eff = w*multi*_dwfac)
- Different candidate list (6 params: 4 accepted, 2 rejected)
