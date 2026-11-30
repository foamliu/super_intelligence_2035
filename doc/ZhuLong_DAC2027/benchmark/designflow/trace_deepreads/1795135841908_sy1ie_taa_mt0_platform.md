# Deepread: 1795135841908_sy1ie (zongjiuh @ hfeg0pkn003, mc=53)

**Session**: `1795135841908_sy1ie.messages.json` (1132 msgs, ~1.5MB)
**User/Host**: zongjiuh / hfeg0pkn003
**Keyword profile**: .spi first-keyword (FineSim mt0 measure output); finesim context
**Domain**: spice_sim (shard B)
**Trace source**: real cline session, snapshot-cluster (one of 4 zongjiuh tAA-platform sessions: sy1ie/cnotb/66bx6/mcjdj — all share identical first user message; sy1ie is canonical/longest 1132 msgs, other 3 parked as dup siblings)

## Real task

zongjiuh 搭建 **tAA (DRAM RAS-to-CAS access time) 测量数据分析平台**: FineSim 跑 measure tAA 产出 `*.mt0` 测量文件, 用户要一个 parser + Makefile + HTML 报告:
- **Parse** `*.mt0`: 文件名 `tck<tck>_<freq>_<bank>_<pattern>_<corner>_<temp>.mt0` 编码 PVT; 内容 4 行 (2 注释 + 表头 26 列 + 数据 1 行); 后 11 列 = 时序参数 `CmdRdF2ChanCAC, ChanCAC2FarCAC, FarCAC2csl, csl2RdEnOn, RdEn2YsaEn, YsaEn2ECC, ECC2AbusRdEnN, AbusRdEnN2DPHalf, DPHalf2DbusCatT, DbusCatT2RdFi, tAA` (10 component delays + tAA 累积总和); 注释行带 operating conditions (pvdd2h/pvddq/VIL_CK/VIH_CK/pvblh/pvbll)
- **JSON manifest** `taa_data.json`: {project, version, measurements:[{filename, meta, conditions, timing}]}
- **HTML** `index.html`: 数据表(所有测量) + project/version 头 + tAA 统计/对比
- **Makefile**: parse / serve / summary 三 target
- 真实路径 `/rundata/ddgoa/V0/simdir/finesim/workdir/zongjiuh/simulation/zl/tAA`, 项目 DDGOA; 用户后续报 make parse 后 html 不显示数据 + make summary quoting bug

## agent-policy

zongjiuh's cline restricted to read_files/editor/run_approved_command (no direct shell). → 静态 `[L0,L1]` produce case (parser+HTML+Makefile generation, no real FineSim binary run needed in check; *.mt0 are text inputs).

## Case synthesis

- **task_id**: `EDA-Eval-DesignFlow-TaaMt0AnalysisPlatformProduce-001`
- **Concept**: tAA measurement data analysis platform builder (parser *+HTML+Makefile generator*, distinct from existing vincentz noise/Id deck cases and existing mt0 cases = xuelianf bisec_mt0 SM calc)
- **Interface**: `taa_platform.py <datadir> <out_dir> [PROJ] [VER]` → taa_data.json + index.html + Makefile
- **A** (visible): 8 .mt0 files, project DDGOA version 20261110_Mod6, tck 0.75/1.25/3.75 × banks B3/B4/B5 × corners FF/SS/TT
- **B** (hidden): 10 .mt0 files, project DDGOA version 20261120_Mod7, tck 1.5/2.0/2.5/3.0 × banks C2/D1/D2/E0 × corners FF/SS/TT, timing ~1.15x A scale, different conditions
- **judge_layers**: `[L0,L1]` (pure-python parsing + JSON/HTML/Makefile structure assertions, no FineSim binary)
- **k_check**: 16 assertions (A: deliverable files + manifest schema + project/version + count + meta parse + 11 timing values + conditions + tAA=sum invariant + html table/rows/project/version/summary/compare + Makefile parse/serve/summary/.PHONY; B: rerun success + same standard + html/mk structure; determinism; anti-hardcode)
- **negatives**: 4 (empty/print_only/core_deleted/hardcode_a); trio distinct; all FAIL

## r1596/r1597 pool finding

r1596's "B-spice fresh pool exhausted" conclusion was **based on first-keyword hspice/finesim/spice-dominant only** — it MISSED `.spi` first-keyword sessions. r1597 broadened the first-keyword set to include `spectre/.spi/.sp/nanospice/primesim` → found 14 candidates, 4 FRESH (all zongjiuh@hfeg0pkn003 .spi first-keyword tAA-platform cluster). 1 used (sy1ie), 3 parked as dup siblings. **The B-domain fresh pool is NOT exhausted — prior scans had a first-keyword coverage gap (.spi/spectre not included).** Future pool scans MUST include spectre/.spi/.sp/nanospice/primesim first-keywords, not just hspice/finesim.
