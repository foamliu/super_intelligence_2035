# 2hhci — thomasz@hfeg0pkn001 — phmv PHY.101 diagnose

- session: `1796092791506_2hhci.messages.json` (414KB / 99 msgs, mc162)
- user: thomasz @ hfeg0pkn001
- domain: eda_other (Totem Pathfinder-SC IR/EM 分析)
- claim: r1899 (eda_other, mc162) · case: r1900 → `EDA-Eval-DesignFlow-PhmvPhy101DiagnoseProduce-001`

## 用户意图（3 轮 act-mode）

1. `/rundata/totem/drgqa/IR/20260902_RevC/WOWTOP_IDD5B_6400_X8_final_sc/ 看下为啥elmv和nv都跑完了，phmv就报错`
2. `为啥db/elmv#v1/aplmmx_sc 没生成.gds.config，这个文件不是elmv过程中生成的吗`
3. `/rundata/totem/drcoa/IR/20261015/DDR5TOP_IDD4_9200_X8_TT1.166v98c/db/elmv/aplmmx_sc/ 这个项目是正常的。比较一下两边的elmv的aplmmx.log`

## agent 工具链 / 关键产物

- `list_allowed_files` + `read_files` 扫 run.log / run_fix.py / ttsc_args.py / aplmmx.config / gds2db/WOWTOP.gds.config
- `read_files` gp.1/gp.3 run.log + Worker17.log → 定位真正 FATAL
- `editor` 写 inspect_totem{1..10}.sh + `run_approved_command shell-runner` 跑 grep/find/strings
- `RAG_MCP_Server__search_apis` 查 create_physical_model_view gds config（超时）
- `editor` 写 cmp{1..5}.sh 对比正常项目 DDR5TOP

## root cause（agent 三段递进结论）

### msg 53（初判）
phmv 报错跟 elmv/nv 无关，是 **GDS2SC 找不到 gds config 文件路径**。真正 FATAL 不在 run.log，在 `gp.3/Worker17.log:275`：
```
Command started: thpkgs_internal.gds2sc.physical_model_util.parse_gds_configuration(
    ..., 'db/elmv#v1/aplmmx_sc/WOWTOP.gds.config', ...)   ← 文件不存在
INFO<PHY.110>  GDS2SC: GDS Config parsing starts : text file based.
FATAL<PHY.101> Error in parsing the config file. Config file path is incorrect.
```
验证：`db/elmv#v1/aplmmx_sc/` 只有 *.gsc/*.spcdb，无 *.gds.config；`find . -name '*.gds.config*'` 只命中 `./gds2db/WOWTOP.gds.config`。三次 gp（gp.1→phmv/elmv、gp.2→phmv#v1/elmv#v1、gp.3→phmv#v2/elmv#v1）同一原因同一炸点。

### msg 76（修正）
`gds.config` **确实是 elmv 阶段生成的**（`write_to_ds_file elmv::gds_config` + file_list 登记 `F gds_config`），但 elmv 传给 phmv 的是 `spcdb_dir + 文件名`，而 `spcdb_dir` 指向 elmv 运行时的 gp 临时目录（`gp.N/aplmmx_sc.<tag>/`），elmv 存成视图后该目录不再可用，`db/elmv[#v1]/aplmmx_sc/` 下缺实体文件。phmv 用 `spcdb_dir + "WOWTOP.gds.config"` 拼路径 → 不存在 → PHY.101。gp.2 在手动改过 config 后仍失败 → 跟 config 内容无关，是文件不在那个位置。

### msg 98（决定性，对比正常项目）
对比正常项目 DDR5TOP 的 aplmmx.log，**决定性差异**：`OUTPUT_DIRECTORY ./aplmmx` / `GDS_SETUP_DIR ./gds2db` 是否被注释。
- 正常项目：两行**注释** → aplmmx 默认把 gds.config/gdsmmx/hierarchy 写进 `db/elmv/aplmmx_sc/`（spcdb_dir 自身）→ phmv 拼路径成立。
- 报错项目：两行**生效** → 产物被甩到顶层 `./gds2db/` → `db/elmv[#v1]/aplmmx_sc/` 缺文件 → phmv PHY.101。

修法：注释两行 + 重算 elmv（17h23m），或拷 `gds2db/WOWTOP.gds.config` 到两个 elmv 的 `aplmmx_sc/` 作快速验证 + 清半成品 `db/phmv*`/`db/macro*`。

## 抽象成 case

真实 `/rundata` 生产路径不可达（已被清理），按 trace 发现的结构合成自包含 miniature bundle：
- A 集 visible：WOWTOP，3 gp（gp.1/gp.2/gp.3），elmv+elmv#v1，Worker12/25/17
- B 集 hidden：DDRPLLX，2 gp（gp.1/gp.2），elmv+elmv#v1，Worker8/31
- 诊断信号：run.log（views saved + gp_terminate）+ gp.N/run.log（FATAL<PHY.101>）+ gp.N/Worker*.log（parse_gds_configuration 路径）+ aplmmx.config（OUTPUT_DIRECTORY/GDS_SETUP_DIR active vs commented）+ db/elmv*/file_list（gds_config/spcdb_dir）+ aplmmx_sc/ 缺 gds.config/gdsmmx/hierarchy + gds2db/<top>.gds.config 存在
- CLI `phmv_phy101_diagnose.py <run_dir>` → 14 键 JSON
- 14 断言数据驱动（check 独立解析 B）+ 反硬编码 K 注入闸门（注入 K gp + K elmv view）+ 4 negative 全 FAIL
- judge_layers=[L0,L1]，B 档 synthesized
