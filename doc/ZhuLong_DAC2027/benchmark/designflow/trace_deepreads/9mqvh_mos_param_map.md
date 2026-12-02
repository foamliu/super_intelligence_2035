# Deepread: 9mqvh — MOS device parameter mapping (drvqa2gl22_cell_map.il)

**Session**: 1795684729407_9mqvh.messages.json
**User**: hairuizh @ hfeg0plg53
**mc**: 48 (schematic:125;cmos:108;netlist:36;virtuoso:28;cellview:19)
**Size**: 1.1MB, 202 msgs (dict format: version/updated_at/agent/sessionId/messages/system_prompt)
**Domain**: schematic_netlist (D-pure)
**Fresh**: completely untouched (D=0, all shards=0)

## 用户意图（完整对话流）

用户 hairuizh 在构建 Virtuoso SKILL 工作流 `V0_CMOS/s_dev_params_workflow`，做 CMOS 器件参数自动化。本 session 两个主要任务：

### 任务1 (msg 1, 25): check_save_lib.il — 批量库 Check & Save
- 用户要写脚本批量对一个 library 的每个 cell 的 schematic 做 Check and Save，打印所有报错
- agent 用 `schCheck(cv)` + `dbSave` + `dbMarkerQuery` 实现
- bug fix: `m~>layerName` 返回 `(nil nil)` 列表而非字符串，`%s` 格式化报错 → 改用 `%L` 格式化

### 任务2 (msg 31-189): drvqa2gl22_cell_map.il — MOS 参数映射（本 case reframe 来源）
- 修改脚本：固定 TECHLIB/hlmc22ull → 可配置 liba/libb
- 每检测到 pmos/nmos，打印 liba 中 w/l/nf、libb 中 w/l/nf、映射后 w/l/nf
- **逻辑演进**（用户多次修正表述）：
  1. (msg 66/67) 指定目标lib、参考lib、liba、libb；扫描目标lib每个cell，对nmos/pmos：
     - 已替换：打印参考lib + 目标lib的 w/l/nf
     - 未替换：打印参考lib + 目标lib当前 + 映射后目标lib的 w/l/nf
     - 对应MOS：cell名+instance名完全相同
  2. (msg 111) 未替换时不直接采用参考lib的值，而是以参考lib的值为准执行映射
  3. (msg 112) 已替换时参考lib和目标lib的mos instance名相同，但cell名按映射关系对应（不是同名）
  4. (msg 142) 打印内容包含pmos/nmos的cell名称
  5. (msg 155) 参考lib打印的cell名称应是它自己的，不是目标lib的
  6. (msg 162/163) 约束：目标lib替换后的 w/nf 不应大于2u，若大于2u则nf+1直至≤2u；额外给wf赋值为w/nf；打印信息多出wf一项
  7. (msg 189) 参考lib的nf无值(nil)则视为1

## 映射规则表 (drvqaMapTable)
- 组1 (g1): W = round(rW * coef / 150n) * 150n (对齐150nm网格), L = 40n (固定), nf = ref_nf
- 组2 (g2): W = rW / coef, L = rL / coef, nf = ref_nf
- 表项示例: ntn→nuhvt_ckt(g1,2.0), ptn→puhvt_ckt(g1,1.111), ntn_lvio→nulvt_ckt(g2,0.855)

## 关键 SKILL API
- `dbOpenCellViewByType(lib cell view nil mode)` 打开cellview
- `schCheck(cv)` 检查schematic（报错输出到CIW）
- `dbSave(cv)` 保存
- `leReplaceAnyInstMaster(inst lib cell view)` 替换instance master
- `dbFindProp(obj name)` / `schReplaceProperty` 设置属性
- `dbMarkerQuery(cv bBox)` 查询错误标记
- `drvqaParseDim` SPICE尺寸字符串解析（"1.2u"→米）

## reframe 方案
- reframe为纯Python: `mos_param_map.py` 读design JSON (cells/instances/mapping)，输出report JSON
- A(可见): design_A.json (INV_A/BUF_A, 2 cells, 3 MOS)
- B(hidden): design_B.json (NAND2_B/BUF1_B/AND3_B, 3 cells, 5 MOS, 覆盖g1/g2/nil-nf/w>2u约束/replaced)
- LIVE-NA: 交付件是Python脚本+报告，无真实EDA工具依赖
- 13断言: g1对齐/g2除法/nil-nf→1/replaced检测/对应关系/w≤2u约束/wf=w/nf/ref-cell名/无A硬编码
