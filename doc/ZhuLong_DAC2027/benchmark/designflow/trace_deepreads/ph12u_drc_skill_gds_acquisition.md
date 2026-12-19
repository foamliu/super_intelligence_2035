# ph12u — Aether DRC skill §2 三模式 GDS 获取扩展（deepread）

**trace**：`1796107748979_ph12u` · user `hongfeil` · host `hfeg0pgn002` · mc 456
· session `/home/hongfeil/.cline/data/sessions/1796107748979_ph12u/1796107748979_ph12u.messages.json`（219 msgs / 1.0MB / agent=lead）
· keywords: drc:4719 / calibre:872 / lvs:255 / aether:62 / netlist... (verilog=0, C-domain fresh)

## 用户意图（多轮）

1. **MSG 0**：读取 `/home/hongfeil/Desktop/zl/skill/drc_test/skill.md`（Aether 平台 DRC 完整
   操作 skill，Calibre / Argus 双流程，2952 行）。
2. **MSG 8**：问 skill 是否用到 `/home/felixw` 路径下文件。
3. **MSG 15（主任务）**：扩展 GDS 获取方式——原 Stream Out GDS 降为**备选**，新增两种：
   - **模式 B（默认）**：给 lib/cell/view，用「抽 gds 的 skill」抽 gds，落到运行路径下，跑 DRC；
   - **模式 C**：给已经抽好的 gds 文件，直接跑 DRC。
   cell 名 `$cellName`：用户指定则用之；未指定则
   `calibredrv -a layout peek $gds -topcell` 查（`$gds` = 用户提供或 skill 抽出的）。
4. **MSG 113/114**：用户未提供运行路径 → 提示用户提供运行路径。
5. **MSG 119**：继续。

## agent 实际产出（48 次 editor）

- 重写 skill.md §2 为「**GDS 获取（三模式 + cell 名解析）**」：
  - **§2.0 总览**：三模式优先级表（C=1 用户提供 gds / B=2 默认 skill 抽取 / A=3 备选
    Stream Out）+ cell(TOP) 名解析规则（用户指定→用之；否则 calibredrv peek）+ lib/cell/view
    全参数化（`A_felixw_test`/`test1` 仅案例取值）+ 运行目录不随 cell 变。
  - **§2.1 模式 C**：`test -s "$GDS"` 直接用用户 gds，跳过抽取/Stream Out。
  - **§2.2 模式 B**：`invoke_gds_extraction_skill` 抽到 `$RUN/$TOP.gds`；**回退规则**——skill
    不可用/失败 → 回退 §2.3 模式 A。
  - **§2.3 模式 A**：`asOut` Stream Out（原逻辑降为备选），含 `-libDefFile`（避 ASSTRM-10009）。
  - **§2.4 cell 名解析**：`calibredrv -a layout peek $gds -topcell`。
  - **§2.5 常见错误**。
- 写 `validate_skill.py`（结构校验：code fence 平衡 / TOC anchor / 必需 header 存在）。
- 写 `remove_and_count.sh` / `rm_temp.sh`（清理临时文件 + 行数统计）。

## 真实工具/路径/指标（不脱敏）

- skill 文件：`/home/hongfeil/Desktop/zl/skill/drc_test/skill.md`
- 运行目录：`/proj/drgqx/V0/agentdir/felixw/DRC_test`（Calibre）/ `DRC_test_argus`（Argus）
- 案例取值：lib `A_felixw_test` / cell `test1` / view `layout`
- layerMap `/apps/imctf/libs/dfii/cxmtG4C/current/layer.map`、
  objMap `.../object.map`、libDefFile `/proj/drgqx/V0/workdir/felixw/lib.defs`
- 命令：`asOut -lib -cell -view -gds -logFile -convertPinTo geometryAndText -maxVertex 4000
  -layerMap -text cdba -subMasterInfix _CDNS_ -objMap -libDefFile`；
  `calibredrv -a layout peek $gds -topcell`；`invoke_gds_extraction_skill`

## 合成 case

**EDA-Eval-DesignFlow-GdsAcquisitionModePlanner-001**（physical_verify / L1 / B 档）

抽取可离线判分子任务：实现 GDS 获取「决策器」`plan_gds_acquisition(params)->dict`——
按 §2.0 三模式优先级（C/B/A）+ cell 名解析（cell 指定→用之；否则 calibredrv peek）+
run_path 提示，输出 mode/gds/top/needs_peek/peek_cmd/commands/fallback_to/errors。

- **A（可见）**：`A/scenarios_a.json` 4 例（A_felixw_test/test1/DRC_test...）。
- **B（hidden）**：8 场景 + 3 随机种子，名字与 A 不同（libB/nand2/PROJlib/adder_top...）反硬编码。
- **check.py**：11 条独立断言 [a]-[k] + 3-seed 随机反硬编码。
- **negatives**：empty_shell（返回 {}）/ print_expected（硬编码 A3 stub）/ core_deleted（删
  模式选择，恒 mode C），三假全 FAIL distinct（[a]/[a]/[e]）。
- 自验：negative_selftest RC0；eval/run_one.sh SKIP_RUN 框架加载 OK（C jsonl 777→778），
  workdir leak 自检通过（§4.8）。

trace_source = hongfeil / hfeg0pgn002 / 1796107748979_ph12u.messages.json / mc456。
