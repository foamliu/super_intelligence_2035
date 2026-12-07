# pyAether-live 路径 de-risk 报告（C shard · 2026-12-08 r2375）

> 解锁 MosfetCellInventory-001 / ABMatchPlacementCheck-001 等 pyAether-live 重设计 case 的关键阻塞已消除。

## 一、问题

r2373 结论：clean-fit Lite L2.live 升级路径耗尽（7 oracle 用满），剩余 36 gap 需 (a) forge-queue pyAether-live 重设计 或 (b) 用户令重生成标准 GDSII fixture 或 (c) 新 oracle 工具。其中 (a) MosfetCellInventory/ABMatchPlacementCheck 被标 highest-value 但 deferred，因 pyAether 沙盒可达性未验证。

## 二、本轮探测结论：pyAether @ .75 可用 ✅

### 2.1 关键修正：模块名是 `pyAether`（大写 A），不是 `pyaether`

- `import pyaether`（小写）→ `ModuleNotFoundError`（这是历次 run_code 失败的根因）
- `import pyAether as pa`（大写）→ ✅ OK
- 佐证：`/apps/empyrean/tools/aether_new/tools/pyaether/labs/comm/pyaether_case_init.py` 首行即 `import pyAether as pa`

### 2.2 可用调用方式（经 eda_flow run_commands @ .75 实测通过）

```bash
export AETHER_ROOT=/apps/empyrean/tools/aether_new
export PYAETHER_HOME=$AETHER_ROOT/tools/pyaether
export PYAE_VER=3.9
export PYPLATFORM=linux26-x86_64
export AETHER_HOME=$AETHER_ROOT/tools/aether
export AETHER_OA_HOME=$AETHER_ROOT/openaccess
export OA_LIB_PATH=$AETHER_ROOT/openaccess/lib/linux_rhel60_64/opt
export EMPYREAN_HOME=/apps/empyrean
export EMY_AETHER_NO_CHECK_LIB_PATH=1
PYDIR=$AETHER_ROOT/tools/pyaether/3.9/linux26-x86_64/lib
PYTHONPATH=$PYDIR LD_LIBRARY_PATH=$PYDIR:$AETHER_ROOT/tools/aether/lib/linux26-x86_64:$LD_LIBRARY_PATH \
  /apps/empyrean/tools/aether/bin/pythone -c 'import pyAether as pa; ...' </dev/null
```

注意：`</dev/null` 必加（pythone 启动脚本会读 stdin，经 run_commands 跑会 hang，见 AGENTS.md §2 三个已知坑#3）。

### 2.3 实测输出

```
OpenAccess 2.2 is loaded from .../openaccess/lib/linux_rhel60_64/opt
Load OA TCL shared library (1) successfully.
Load initialize file 'emyLibInit.tcl' for library 'analog'.
Load initialize file 'emyLibInit.tcl' for library 'amsLib'.
LC_Check out license PY_AETHER version 1.0...
import OK
libs count: 4
open libs: ()
interesting: [analog]
```

- `dbGetAllLibs()` 返回 4 个库，含 `analog`（疑似有真 MOSFET 器件，待下轮 dbOpenCVByType 探测）
- `dbGetOpenLib()` 返回空（需显式 `emyLib.openLib("analog")` 或类似）
- `/tmp/pyaether_probe_out.txt`（历史 session 产物）显示更完整的库列表含 `reference_pdk`/`analog_lib`/`SIM_TEST_LIB` 等，证明历史 session 曾成功 open 库并遍历

### 2.4 已知 API 可用（search_apis 确认）

- `dbGetAllLibs` / `dbGetOpenLib` / `emyDMGetOpenLibs` —— 列库
- `dbOpenCVByType` —— 按 type 打开 cellview（read-only "r"）—— MosfetCellInventory 核心需求 ✅
- `aeDesignIsSchematic` —— 判 cellview 是否 schematic
- 注意 r1292 先例：`dbCreateLabel`/`dbGetInstByName`/`dbGetPinShapes` 沙盒缺（MosfetCellInventory 不需要这些，只用只读遍历 API）

## 三、对 MosfetCellInventory-001 的可行性评估

forge_fix_queue_C.tsv 已有详细重设计计划（pyAether API 只读访问 + 递归层级下钻 + check_live 双保险 oracle）。本轮 de-risk 确认：

1. **环境可达** ✅：pyAether @ .75 经 pythone+PYTHONPATH 可用，license PY_AETHER 可 checkout
2. **库存在** ✅：`analog` 库（+ 历史 `reference_pdk`）可作 visible A；需下轮探测其 cell 是否含 MOSFET（ntn/ptn pcell）
3. **API 可用** ✅：dbOpenCVByType(只读) + dbGetAllLibs 满足核心需求
4. **调用通道** ✅：check_live 可经 sess.run_commands 跑 pythone -c '...'（同 hspice/argus/VCS oracle 模式）

## 四、下轮（r2376）行动建议

1. 探测 `analog` 库 cell 列表 + 打开一个 schematic cellview + 遍历 instances 确认有 MOSFET pcell
2. 若 `analog` 不含 MOSFET，查 `/tmp/pyaether_probe_out.txt` 里的 `reference_pdk`/`analog_lib`
3. 确认 visible A 库后，建 hidden B 库（或同库不同 cell），冻结 golden inventory
4. 按 forge queue 计划建 check_live（pyAether 真跑候选脚本 + judge 侧独立遍历 oracle + 只读 hash 守卫）
5. 预估可解锁 MosfetCellInventory-001 + ABMatchPlacementCheck-001（同 pyAether-live 族），贡献 Lite-C L2.live +2

## 五、对 eda_flow run_code 后端的建议（infrastructure note）

`run_code(lang="pyAether")` 后端当前用系统 python3 (3.7.1) 且 `import pyaether`（小写）→ 必失败。建议后端：
- 改用 `/apps/empyrean/tools/aether/bin/pythone`
- 设 PYTHONPATH=`$PYAETHER_HOME/3.9/$PYPLATFORM/lib`
- 模块名用 `pyAether`（大写）
- 或至少文档化：调用方应改用 `run_commands` + pythone wrapper（本轮已验证可行）
