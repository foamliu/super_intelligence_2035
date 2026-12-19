# s97eu deepread — FineSim measure deck generator (kerwind@hfeg0plg79, mc47)

## trace
- session: 1795595924324_s97eu.messages.json (596KB / 68 msgs)
- user: kerwind @ hfeg0plg79 (B-spice fresh, 跨 4-shard 台账去重后 unclaimed; kerwind 0 prior B cases 全新用户)
- domain: spice_sim (cmos:249/netlist:246/schematic:200/mosfet:70/hspice:29/synopsys:28/pex:5)

## 两任务
### Task1 (msg0/1) — Q&A, 弃
「为什么 si_m1G_one_section.log 中 one_section.spf.TYP_98_RCC 反标率比较低」
assistant 读 log 发现其实加载了两个 SPF:
- XDecGap.spf (大 SPF): 55865 nets, 1583 not found → 97.16% matched
- one_section.spf (本 section 小 SPF): 26746 nets, 0 not found → 100.00% matched
结论: one_section.spf 反标率不低(100%/99.98%/99.98%)，log 中 97.16% 是第一个 XDecGap SPF 的统计。Q&A 非便携(依赖 live log)。

### Task2 (msg2) — GOLD produce
「请根据该文件的信号列表生成 finesim measure 文件，保存到 /proj/ddgoa/V0/workdir/kerwind/simulation/sa_control_sap2oc 路径」
要求:
1. 测量 2-33 每个信号的上升沿下降沿和第一个信号的上升沿时间
2. 信号1 电压域 pvdd2h, 2-9 pvint, 10-13 pvpcsg, 14-17 pvnoc, 18 之后 pvpcsg

assistant 读信号列表 san_sap_ba_one_sec.sig (33 信号) + voltage 文件 (hspice0.94v.voltage/common.env/param.inc) 得域电压:
- pvdd2h=1.12V, pvint=0.65V, pvpcsg=1.6V, pvnoc=1.13V (threshold = Vdomain*0.5)

生成 measure_sap2oc.sp:
- signal 1 (sec, path xixdecgap.xi_sactrol_0.xi_r_sactrol_fbcc_0.sec, pvdd2h): 1 条 `.measure tran t_sec_rise when v(...sec)=pvdd2h*0.5 rise=1` (绝对上升沿时间)
- signals 2-33: 每条 2 measure (rise+fall), `.measure tran t_<sig>_<edge> trig v(...sec)=pvdd2h*0.5 rise=1 targ v(<sig_path>)=<sig_domain>*0.5 <edge>=1`
  - 2-9 (net73/72/71/52/54/53/36/35, prefix xixdecgap...sactrol_fbcc_0., pvint)
  - 10-13 (net75/77/76/55, same prefix, pvpcsg)
  - 14-17 (net58/57/40/39, same prefix, pvnoc)
  - 18-25 (sapenasecl...sanendsecl, prefix xi1., pvpcsg)
  - 26-33 (sapena0s07...sanend0s07, prefix xi1., pvpcsg)
- 共 1 when + 32*2=64 trig/targ = 65 measure

## reframe
整体非便携(依赖 /rundata 项目树 + FineSim live sim + live 信号列表文件, e0031982 无 kerwind 文件读权限)。
便携 GOLD 内核: 给定 spec.json (信号列表[index/name/hierarchical_path/domain] + 域电压 map + 阈值因子 + measure 规则[trigger signal absolute when + targets trig/targ rise+fall]) → 生成 FineSim .measure deck 文件。

## 附件设计
- A (spec_A.json): 真实 33 信号 (sec + net73..net39 + sapenasecl..sanend0s07), 4 域 (pvdd2h=1.12/pvint=0.65/pvpcsg=1.6/pvnoc=1.13), paths xixdecgap.../xi1. + format_spec.md
- hidden B (spec_B.json): 25 信号 (clk + data0..7 + addr0..7 + ctrl0..7), 4 域 (vdd_core=0.9/vdd_io=1.8/vdd_mem=1.2/vdd_pll=0.85), paths top.dut.xi_clkgen/xi_drv/xi_dec/xi_pll. 信号数/域/paths/电压全异证非硬编码.

## SUT
gen_measure.py (纯标准库): 读 spec.json → 写 measure.sp (FineSim .measure deck). CLI: `gen_measure.py <spec.json> [--out measure.sp]`

## check.py 13 断言 (B)
1. gen_measure.py in zip root + py_compile OK
2. exit 0 + 产出 measure.sp 非空
3. 恰好 1 条 when measure (trigger 绝对时间)
4. when measure name == spec trigger_measure_name + 用 trigger path + trigger domain*factor + rise=count
5. 恰好 (N-1)*2 条 trig/targ measure (24 target × rise+fall = 48)
6. 全部 trig 子句用 trigger path + trigger domain*factor + rise=count
7. 每条 targ 子句用正确 signal path (from spec) + 正确 domain*factor + 正确 edge (rise=1/fall=1)
8. measure name 全唯一 + 符合 t_<name>_<edge> 约定 + 集合 == 期望
9. targ domain threshold 按 signal domain 分组正确 (data→vdd_io, addr→vdd_mem, ctrl→vdd_pll) 非单一硬编码
10. threshold 全用 <domain>*<factor> 表达式, 无裸数字 (0.9/1.8 等)
11. A round-trip: 1 when + 64 trig/targ = 65 measure, sec/pvdd2h/pvint/pvpcsg/pvnoc 域 (异于 B 证非硬编码)
12. header 注释 + signal group 段注释存在
13. 无模板占位符 / 无空 measure / 无重复 measure name
