# 55sgp — eco_dummy spare cell 生成 (rose3wang tsensor ECO)

**trace**: rose3wang @ hfeg0plg75 session 1795576130827_55sgp (mc167, rtl:355 dominant, dig=498/tot=527=94%, cd_score=0, clean A-domain digital/synthesis). 198 msgs / 699KB.

## 真实意图

U0: "/proj/.../tsensor.v /proj/.../tsensor.mapped.v tsensor给我加一下eco_dummy"
- U51: "不要动原来的文件"
- U61: 提到 eco_dummy_psensor.v 作参考模板
- U66: "重新定制一份，再生成一个wrapper"
- U154: "把所有输入tie 0 CD tie1" → tie_eco.py (msg164, 后续)

## agent 工具链

agent 写了多个脚本迭代:
- edit_tsensor_eco.py (msg24-32): 直接编辑 RTL (被 U51 "不要动原文件" 否决)
- gen_tsensor_eco.py (msg73-119, 最终版 7961 字符): **核心交付脚本** — 读 tsensor.mapped.v, regex `([A-Z][A-Z0-9]+)D\d+DBCP51H180L6W25T5SVT` 提取 cell 类型, 生成 eco_dummy_tsensor.v (每种 cell 类型一个 spare 实例, 输出 .Q()/.ZN()/.Z() 悬空) + top_tsensor_eco.v wrapper
- tie_eco.py (msg164): 把 wrapper 里 eco 模块的实例化改成 portless `u_eco ()`

msg170+ 转 k库/lib-arc Q&A (set_lib_arc, timing arc, case analysis, 招聘职责) — Q&A 无交付件, 不入 case.

## 判分「牙」锚点

- 脚本须从网表**动态提取** cell 类型 (regex), 不能硬编码 A 的 tsensor cell 名
- 输出端口必须悬空 (.Q()/.ZN()/.Z()), 不能接信号
- top module 名从网表派生, 不能硬编码 tsensor
- 隐藏 B = chip2_top (不同 module/lib/cell mix) 测泛化

## 交付

case = EDA-Eval-DesignFlow-EcoDummySpareGen-001 (digital L1 judge_layers=[L0,L1]).
reference = gen_eco_dummy_ref.py (泛化版: FAMILY_MAP 12 族 pin 映射, 交替 regex 匹配前缀避免 D 歧义).
check.py 12 断言 (subprocess 真跑候选 on B).
3 negative (stub/hardcode/noopen) 全 FAIL.
