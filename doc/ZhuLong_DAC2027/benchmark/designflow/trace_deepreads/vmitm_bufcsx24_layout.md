# vmitm — bufCSx24 layout (深读笔记)

- **session**: `1795762774139_vmitm.messages.json`
- **user/host**: legendd / hfeg0plg78
- **match_count**: 315 (pyaether:576, schematic:297, dbopencv:166, drc:144, aether:138, transistor:74, lvs:68, rtl:52)
- **domain**: layout_aether
- **msgs**: 180 (3 user prompts)

## 用户意图演变
1. `[0]` "先读一下方法论，然后 bufCSx24 layout" — 读 stdcell_layout_method.md，按方法论画 bufCSx24 layout
2. `[60]` "看方法论了吗？" — 质疑 agent 是否真读方法论
3. `[74]` "按照方法论做啊，直接打开电路，然后分析" — 强调按方法论流程

## 真实数据（从 trace tool_results 提取）

### bufCSx24 schematic（stdcells_ac 库，I0/I1 cdf 参数，msg 50）
- I0（输入级 invCS）：ntn WN=4.530u nfN=3，ptn WP=8.151u nfP=3，L=0.162u
- I1（输出级 invCS）：ntn WN=18.120u nfN=12，ptn WP=32.604u nfP=12，L=0.162u
- 结构：A → I0(invCS) → net5 → I1(invCS) → Y，两级都接 vcc!/vss!/vbp!/vbn!
- bufCSx16 参考：I0 同 nf3，I1 更小 nf8

### bufCSx16 layout 模板几何（msg 52，Legendd 库实测）
- 实例：I0|M0 ntn @ (0.29, 0.403)，I0|M1 ptn @ (0.29, 3.539)，I1|M0 ntn @ (2.49, 0.403)，I1|M1 ptn @ (2.49, 3.539)，I_spacer @ (0, 0)
- M0U/MT2 列中心 x：0.29, 1.37, 2.49, 3.57, 4.65, 5.73, 6.81 → pitch ≈ 1.08
- ntn_y=0.403, ptn_y=3.539

### bufCSx24 最终布局状态（msg 176）
- 5 实例：I0 ntn/ptn nf3，I1 ntn/ptn nf12，spacer width=10.177
- cell bbox：-0.832 -0.43 11.009 7.14
- 4 M0U pin rect @ (0.29, 2.725)/(3.03, 2.725)
- instTerms=[] —— LVS 级 device→net 绑定未完成（emyInstTermCreateWhenNeeded 未生效，session 结束时遗留问题）

### 方法论（stdcell_layout_method.md v2，msg 5）
- 库约定：schematic=stdcells_ac，layout=Legendd
- R0-1：只有 2 值可硬记（0.234 PG space；M0U 跨 3 track）；其余数值一律实时读
- 6 阶段：读 schematic→floorplan→pcell 属性→M0UAdd→电源/地→信号→pin/核对
- S1.3：spacer.width = min(最左 dummy 中心线) + max(最右 dummy 中心线)（min+max，非右−左）
- S4：4 管 M0UAdd 一律 'none'（全小写）
- S5：信号线一律 path（dbCrtPath），勿用 rect

## agent 工具链
list_allowed_files → read_files(methodology+辅助脚本) → run_approved_command(get-username) → SandBox_MCP_Server__run_code(pyAether: emyInitAether('adv') + dbOpenCellViewByType 读 schematic/cdf + 探索 ntn/ptn pcell 几何) → RAG_MCP_Server(get_api_details/search_apis 查 SDL/pcell 实例化/emyInstTermCreateWhenNeeded) → 内联 pyAether 脚本 dbCreateInst 放 ntn/ptn + 布线 + via + spacer + emyInstTermCreateWhenNeeded 绑 inst term

## L2.live 可行性判定
.75 沙盒 pyAether 仅有 PierceLib_test/018um_PDK，无 stdcells_ac/Legendd 库，无 ntn/ptn pcell master（同 artn9/r1608 先例）。headless 无 SDL。→ 真 layout build 不可行，做 L1 变体。

## 造题决策（L1 变体）
交付参数化 floorplan 规划器（纯 stdlib），从 schematic.json + template.json 算 bufCSx24 layout manifest（实例放置/列坐标/netlist/rails/spacer/bbox），严格遵循方法论规则。隐藏 B = bufCSx32（I1 nf16）验参数化（防硬编码 nf12）。check.py 13 断言（参数传播/pitch 从 template 读/列数=nf/stage 连续无 overlap/级联 netlist/4 rail/M0UAdd=none/path 线/spacer=min+max/bbox 一致）。
