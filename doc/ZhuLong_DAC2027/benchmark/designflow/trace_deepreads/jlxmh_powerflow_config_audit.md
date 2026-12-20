# Deepread: 1790068406090_jlxmh — Power-Opt Flow Config Audit

> ⚠️ **CROSS-SHARD COLLISION — C-OWNED (2026-12-02 r2033 复盘)**
> 该 trace `jlxmh` (e0020134, layout_virtuoso) 属于 **C shard 域**（layout_virtuoso），
> **C shard 已 claim + 建成 case** `EDA-Eval-DesignFlow-PwrFlowConfigAudit-001`
> （C 台账 2026-12-02 21:40 记 case）。本 D agent 误做冗余 deepread（domain=layout_virtuoso
> 非 D 域）。**保留本 deepread 仅作笔记，D 不再追此 trace**。
> 教训同 ayy5p：deepread 前必须先查全 4 shard 台账确认 domain 归属。

- **trace**: `1790068406090_jlxmh` (e0020134@hfhds201, mc73, layout_virtuoso)
- **source**: `/home/e0020134/.cline/data/sessions/1790068406090_jlxmh/1790068406090_jlxmh.messages.json` (580KB, 92 msgs)
- **keywords**: virtuoso:347; .gds:88; drc:85; cellview:27; dbget:26; dbopencellviewbytype:25; cadence:18; calibre:16

## 用户真实意图

用户 e0020134 在跑一个 **Virtuoso 寄生电阻（IR Drop）优化迭代 flow**（RsCalc → AutoVia → PowerFill 闭环），参考项目在 `/home/e0014566/test_layout_rscalc_flow_19`。用户把参考配置整个 copy 到自己的 `PowerAnalysis` 目录，**只改了 `common.config` 的 `libName`/`cellName`**（换成自己的新库 `auto_qx_case1` / 新 cell `BCenterCA`），其余 3 个配置文件原样照搬。

用户连续问：
1. 从零跑这个 flow 需要哪些输入、怎么执行（msg 8）
2. 没拷 `parse_rvn.sh`/`.cmd` 有没有影响（msg 28/42）
3. OA 版图数据在哪、怎么确认有没有 RTEXT（msg 28/47）
4. **`cellName` 要不要改、还有哪些要改**（msg 78/85）← 核心交付意图

agent 的核心价值（msg 91）：对照读完 4 个配置后，列出**另外 3 个配置文件里残留的 6+ 处旧库名/旧路径**清单（rscalc.config 的 useExistGds/gdsFile、run_autovia_config.il 的 strminLib/runDir/outLibName/outCellName、run_powerfill_config.il 的 strminLibCfg/outLibName/outCellName），逐条给「行号 + 现状 + 应改成 + 原因」。

## 配置文件结构（ref，4 个）

| 文件 | 作用 | 共享参数来源 |
|---|---|---|
| `common.config` | 三工具共享参数（process/project/libName/cellName/viewName/targetReduction/maxIterations）| 单一真相源 |
| `rscalc.config` | RsCalc 专属（pwrNets/version/runDir/metalOption/useExistGds/gdsFile/checkPoints）| libName/cellName 从 common 读 |
| `run_autovia_config.il` | AutoVia 专属（pwrnets/strminLib/runDir/outLibName/outCellName/via 类型）| libName/cellName 从 common 读 |
| `run_powerfill_config.il` | PowerFill 专属（workDir/powerName/strminLibCfg/outLibName/outCellName）| libName/cellName 从 common 读 |

## 残留 stale 引用（用户只改 common.config 后，其余 3 文件未改）

ref common.config: `libName="auto_austin_case1"`, `cellName="Array16G_T_rscalc_via1"`
用户 common.config: `libName="auto_qx_case1"`, `cellName="BCenterCA"`

**rscalc.config 残留**:
- `useExistGds = "Yes"` → 应 "No"（指向旧 cell 的 GDS）
- `gdsFile = "/rundata/.../Array16G_T_rscalc/Array16G_T_rscalc.gds"` → 旧 cell 路径

**run_autovia_config.il 残留**:
- `strminLib = "auto_austin_case1"` → 应 "auto_qx_case1"
- `runDir = "/rundata/.../auto_austin_case1/Array16G_T_rscalc"` → 旧库+旧cell路径
- `outLibName = "auto_austin_case1"` → 应 "auto_qx_case1"
- `outCellName = "Array16G_T_rscalc_via1"` → 应 "BCenterCA_via1"

**run_powerfill_config.il 残留**:
- `strminLibCfg = "auto_austin_case1"` → 应 "auto_qx_case1"
- `outLibName = "auto_austin_case1"` → 应 "auto_qx_case1"
- `outCellName = "Array16G_T_rscalc_opt1"` → 应 "BCenterCA_opt1"

## reframe（case 形态）

**L1-offline 配置审计脚本**。交付 `config_audit.py`：读一个配置目录（4 个配置文件），从 `common.config` 提取 canonical libName/cellName，扫描其余 3 个配置文件，找出所有**与 canonical 不一致的 stale 库名/cell名/路径引用**，输出结构化 `audit_report.json`。

**判分牙**：hidden-B 用不同 lib/cell + 不同残留模式（部分文件干净、部分脏、不同 key 脏），check 跑脚本验 JSON 结构 + 逐条 finding 正确性（file/line/key/category/suggested_value）+ 无假阳性 + 退化提交 FAIL。

- judge_layers = [L0, L1]（LIVE-NA：纯静态配置文本解析，不依赖真实 EDA 工具产物）
- domain = layout_virtuoso
- trace_source = {user: e0020134, host: hfhds201, session_file: 1790068406090_jlxmh, match_count: 73, real_task_summary: "Virtuoso IR-Drop 优化 flow 配置审计：用户 copy 参考配置后只改 common.config 的 lib/cell，需找出其余 3 个配置文件里残留的旧库名/旧cell/旧路径引用并给修正清单"}

## 教训 / 注意

- 用户实际目录 `/home/e0014566/Desktop/PA_0922_LJ/PowerAnalysis/` 已被 NFS purge（不可达），case 附件用 ref 配置 + 文档化改动重建（trace 里 agent 读到的内容完整保留）。
- 派生 cell 名（`<cell>_via<N>` / `<cell>_opt<N>`）合法不同于 cellName，审计需区分「派生基名匹配」vs「残留旧 cell」。
