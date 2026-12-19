# trace_deepread — 1796345698590_o4tim (felixw@hfeg0pkn001) — CDL .SUBCKT pin strip

## trace meta
- session: 1796345698590_o4tim, user felixw, host hfeg0pkn001, 145 msgs, 434KB
- domain: eda_other (CDL netlist post-processing)
- real_task_summary: DDR5 1Gb Array 顶层 CDL (Array1G_Top.cdl, 249MB, 400万端口pin) LVS 比对后, 把 inSchNotInLay 清单(1245450 pin) 中的 pin 从 .SUBCKT 定义段移除, 生成新 CDL

## U#0 原话意图
把 Array1G_Top.cdl 中 SUBCKT Array1G_Top 定义的部分即66792行到87075行里, 出现在 inSchNotInLay 文件中的 pin 移除, 生成新文件 Array1G_Top_new.cdl。

## U#73 终态补充
1. 移除 .SUBCKT 端口声明里的命中 pin
2. 同步处理 .SUBCKT 到 .ENDS 中的实例化 instance (按位置绑定同步删连接)

## agent 最终方案 (strip_pins_from_cdl.py)
- 端口 4055293 → 2809843 (移除 1245450)
- PININFO 781 → 771 (移除 10)
- XI_m512Meg_B13/B02 各删 622720 连接 (按 net name 精确匹配 remove-set)
- .ENDS 保留; 独立反向验证 PASS (端口列表与"原端口减移除集"逐项保序相同, 残留0)

## CDL 结构关键点
- .SUBCKT <name> <pins...> + "+" 续行 (端口列表, ~400万 token)
- *.PININFO <pin>:<dir> ... (端口方向声明, 781 项)
- XI<inst> <conns...> <model> + "+" 续行 (子实例, 模型名=m512Meg 在末尾)
- .ENDS <name>
- remove-list: inSchNotInLay, 每行一个 pin 名, 带 <N> 位下标或 ! 后缀, 精确字符串匹配

## case 合成 (B档 reframe L1 eda_other)
- 真实 249MB CDL 沙箱不可达且过大 → cdl_sample_A 精简样本(14端口+2实例, 与真实 AETHER-SE 格式完全一致) 诚实披露
- deliverable = 参数化 strip_pins.py (argv: 输入.cdl 移除清单.txt 输出.cdl) 支持 hidden B subprocess 反硬编
- 14 断言: ①结构 ②-⑩B1主判(子电路名/端口/PININFO/实例连接/模型/非SUBCKT内容/汇总计数) ⑪B2(无!后缀命名) ⑫⑬B3(3实例+非匹配项no-op) ⑭3neg全FAIL
- hidden B 3 数据集 (ChipTop/DdrPhy/AnaBlk, 各不同子电路名/pin命名/实例布局/移除清单, 含 ghost_net 非匹配项测试), 独立 oracle 重算
- ref SELFTEST PASS 14/14; 3neg (hardcode_a/noop_stub/port_only) ALL_NEGATIVES_FAIL_OK; §4.9 a/b/c 全FAIL; SKIP_RUN 部署 attachments=['cdl_sample_A'] 拷贝OK + leak 自检 PASS
