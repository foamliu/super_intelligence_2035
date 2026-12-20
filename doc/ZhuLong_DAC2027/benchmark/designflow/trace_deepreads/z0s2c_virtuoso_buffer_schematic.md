# z0s2c deepread — e0048306@hfeg0plg88 Virtuoso buffer schematic creation

**Session**: 1795657400287_z0s2c.messages.json (250KB / 94 msgs)
**User/host**: e0048306 / hfeg0plg88
**mc**: 119, keywords: virtuoso:350;cellview:173;schematic:146;netlist:66;pdk:48;spectre:39;cadence:37;dbopencellviewbytype:35
**Domain in fresh pool**: spice_sim (vdom=0.391) — **MISCLASSIFIED, real domain = schematic/Virtuoso (C-shard)**

## Task flow

1. **msg0**: User invokes `netlist` skill (Spectre/SPICE netlist semantic cleanup) — provides context/skill instructions.
2. **msg1-30**: Assistant tries to set up virtuoso-bridge connection (env files, bridge config at 172.19.21.226:65057, find virtuoso-bridge package). Environment setup — infrastructure.
3. **msg31**: User invokes `virtuoso` skill (operate Cadence Virtuoso via bridge: SKILL, CIW, schematic, ADE Maestro).
4. **msg32-42**: Assistant confirms task = create CMOS inverter chain buffer schematic in Virtuoso. Asks design questions (CMOS inverter chain vs source follower). User confirms CMOS inverter chain.
5. **msg38-40**: Connects via SandBox MCP run_code (SKILL). Virtuoso IC23.1-64b confirmed.
6. **msg44-62**: Lists 46 libraries via `ddGetLibList()`: PDK libs (DBCP51H170L6W25T6LVT/SVT/ULVT, stdcell_h170), design libs (lacaa_work/adc/bandgap/common/custom_logic_cell/divider/efuse/esd/gpio/ldo/pll/psensor/tsensor/vsensor), basic/connectLib. Searches for nmos/pmos — **not found** (DBC digital backend, uses std cells + analog layout pcells).
7. **msg64-74**: Finds std cells: INVD1-D12 (inverters), BUFFD1-D12 (buffers), CLKINVD/CLKBUFFD. Proposes INVD chain for buffer.
8. **msg76-78**: Inspects INVD2 symbol via `dbOpenCellViewByType`: nets = I/ZN/VDD/VSS (terms nil on symbol, instantiated on reference).
9. **msg88-92**: Inspects existing `lacaa_custom_logic_cell/Full_Adder_LVT_2X` schematic: 15 instances, masterView=symbol, libs=lacaa_custom_logic_cell. Learns std cell instantiation pattern.
10. **msg92**: Proposes 3-stage INVD1→INVD2→INVD4 buffer chain (ports I/OUT/VDD/VSS).
11. **msg93**: Session terminated (code_sidecar_sigterm) before schematic creation.

## Portability assessment

**NON-PORTABLE for B-shard (spice_char)**:
- Requires live Virtuoso connection (virtuoso-bridge, EDA Bridge server 172.19.21.226:65057)
- Requires access to PDK libraries (DBCP51H170L6W25T6LVT) + design libs (lacaa_*)
- Deliverable = Virtuoso schematic cellview (inherently Virtuoso-bound, not a portable script/output)
- Real domain = schematic/Virtuoso (C-shard), NOT spice simulation/characterization
- No spice simulation performed (spectre:39 keywords from skill docs, not actual sim runs)
- Same user (e0048306) has prior B cases (CdlInstReportGen, HierFlattenCSV) — this session's task kernel is independent but non-portable

## Conclusion

**PARK as non-B**: Virtuoso schematic creation, requires live Virtuoso + PDK, domain mismatch with B spice_char. No portable produce kernel extractable (the task is inherently live-Virtuoso schematic creation, not offline analysis/scripting).
