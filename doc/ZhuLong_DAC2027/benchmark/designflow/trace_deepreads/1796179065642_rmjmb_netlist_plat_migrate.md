# Deepread: 1796179065642_rmjmb (hairuizh @ hfeg0plg53, mc=282)

**Domain**: schematic_netlist (D-pure, FRESH — found via .75 summary.tsv scan, NOT in done-list)
**User task**: drvqa→GL22 (hlmc22ull) 网表平台迁移
**Source**: /proj/drvqa/V0/workdir/hairuizh/simulation/drvqa_cmos_core_lwdrq_msaq_schematic_ALPS/netlist (软链接→netlist.presim, 4.8MB/15866行/833 MOS 实例)
**Mapping**: /proj/dfvrt/V0_CMOS/workdir/hairuizh/drvqa2gl22_mapping.txt (生产路径 e0031982 无权限读，规则从 assistant 的 migrate_netlist.py 反演)

## 对话流 (294 msgs)
- M0 user: 网表平台迁移，给网表+映射，就近创建新网表，按映射替换所有 MOS 管
- M1-18 assistant: 读映射+网表，列目录，发现 resize_drvqa 参考库(二进制 OA)，dump sch.oa 字符串确认目标器件名(nuhvt_ckt/puhvt_ckt/ptk/ntk) 与 W/L/nf 值(600n/40n/300n*2)
- M19 user: netlist 是软链接！(指明不要覆盖 symlink target)
- M20-36 assistant: 确认 symlink→netlist.presim，writable root 限 /home/hairuizh，分析网表 833 MOS 行，类型计数(ptk87/ntk65/ntn220/ptn113/ntn_lv177/...)
- M37 assistant ask_question: group1 (ntn/ptn) W*coeff→150n格点/L=40n/nf=CEIL(w/300n) 的 W/nf 语义 ambiguity
- M38 user 方案A: w=取整后的总宽，nf=CEIL(w/300n)。本例 w=600e-9 l=40e-9 nf=2
- M39-56 assistant: 写 migrate_netlist.py，多轮调试(out_toks 误删/format 串 bug)，最终成功：833 MOS 行全转换
- M57-62 assistant: 验证输出，对比 group1/group2/symbolic 行

## 映射规则 (从 migrate_netlist.py 反演)
- **Group1** (ntn/ptn 家族): new_type=target_leaf, newW=round(W*coeff,150nm格点), newL=40nm, newNF=ceil(newW/300nm)
  - ntn→nuhvt_ckt(2.0), ptn→puhvt_ckt(1.111), ntn_lv→nrvt_ckt(1.0), ptn_lv→prvt_ckpt(0.556), ntn_lv_pc60→nrvt_ckpt(1.0), ptn_lv_pc60→prvt_ckpt(0.556), ntn_m→nuhvt_ckpt(2.0)
- **Group2** (ptk/ntk 家族): newW=W/0.855, newL=L/0.855, nf 不变
  - ptk→ptk, ntk→ntk, ptk_lv→ptk_lv, ntk_lv→ntk_lv, ntnlvio→nulvt_ckpt, ptnlvio→pulvt_ckpt, ntn_lvio→nulvt_ckpt, ptn_lvio→pulvt_ckpt
- **RENAME**: ptk→ptk_lv (group 规则后最终重命名)
- **最长前缀模糊匹配**: 变体继承基类规则
- **符号行** (w='WP' 等): 只换类型，尺寸 token 不动

## Reframe
本案把网表平台迁移 reframe 成纯 stdlib migrate.py(命令行参数 <netlist_in> <mapping_in> <netlist_out> 驱动)。生产网表 4.8MB 不可访问(权限)，合成自包含 netlist_A.sp(14 数值实例+2 符号模板) + mapping_A.txt(自描述格式含 group/coeff)。隐藏 B 用不同电路(digital_core)/不同 coeff(ntn 1.8 非 2.0)/含 A 没有的 ntn_hv 器件类型验证泛化。check.py 14 条独立断言，独立重算 B 预期值比对 + anti-hardcode 交叉输入守卫。
