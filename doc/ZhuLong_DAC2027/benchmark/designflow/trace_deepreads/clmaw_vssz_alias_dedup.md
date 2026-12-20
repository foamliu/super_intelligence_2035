# Deepread: 1792659687732_clmaw (wellesc @ hfeg0plg17, mc=232, schematic_netlist)

**trace_source**: user=wellesc, host=hfeg0plg17, session_file=1792659687732_clmaw.messages.json, match_count=232
**domain**: schematic_netlist (D-pure)
**project**: `/home/wellesc/verilog_lib_trans_v1` — Verilog 网表→SystemVerilog base 单元转换工具（hybrid：确定性机械引擎 rules_engine.py + LLM 兜底）

## 对话流（150 msgs）
- M0-12: 用户问项目主流程/转换规则 + inv strength 参数规则（Q&A，analysis）
- M13-27: strength 逻辑是否在代码里（Q&A）
- **M28-94: 「帮我修复这个问题.vssz(inh_vssz) 现在模板转换有问题」← 真实修复任务**
  - 用户报告 `.vssz(inh_vssz)` 模板转换有问题
  - agent 排查：确定性模板 `rules_engine.py::_build_instance` 里 `_POWER_RENAME` 把多源别名压到同一 base 脚：
    ```
    vcc -> vcc_
    vss / vssz -> vss_
    vbn / vbulkn -> vbulkn_
    vbp / vbulkp -> vbulkp_
    ```
    原循环「凡原 cell 有该源脚就输出一条 `.目标脚(网络)`」，无去重 → 实例同时带 `.vss(x)` 和 `.vssz(y)` 时产出**两条 `.vss_(...)`**（base 单元每端口只能接一次 = 非法 Verilog）
  - 实测：真实网表 403 个 vssz 实例中 0 个同时带 vss+vssz，故 bug 不在现网触发，但属真实缺陷类别
  - **修复**：`_build_instance` 加 `seen_power` 去重，按 `_POWER_RENAME` 迭代顺序取每目标脚首个非空连接（vss 先于 vssz、vbn 先于 vbulkn、vbp 先于 vbulkp），其余同名别名丢弃；单别名保持原行为（`.vssz(inh_vssz)`→`.vss_(inh_vssz)`）
  - 另在 rules_prompt.py / rules_prompt02.py 强化措辞（vssz→vss_ 带下划线，非 vss）—— prompt 类改动，非本案 reframe 对象
  - py_compile OK / 403 实例回归 0 malformed / 端到端 --offline 冒烟 exit 0
- M95-120: 用户要一个转换脚本 run_stdcell.sh（独立子任务，非本案对象）

## reframe（本案）
- **任务形态**：修复 `rules_engine.py::_build_instance` 的电源脚别名重复连接 bug（只改去重逻辑）
- **判分对象**：候选交付修复后的 `rules_engine.py`（zip 内顶层），check() 在隐藏 B 实例集上调用 `_build_instance` 验证去重 + 首别名胜出 + 单别名保持 + 信号脚/strength 保留
- **A**（SUT 可见）：buggy rules_engine.py + fixture_A.v（含同时带 vss+vssz 的实例）
- **隐藏 B**：8 个 inst dict（net/cell 名与 A 全不相交），覆盖：单 vssz / 双 vss+vssz / 双 vbn+vbulkn / 双 vbp+vbulkp / 单 vcc / 全别名 / 无电源 / 混合单别名
- **L1**（离线 Python，纯 stdlib 解析+断言）
- **k_check=13**：见 check.py 断言清单

## 资产
- buggy `rules_engine.py`：取自 host 当前（已修）版本，把 `_build_instance` 的 `seen_power` 去重块还原为「凡有就输出」的简单循环
- gold = host 当前版本（已含去重）
