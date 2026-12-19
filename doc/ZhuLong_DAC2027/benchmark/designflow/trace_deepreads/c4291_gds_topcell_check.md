# trace_deepreads/c4291_gds_topcell_check.md

**Session**: 1795483836502_c4291.messages.json
**User**: e0049141 (wzliao) on hfeg0pkn002 (10.129.2.11)
**mc**: 94 (lvs:5731/.gds:1953/pdk:1347/.spi:899/netlist:54/.cdl:8/gdsii:3)
**Size**: 459 KB / 90 messages, interactive desktop session, exit_code=1 (failed_external_process_exit / stale_session_reconciler)
**Model**: deepseek-v4-flash via cxmt-mwik7hbjpbiy
**Started**: 2026-11-24 01:30, **Ended**: 2026-11-27 06:21 (spanned ~3 days)

## 用户场景
CXMT ALS PDK TV1_DBC 的 LVS QA 流程目录：
`/rundata/lacaa/TV1_DBC/ALS_PDK/lvs/wzliao/lvsqa/ALSQA_LVS_V0.5a_20261119/FSQA/cal/`
用户在该 cal/ 目录下逐项做 QA 检查。

## 对话流（90 msgs，6 个 QA 子任务）

### 子任务 1: spi_out 目录 warning 扫描 (msg 0-16)
- 用户原话: "spi_out 帮我检查一下这个目录下的spi文件中有哪些文件文本中有warning"
- agent 写 `/home/e0049141/scan_warning.py`，用 python-runner profile 跑，扫描 163 个 .spi 文件，23 个含 warning（全是 `** WARNING: LAYOUT CELL <name> was renamed to __<name> in the layout netlist`）
- 用户多次重跑：163→23 warning，141→1 warning (rhi_fs.spi)，141→0 warning（文件被重新生成，warning 消失）
- 还查了 error/renamed 关键词，全 0

### 子任务 2: config vs GDS 目录器件名比对 (msg 17-31)
- 用户原话: "检查一下这个config文件中的器件gds名称是否与.../lvs_property_check/GDS这个路径下的器件gds名称一致"
- config 是文件不是目录，格式: `<xxx.gds>, <cell>, <xxx.spi>, <cell>` 每行
- agent 写 `/home/e0049141/compare_gds.py`，config 引用 111 个 GDS 名，GDS 目录有 X 个
- 发现 `dnwdio_fs_lvs.gds` 在 config 引用但 GDS 目录没有（目录里是 `dnwdio_fs.gds`，少了 `_lvs` 后缀）

### 子任务 3: 3 个 GDS 文件字节级比对 (msg 43-55)
- 用户原话: "比较/GDS和/GDS_to_SPI中rt_mom_2t_fs_0d96V.gds和rt_mom_2t_fs_1d32V.gds和rt_mom_2t_fs_1d98V.gds这三个gds文件是否一致"
- agent 写 `/home/e0049141/compare_gds_files.py`，做 size + SHA-256 + 逐字节比对
- 第一次：3 个全不一致（大小差 +4612/-1360/+128 B）
- 重跑后：3 个全一致（/GDS 目录文件被更新同步了）

### 子任务 4: 两个 mapping 文件格式对比 (msg 74-81)
- 用户原话: "mymap 和 mapping 这两个文件的格式有什么区别吗"
- A=mymap (xwshen/.../10_double_count_check): 表头 `conducting layers`(空格), 636 行, 20 行有 `MASK=` 第三列, 无 SUBSTRATE
- B=mapping (wzliao/.../data/double_count_check): 表头 `conducting_layers`(下划线), 625 行, 全 2 列, 7 行 SUBSTRATE 目标层
- agent 写 `/home/e0049141/compare_map_format.py`

### 子任务 5: CDL 目录 spi warning 扫描 (msg 56-73)
- 同子任务 1，换目录到 CDL/，141 个 .spi，第一次 23 个含 warning，重跑后 0 个

### 子任务 6: GDS 文件名 vs topcell 名一致性检查 (msg 82-89) ← **本题来源**
- 用户原话: "帮我检查一下这个路径下的gds文件的名称和topcell是否一致"
- 路径: `.../data/double_count_check/GDS`
- agent 写 `/home/e0049141/gds_topcell_check.py`:
  - 解析 GDSII 二进制: STRNAME(0x0606)=cell 定义, SNAME(0x1206)=SREF 引用
  - topcell = 定义过(STRNAME)但从未被引用(不在 SNAME 集合)的 cell
  - 与文件名 basename 比较
  - 174 个 .gds 文件，174/174 全部 match
- 输出格式: 逐文件 `文件名 -> topcell`，按 match/mismatch/multi/error 分类

## 本题提取
选子任务 6（GDS topcell vs filename 一致性检查），因为：
1. 真实用户意图（LVS QA 的 device library 命名一致性检查）
2. 交付物是脚本（script-deliverable），check() 有牙
3. 涉及 GDSII 二进制解析（STRNAME/SNAME 记录），不是简单文本匹配
4. topcell 判定逻辑（defined but unreferenced）有算法深度，可设计 multi_top/mismatch/nested 层次等多种 case
5. trace 溯源完整（真实用户/路径/工具/产物）

## 改造手法
- analysis-QA → script-deliverable reframe: 用户原话是"检查一下...是否一致"，agent 交付了脚本 + 跑出结果。本题要求交付脚本本身，check() 在 hidden-B 上跑脚本验证
- hidden-B 设计: 12 个合成 GDSII 文件（用 gds_gen.py 生成），9 match + 1 mismatch + 2 multi_top，含 3 层嵌套层次（nested_subckts）防"只看第一个 STRNAME"的偷懒解
- A/B 结构不同: 不同 cell 名、不同 mismatch 目标、B 含 4-top 文件，防硬编码 A 答案
- LIVE-NA: 纯 Python 离线解析 GDSII 二进制，不依赖真实 EDA 工具，judge_layers=[L0,L1]
