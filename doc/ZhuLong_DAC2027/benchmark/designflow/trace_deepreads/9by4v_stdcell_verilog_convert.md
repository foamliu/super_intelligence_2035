# Deep-read · 9by4v · stdcell Verilog 库转换 + 镜像对拍

- **session**: `1796208705146_9by4v` (subagent `agent_beb2be1c-7d85-43e4-bfe9-008551aa0cbc`)
- **user**: wellesc @ hfeg0pkn002 (10.129.32.75 侧)
- **mc**: 484 (verilog:1279; lvs:668; cmos:419; transistor:288; ... ) → A 域 digital/verification
- **trace**: `/home/wellesc/.cline/data/sessions/1796208705146_9by4v/agent_beb2be1c-*.messages.json` (333 msgs, 1.18MB)
- **scanned run dir**: `/home/wellesc/VerilogLib_Convert_Verify_V2/` (rules + examples + runs/run_20261202_185302/)

## 真实任务（U#0 原话摘要）

> 处理下列 20 个批次（G1 组）：digital_b01_CAT-A, digital_b03_CAT-A, digital_b07_CAT-G, digital_b12_CAT-A, stdcell_b01_CAT-B, stdcell_b03_CAT-C, stdcell_b06_CAT-B, stdcell_b10_CAT-A, stdcell_b20_CAT-A, stdcell_b30_CAT-A, stdcellac_b02_CAT-D ... stdcellac_b73_CAT-A
> 试点批次已验证有效的写法（digital 库首轮 7/8 PASS）：① buf 原语→inv_base×2 级；② invY*→invYx_base；③ 电源脚逐字按 org 接线；④ vlgTcap→trireg；⑤ inven/invhiz/fbs 使能脚不能降级成 inv_base；⑥ digital 库 Style-2 表达式折叠；⑦ 验收 batch_selfcheck → wait_results → read_results。

## 任务本质

`VerilogLib_Convert_Verify_V2` 是一个 **标准单元 Verilog 库转换 + 镜像对拍验证** 框架：
- **输入（org）**：原始晶体管/门级 Verilog 网表（TECHLIB，含 nand2CS/invCS/invY/passgtCS…，ANSI 端口 `.vbn(inh_vbn)`，含 vlgTcap/parasiticRC/晶体管 ntn/ptn）。
- **规则**：`convert/rules/{10-classify,20-wrapper,30-comb,31-latch,32-ff,33-mux,38-tristate,40-blacklist}.md`，把 org 重建为 simlib 行为级格式。
  - W1~W11 包装不变式：`celldefine`+`timescale 1ps/1ps`+`CDLYW`；端口取括号外本名 + 输出→输入→inout 顺序；电源脚映射 `.vcc_/.vss_/.vbulkn_/.vbulkp_`（vssz 独立轨保留）；vlgTcap→`trireg`；`fgc_pwrstate_monitor`（每输入→输出一条，celltype=家族名）；specparam 三元组 `min*CDLYW:typ*CDLYW:max*CDLYW`；`endmodule //<家族名>`；晶体管 ntn→nn/ptn→pp。
  - 30-comb CAT-A：单门收敛速查表（inv→inv_base, invY→invYx_base, inven→inven_base, passgt→passg_base#(mostype)）；多输入折叠 stdcell/stdcellac=Style-1（and 原语+inv_base），digital=Style-2（表达式折进 .A()）。
  - 40-blacklist：禁止 buf 原语（→inv×2）、禁止降级使能单元、禁止删管、禁止改网络名、禁止 vlgTcap tdecay 带进 trireg、禁止裸数值弧、禁止输出 org cell 名、禁止 JSON/markdown 输出。
- **输出（out/<lib>__<cell>.sv）**：转换后的 simlib 行为级 Verilog，`celldefine` 包裹。
- **验证**：`selfcheck.py`（结构预检）→ `batch_selfcheck` → `wait_results`（xrun 镜像对拍 org vs out 真值表）→ `read_results`。`stream_state.json` 跟踪每 cell 的 PASS/BAD/WAIT。

## agent 行为链（333 msg）

1. 读 `references/subagent-runtime.md` + `dispatch-template.md`；列 `runs/.../tasks/` 与 `convert/rules/`。
2. 读规则 + 示例（`convert/examples/stdcellac__*.txt`，每个含 ORG+HANDMAKE 双段）。
3. 写生成器脚本 `_tmp/g1_master.py`（按 cell 家族程序化拼装 out 文本：端口重组、电源映射、收敛 base、monitor、specify）。
4. 跑 `run_approved_command`（python-runner）批量生成 + `g1_selfcheck.py` 自检 → 修极性/声明/电源脚。
5. `g1_watch.py` 轮询 `stream_state.json`（2400s/600s 超时被 SIGKILL，继续轮询）。最终 PASS=101 BAD=0 WAIT=46（会话结束时队列仍在跑，0 失败）。

## 关键产物文件

- `/home/wellesc/VerilogLib_Convert_Verify_V2/_tmp/g1_master.py`（生成器，~360 行）
- `_tmp/g1_selfcheck.py`、`_tmp/g1_watch.py`
- `runs/run_20261202_185302/work/<lib>__<cell>.org.v`（org 网表）
- `runs/run_20261202_185302/tasks/<batch>/card.md`（任务卡，含 a→f 流程 + 四段职责）

## 造题抽取（B 档 synthesized）

生产路径（xrun/LSF/TECHLIB 全库）不可沙箱复现 → 抽成 **自包含 CAT-A 组合单元转换** 闭环：
- 可见 A：规则摘录（20-wrapper/30-comb/40-blacklist）+ 4 个真实 org 网表（nand2CSx1/and2CSx1/invYx2/passgtCSx1）+ 2 个 worked example（nand2CSx1/and2CSx1 的 ORG+HANDMAKE）。
- 隐藏 B：2 个随机化 org 网表（nor2CSx1 / aoi21CSx1，实例名/网络名/端口序随机），同规则转换。
- 判分：结构规则合规（≥10 条）+ **.A() 表达式功能真值表对拍**（python eval，无需 xrun）+ 反硬编码 K 注入（向 B 副本插新 cell）+ 3 negative（empty/print-only/wrong-rule）全 FAIL。

1-trace-1-case：本 trace 此前无 case，subtask_id=N/A。
