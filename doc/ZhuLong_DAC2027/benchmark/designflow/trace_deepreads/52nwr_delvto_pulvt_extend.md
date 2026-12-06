# deepread — 1796278879975_52nwr (clarawu @ hfeg0pkn004, mc60)

## trace 元信息
- session: `1796278879975_52nwr.messages.json`（subdir 形式 `sessions/<sid>/<sid>.messages.json`）
- user/host: clarawu @ hfeg0pkn004
- keywords: netlist:334; schematic:62; hspice:62; virtuoso:1; transistor:1
- domain: schematic_netlist
- 58 msgs, 128KB

## 用户意图（真实 trace）
clarawu 维护 DDR4 DQ 输出 pre-driver 仿真网表的 `_delvto` 阈值偏移注入工具
`add_delvto_50mV.py`，位于
`/proj/m2701/V0_DDR4/workdir/clarawu/simulation/sim_DqOutTop_wo_channel/hspiceD/schematic/netlist/stimulus_file/`。

**原脚本逻辑**：读相对路径 `../netlist`，逐行扫描，对所有含 `nulvt_ckt`（NMOS 下拉
subckt）的行追加 ` _delvto=-0.05`（−50mV Vth 偏移），已含 `_delvto=` 则跳过（幂等），
写到 `../netlist_delvto`。真实网表 149 nulvt_ckt / 92 pulvt_ckt。

**两轮对话**：
1. msg0 用户问"这个脚本在干嘛"→ assistant 读源码 + 探测真实网表（pkn005 automount
   子目录路径），统计 nulvt_ckt 149 处，解释脚本作用。
2. msg31 用户要求"在原来功能基础上增加：把网表里 pulvt_ckt 的器件都在行尾增加
   `_delvto=0.05`"。

## assistant 工具链与产物
- read_files 原脚本 → list_dir 探测 `/rundata/m2701/.../netlist/stimulus_file/`（policy
  read-only）→ search_files `nulvt_ckt` → 探测 `pulvt_ckt`（92 处，均无 `_delvto=`）
- 因目标目录 policy 只读，把修改后脚本写到 `/home/clarawu/add_delvto_50mV_modified.py`
- 搭 `drive_test.py`：复制真实网表到 `_deltest/netlist` + 脚本到 `_deltest/stimulus_file/`，
  chdir 后 `from add_delvto_50mV_modified import main; main()`，端到端验证
- 结果：149 nulvt 加 -0.05 + 92 pulvt 加 0.05 = 241 行修改 ✓
- msg51 用户报 `IndentationError: expected an indented block`（粘贴时多行中文 docstring
  缩进丢失）→ assistant 把 docstring 改单行 `#` 注释消除缩进脆弱性，复跑通过

## 最终修改后脚本（msg55）
```python
def main():
    input_file = '../netlist'
    output_file = '../netlist_delvto'
    ...
    for line in lines:
        stripped = line.strip()
        if 'nulvt_ckt' in stripped and '_delvto=' not in stripped:
            line = line.rstrip() + ' _delvto=-0.05\n'; modified_count += 1
        elif 'pulvt_ckt' in stripped and '_delvto=' not in stripped:
            line = line.rstrip() + ' _delvto=0.05\n'; modified_count += 1
        new_lines.append(line)
    ...
```
关键点：substring 匹配（任意含 `nulvt_ckt`/`pulvt_ckt` 的行）、幂等（`_delvto=` 已存在
则跳过）、`elif` 互斥、符号 nulvt=-0.05 / pulvt=+0.05、相对路径 `../netlist`+`../netlist_delvto`。

## 可造题性
L1（纯 stdlib Python 文本处理，不需真跑 EDA 工具）。deliverable = 修改后脚本
`add_delvto_50mV_modified.py`。check 把脚本放进 stimulus_file/ + 隐藏网表 B 放上级，
run 后验 `../netlist_delvto`。hidden B 用不同实例名(XMpd*/XMpu*)+ 不同计数(3 nulvt +
2 pulvt 待改)+ 2 行已带 `_delvto=` 检验幂等 + 其它器件行检不变性。硬编 A(149/92/XM0)在
B 上必 FAIL。

## 交付
- case: `EDA-Eval-DesignFlow-DelvtoPulvtExtendProduce-001`（schematic_netlist, L1）
- 12 断言, 3 假 FAIL distinct, reference PASS, SKIP_RUN=1 deploy clean
- test_sha256 = 7e4b2c0dc7914ccd4258d3c0fe1e8a95c72767e8311f1a9ab21cefb9e3219560
