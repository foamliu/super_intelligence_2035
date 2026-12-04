# Deepread: 1796009204078_msag8 (victorq @ hfeg0pkn001, mc=168)

- scan: 20261203_130235, session 1796009204078_msag8.messages.json (1.5MB, 302 msgs)
- keywords: netlist:744 / schematic:664 / mosfet:58 / aether:41 / synopsys:37 / transistor:36 / analog:19 / waveview:11
- domain: schematic_netlist (D-pure)
- ledger: claimed r2132

## Session 概览
victorq 做 IGZO DRAM 测试台表征（Mat_Testbench_wr_IGZO_rev）。会话含多个子任务：
1. msg[0] 找 cell kcellx1mdl_T 在网表里的使用位置（实例查找）
2. msg[58] **写脚本改 netlist 模型名+W/L**（便携、中文、可手改替换表）← 选本题
3. msg[76] 创建 run 绿色可执行文件跑 bsub
4. msg[128+] WL 电压只驱动到 2.34V 调试（waveform，绑 live fsdb，不可移植）
5. msg[174-225] 改 stimulus pattern / 对比 .sp / 调波形（绑 live fsdb）
6. msg[250-290] ISO pattern 初始电位漂移/漏电诊断（waveform，绑 live fsdb，且涉 §7.4 看图红线）

## 选料理由（msg[58]）
- 用户意图清晰可移植：写一个 Python 脚本，改当前/任意 netlist 目录下网表文件的「晶体管模型名 + W/L」，顶部带可手改替换表
- 5 条替换规则（trace 原文）：
  - ntnlvio_preeq w=228e-9 l=57e-9 → ntnlv_eq w=228e-9 l=57e-9
  - ntnlvio_csl  w=228e-9 l=89e-9 → ntnlv_csl w=228e-9 l=89e-9
  - ntk_hwl_t w='nWL*nBL' l=55e-9 → TopTr    w='nWL*nBL' l=85.2e-9
  - ntk_hwl_m w='nWL*nBL' l=55e-9 → MiddleTr w='nWL*nBL' l=80e-9
  - ntk_hwl_b w='nWL*nBL' l=55e-9 → BottomTr w='nWL*nBL' l=74.8e-9
- 助手实测网表真写法：`XMMN6 inh_vad2 PreEq SaBlb inh_vss ntnlvio_preeq w=228e-9 l=57e-9 nf=1`、`XMMN1 CC Wl net0 ntk_hwl_t w='nWL*nBL' l=55e-9 nf=1`
- 助手交付：`修改netlist_model.py`，顶部替换表 `(旧模型, 新模型, 新W, 新L)`（""=保持），匹配「模型关键字 + w=... l=...」，改模型名+按需改 W/L，--dry 预览，.bak 备份，latin-1 读写，跳过脚本自身/.bak

## case 设计方向
- deliverable: `modify_netlist_model.py`（纯 stdlib），CLI `python3 modify_netlist_model.py <netlist_file_or_dir> [--dry]`，顶部含 5 条替换表
- A assets: netlist_A.sp（合成 SPICE 网表，含 5 个旧模型实例，多种 W/L，parametric W='nWL*nBL'，nf=1，含未在表中的干扰模型）
- hidden B（3 套，防硬编码 + 测泛化）:
  - B1: 全 5 模型，不同实例名/W/L，含 substring 陷阱（ntk_hwl_test 不应匹配 ntk_hwl_t），含 parametric W
  - B2: 仅 3 模型出现，某模型 4 实例，测部分应用 + 多实例全替换
  - B3: 含 W 需替换的变体（victorq 原 5 条 new_w 全 ""，B3 加一条 new_w 非 "" 测 W 真替换）—— 实际为忠实 trace 用同一 5 条表，B3 测 "" 保持原 W 的边界（B3 的 W 值与 A 不同）
- check.py 断言: py_compile / 无 A 硬编码 / 模型名替换 / W 替换(非"") / W 保持("") / L 替换 / L 保持 / parametric W 引号保持 / backup .bak 创建 / dry 不改原 / nf 等其它参数保持 / 多实例全替换 / substring 陷阱不误匹配 / 未在表模型不动 / 三假 FAIL
- 无 §7.4 风险（纯文本处理，非看图题）
- trace 锚点: metadata.trace_source victorq@hfeg0pkn001 mc168 scan 20261203_130235, prompt 含原话「帮我写一个脚本，用来修改当前目录下的netlist文件」+ 5 条替换规则忠实保留
