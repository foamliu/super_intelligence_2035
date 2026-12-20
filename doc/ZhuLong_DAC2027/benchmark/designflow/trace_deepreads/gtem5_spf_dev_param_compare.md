# Deepread: gtem5 — SPF PEX 器件参数跨 cell 变体比对

**Trace**: 1795754812652_gtem5.messages.json · bolint @ hfeg0plg99 · mc79 (pex:471/cmos:64/netlist:43/transistor:34/aether:28/lvs:13/.spi:7)
**Session**: 510KB / 73 assistant msgs / 9 real user msgs
**Domain**: physical_verify (PEX SPF 分析)

## 用户真实意图

用户在做 PEX 后 SPF 网表的 QA：拿到一个 StarRC 提取的精简 RC SPF（`P2STopM5IP.spf.TYP_98_RCC`，18MB+），里面有同一个 cell 的 4 个变体实例（P2SDataPlsE_OF/OR/ER/EF，P2SCkS02_OF/OR/ER/EF），想比对各变体内部晶体管的沟道宽度 W 是否一致。

**关键发现链**:
1. SPF 里 `*|NET` 块是精简 RC（R/C 元素 + *|I 引脚），没有连线宽度信息
2. `W=` 只出现在器件行（device block），是晶体管沟道宽度
3. W 格式有变体：`W=0.51u*0.45`（base*coefficient）、`W=0.85u`（无系数）、`W=1.53u*1`（系数=1）
4. P2SDataPlsE 4 变体 48 器件 W 完全一致（同 cell 实例）
5. P2SCkS02 4 变体 33 器件，发现真实差异：OF 的 XI3.XMMP1/@2 W=1.53u*1，其余 3 变体 W=0.85u

## SPF 器件行格式

```
<full_inst_path> <pin>:DRN <pin>:GATE <pin>:SRC <bulk_net> <model> L=<l>u W=<w>u[*<coeff>] nf=<n> AD=... AS=... PD=... PS=... NRD=... [NRS=... sa=... sb=...]
```

- model: ntn=NMOS, ptn=PMOS, ntn_lvio/ptn_lvio=低Vt变体
- W 格式：`W=0.51u*0.45` → base=0.51, coeff=0.45；`W=0.85u` → base=0.85, coeff=1.0
- 实例路径：`XI_P2STopUnitHSM5_5.XI_P2SHs4to1UnitM5_43.XI_P2SDataPlsE_<variant>.<subinst>.<devname>`

## Case 合成方向

**analysis-QA → script-deliverable reframe**: 交付 `spf_dev_param_compare.py <spf_file> <config_json> <out_json>`
- 解析 SPF 器件行，按 cell 变体分组
- 逐器件比对 W(base+coeff)/L/nf 跨变体
- 输出结构化 JSON：per-device 比对 + 差异器件清单 + 摘要
- LIVE-NA judge_layers=[L0,L1]（纯离线 Python 解析，不依赖真实 EDA 工具）
