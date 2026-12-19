# trace_deepread: 1795939707721_vx6nm — AAPG stdcell dummy 执行（pipeline driver）

> trace: `1795939707721_vx6nm` (ellawu@hfeg0pnd002, mc=196, domain layout_aether)
> 亲缘: 与 `v8gyz`(mc=60, 需求澄清→AAPG_dummy_tool.md 规格书) 是同一工具的「规格→执行」姐妹段。
>   `v8gyz` 已落 case `EDA-Eval-DesignFlow-AapgDummySpecGen-001`(spec 生成器)。
>   本 trace 落 **执行/driver 生成**姐妹 case `EDA-Eval-DesignFlow-AapgDummyRunnerGen-001`。

## 1. 用户真实意图
`/home/ellawu/agentdir/decqa/V0/agent_generated_scripts/AAPG_dummy_tool.md 根据这个命令 给当前打开的版图添加 stdcell dummy`
→ 读规格书 AAPG_dummy_tool.md，对**当前打开的版图**跑 stdcell AA/PG dummy 填充流水线，落到存档子 cell。

## 2. 真实工具链（assistant 实际跑通的血脉）
环境 proj=decqa / ver=V0 / process=cxmtG5_CIP / project=decqa，库 `ella_train`，cell `and2Fx3_gut`。

关键发现链：
1. `run_code` 沙箱 `import pyaether`(小写) 失败 → 实为 `import pyAether as ae`，**存活 pyAether 引擎可达**。
2. `mdeGetCurrentLibCellView()` 返回空 `()`（headless 引擎无 GUI 窗口）。
3. `emyDesign_getOpenDesigns()` 返回 21 个 db 对象；逐个 `db.libName`/`db.cellName` 枚举 →
   20 个 TECHLIB 子 cell（PCU_Z_P/PCU_N_P/plug/ntn…）+ **1 个用户设计 `ella_train/and2Fx3_gut`**(index 5)。
   → 当前打开版图 = `ella_train/and2Fx3_gut`（与规格书 §12 验证 cell 完全一致）。
4. 本机 `VCO=aok` vs PATH 里 calibre 是 `aoi` build → 本机直跑报错；**必须 `bsub -I -q pv`** 落 aoi 计算节点。
5. bsub 前**必洗环境**（agent 注入的 libstdc++ GLIBC_2.18 污染计算节点 res 守护）：
   `env -u LD_LIBRARY_PATH -u PYTHONPATH -u LD_PRELOAD -u MALLOC_CHECK_ bsub -I -q pv calibre …`（勿 `env -i`，否则找不到 lsf.conf）。

## 3. driver `run_aapg_current.py`（assistant 产出的真实交付件）
固定常量 LIB=ella_train / CELL=and2Fx3_gut / PROCESS=cxmtG5_CIP，分阶段执行（`--only <stage>`，`.stage_*` marker 断点续跑）：

| stage | 命令 | 关键点 |
|---|---|---|
| asout | `asOut -lib ella_train -gds <runDir>/and2Fx3_gut.gds -cell and2Fx3_gut -view layout -logFile strmOut.log -convertPinTo geometryAndText -maxVertex 4000 -layerMap <LAYERMAP> -text cdba -subMasterInfix _CDNS_ -objMap <OBJMAP>` | lib/cell→gds |
| prepdeck | `cp <deck> <runDir>/`；`sed -i 's,LAYOUT PATH.*,LAYOUT PATH "<gds>",'`；`sed -i 's,LAYOUT PRIMARY.*,LAYOUT PRIMARY "<cell>",'` | 只改 PATH/PRIMARY |
| fill | `env -u LD_LIBRARY_PATH -u PYTHONPATH -u LD_PRELOAD -u MALLOC_CHECK_ bsub -I -q pv <CAL> -drc -hier -turbo 4 <deck> 2>&1 \| tee run_calibre_I.log`；失败退本地 `<CAL> -drc -hier -turbo 4 <deck>`；判 `grep '^ERROR'` 无命中 | 环境洗净+LSF |
| verify | `AA_PG_DUM.gds` 存在且 >68B（空=合法空，spec 边界②） | |
| asin | `asIn -lib auto_pgdm -gds <runDir>/AA_PG_DUM.gds -techLib TECHLIB -logFile strmIn.log -layerMap <LAYERMAP> -overwrite -scaleTextHeight 0.001` | 覆盖入存档库 |
| tagprops | 存活 pyAether 引擎直调（血脉 AddPropForCell 等价）：`dbOpenCV("auto_pgdm","and2Fx3_gut_auto_pgdm","layout",mode="a")` → 逐 inst `dbSmashInst(inst,32)` → 逐 shape：`AT4.DUMMY2`→`dbCrtProp(rect,name='removeFlag',value="Stdcel_Fill_AADummy2")`、`PG.DUMMY`→`"Stdcel_Fill_PGDummy"` → `dbSaveCV`+`dbCloseCV` | removeFlag 打属性 |
| filelist | 写 `StdCellAddDummy_CellList`（`auto_pgdm/and2Fx3_gut_auto_pgdm  OK`）+ `AAPG_dummy_result.json` 结构化返回 | |

## 4. 实测产物（msg[153-164]）
- runDir `/proj/decqa/V0/workdir/ellawu/AAPG_dummy_runs/and2Fx3_gut_current_r1`：asout/prepdeck/fill/verify/asin/filelist 全 RC=0。
- `AA_PG_DUM.gds` 非空；`strmIn.log` 0 errors；archive cell `auto_pgdm/and2Fx3_gut_auto_pgdm` 存在。
- tagprops 实测：`TAGGED total=8 AA=2 PG=6`（2×AT4.DUMMY2 + 6×PG.DUMMY，与规格书 §12 一致）。
- 验证 archive：`archive dummy: {'AT4.DUMMY2': 2, 'PG.DUMMY': 6} total= 8`，AA prop sample=`Stdcel_Fill_AADummy2`。
- **原 design `ella_train/and2Fx3_gut` 未被改动**（mtime 11-27 不变），archive 11-29 16:28 新建。不回填成立。

## 5. case 化决策
- **形态**：code-gen design_flow（生成 pipeline driver `aapg_dummy_runner.py`，`--dry-run` 产 plan.json：命令序列+tagprops pyAether 代码+结构化返回模板+CellList），与姐妹 spec-gen 同形态、可移植判分。
- **judge_layers**：`["L0","L1"]`（纯 Python oracle，dry-run 校验生成的命令/代码/模板，不依赖实跑 calibre）。
- **A/B**：A=trace 真值(cxmtG5_CIP/decqa/ella_train/and2Fx3_gut)；B=隐藏(cxmt28G/cellqa/ella_train_b/nand3Fx2_ut)，反硬编 A≠B + 幂等。
- **sibling_cases**: `EDA-Eval-DesignFlow-AapgDummySpecGen-001`（spec 生成器，同 user/project，不同 trace v8gyz）。
- ≥12 条独立断言：zip/编译/stdlib、dry-run 出 plan、stages 顺序、asout/prepdeck/fill(洗净 bsub+本地 fallback)/asin 命令各字段、tagprops pyAether 代码(dbOpenCV+dbSmashInst+dbCrtProp+removeFlag+dbSaveCV)、result_template 字段、CellList 行、反硬编(B 含 B 参数不含 A 参数)、A≠B、幂等。
- 3 negative：empty_shell / print_only(硬编 B 输出,被 A≠B+幂等杀) / hardcoded_A(被反硬编杀)。
