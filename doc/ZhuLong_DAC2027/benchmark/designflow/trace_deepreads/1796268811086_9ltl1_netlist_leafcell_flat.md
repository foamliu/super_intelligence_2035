# 深读 1796268811086_9ltl1 — netlist tiling leafcell 目录扁平化

- **trace**: e0046686 @ hfeg0plg49, mc=338, session `1796268811086_9ltl1`（227 msgs, team/spawn, glm-5.3-flash, cwd `/home/e0046686/project/autosim_uni`）
- **domain**: schematic_netlist（netlist tiling leafcell CDL/CSV/netlist 组织与查找）
- **任务文件**: `task_files/TASK_NETLIST_FOLDER_AND_FILE_REFACTOR.MD`

## 用户真实意图
重构 autosim netlist tiling 的 leafcell 目录查找逻辑：从多级目录 `{compiler}/{vt}/{process}/leaf.*` 改为**扁平文件名** `{compiler}/{bitcell}{compiler}_{vt}_{process}_LEAFCELL.{ext}`，仅一层 compiler 目录。核心规则：

1. **ALL 通配回退链**（vt/process 维度，bitcell 不通配）：精确 → `{vt}_ALL`? 不，实测顺序 = 精确 `(vt,process)` → `(ALL,process)` → `(vt,ALL)` → `(ALL,ALL)`（agent msg38 确认：`精确 → ALL_DBC → SVT_ALL → ALL_ALL`）
2. **per-compiler 文件扩展名**：1P=`.cdl`；2P=`.cdl`+`.csv`（csv 与 cdl 同 base 配对，**csv 缺失即失败** D2）；SP=`.netlist`(前仿)+`.cdl`(后仿)（两文件内容不同，**需要两个**）
3. **拼接结构单点可调**：`netlist_config.py` 顶部常量 `LEAFCELL_NAME_TEMPLATE`，改一处即换拼接结构
4. **显式 cfg 覆盖优先**：`LEAF_NETLIST.cfg` 显式条目优先于扁平名探测
5. **bitcell 别名表**（扩展，msg128-133）：`LEAFCELL_BITCELL_ALIASES = {compiler: {bitcell: [aliases]}}`，HCB→HC 共享文件
6. **bitcell=ALL 通配**（扩展，末尾兜底）：四个 bitcell 精确+别名都未命中时落 `{bitcell=ALL}{compiler}_{vt}_{process}_LEAFCELL`
7. **候选优先级**：精确 bitcell 链 → 别名链 → ALL 链（每层内保持 vt/process 四组合）
8. **未命中报错**：列出全部已尝试候选路径
9. **旧目录/旧文件一律不删**（D8，旧版工具还要用）

## assistant 实际产物
- 方案文档 `PLAN_NETLIST_LEAFCELL_FLAT.md`
- `netlist_config.py`：单点常量 + `leafcell_name_bases()` + `LeafNetlistConfig.resolve_files()` + `resolve_template_paths()` 扁平化 + `_create_hc1p` bitcell 透传
- `netlist_generator.py`：调用方切换 + 2P csv 缺失即失败 + 报错列候选
- `LEAF_NETLIST.cfg`/`_lk.cfg` 注释更新
- 数据迁移：6 个扁平文件 `HC2P_ALL_ALL_LEAFCELL.cdl/.csv`、`HC1P_ALL_ALL_LEAFCELL.cdl`、`HD1P_ALL_ALL_LEAFCELL.cdl`、`HCSP_ALL_ALL_LEAFCELL.netlist/.cdl`
- V1 单元 22 项 PASS / V2 回归字节级零差异 / V5b HD 冒烟 PASS

## reframe 方案（自包含、可判分）
SUT 写 `leafcell_resolver.py`：读 spec.json + LEAF_NETLIST.cfg + queries.json，按上述规则解析每个 query 的 leafcell 文件路径，输出 JSON。核心 EDA 推理 = 扁平名拼接 + ALL 回退链 + per-compiler 扩展名配对 + bitcell 别名/ALL + 显式覆盖优先 + 模板单点可调。**生产路径剥离（自包含 leafcells/ 树），诚实披露离线化**。hidden B 用不同 compiler/bitcell/vt/process + 不同树验证泛化与 anti-hardcode。

- check.py subprocess 跑 SUT resolver on hidden B，≥14 断言（精确命中/4 级回退/bitcell 别名/bitcell=ALL/2P csv 配对/2P csv 缺失 FAIL/SP 双 ext/显式覆盖优先/未命中报错列候选/模板可调/anti-hardcode A-token guard/3-run 确定性）
