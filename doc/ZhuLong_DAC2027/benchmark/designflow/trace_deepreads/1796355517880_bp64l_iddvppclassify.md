# trace_deepread: 1796355517880_bp64l (tiashu@hfhds201, mc=18, eda_other)

**session**: `/home/tiashu/.cline/data/sessions/1796355517880_bp64l/1796355517880_bp64l.messages.json` (28 msgs, 272KB)
**user**: tiashu (DDR5 DRAM 设计组，FineSim IDD 电流分析)
**host**: hfhds201 (= .75 沙盒机本身)
**选料来源**: r1984 fresh-probe (cutoff 12-04 11:25)。pkn001-005/plg 主机仅 1 fresh(226v0 xuebaok LPDDR6 KG 查询+note 发布, session 不完整等 OAuth, 弱)。扩 probe hfhds201 本机发现 5 fresh (arx3s/bp64l/y72z4/pwni9/jszjp)。bp64l 最 substantive 且判分边界清晰。

## U#0 原话意图 (verbatim)
> /proj/drgqa/V0/simdir/finesim/drgqaF/MatrixRun_Netlist_IDD_20260902pm_RevC_JEDEC_OC/idd7RevC-8000.x8.TT1.166v98c.current/
> 将这个路径下的ext_vpp!.csv文件进行处理
> 1.去掉第一列idd数值小于1的行
> 2.在1的基础上按照instHdl和parentHdl关系增加1列depth,顶层为0，逐级递增，命名为vppcell
> 3.按照function中的第1列拆分成为各个表，命名为function名字_categary
> 4.按照function中第2列的名字+对应的function1中第2列的名字，在各个表中对内容进行详细分类，不打乱depth的顺序
> 分类规则为，用function中第2列的名字+对应的function1中第2列的名字对各category做模糊识别，增加一列BlockCircuit对应function中第2列的名字，增加一列SubBlock对应function1中第2列的名字
> 识别到存在名字后，将该名字对应的内部层级没有名字的继承该名字
> 如果从顶层并未识别到存在function中的名字，则将BlockCircuit和SubBlock都设置成为该行的Cell名

## trace 关键产物
- **数据格式** (MSG 21 peek_vpp.py 输出): `Row 0: ['idd','instHdl','parentHdl','localName','cellName']`, `Row 1: ['18697.65','_e_1223150969','_e_641389743','xi_array16g_t','array16g_t']`
- **function 文件** (MSG 5): 2 列制表符分隔, col1=功能大类(DC/CACSCK/CommandPath/...), col2=子类名(Leakage/CAIB/CKIB/...)
- **function1 文件**: col1=function col2 名, col2=更细 SubBlock 名
- **classification_system.md** (MSG 8): 10 大功能类别匹配规则 (DC/CACSCK/CommandPath/ClkPath/WriteClock/WriteIO/ReadClock/ReadIO/Datapath/Array), classify_name() 函数
- **已有脚本** (MSG 10-13): split_power_domains.py / classify_vdd.py / inherit_blockcircuit.py / verify_matches.py / sort_categary_by_function1.py (前 5 小时会话沉淀, tiashu 长期 IDD 分析工作流)
- **agent 交付** (MSG 22-25): `classify_vpp_circuit.py` — 跑通: "Loaded 49 block-circuit->category mappings, Loaded 85 cellName->block-circuit mappings, Read 122346 data rows, Wrote vppcell (1660 rows, 120686 dropped for idd<1.0)"
- **输出** (MSG 27): `vpp_classify_output/` 含 `vppcell` + `vpp_categary/` 目录

## 合成决策 (B档 reframe L1 eda_other)
- **离线化诚实披露**: 生产 CSV `/rundata/drgqa/.../ext_vpp!.csv` (122346 行) 沙箱不可达 → `ext_vpp_sample_A.csv` 精简样本 (14 行, 同 5 列结构, 同层级树语义, 含 idd<1 噪声行 + 继承 + 顶层兜底三种情形)
- **"模糊识别" 确定化**: trace 用 classification_system.md 的 classify_name() (cellName 模式匹配), 本 case 提供显式 `cellname_map.txt` (cellName 子串 → BlockCircuit, 按文件顺序首匹配) 使判分确定可验
- **保留全部智力内容**: ①idd 过滤 ②层级 depth (parentHdl→instHdl 树, 根=0) ③按 function col1 功能大类拆表 ④BlockCircuit/SubBlock 分类 + 向下继承(未命中行沿 parent 链向上找最近命中祖先) + 顶层兜底(BlockCircuit=SubBlock=cellName) ⑤每 category 按 depth 升序稳定排序
- **deliverable**: 参数化 `classify_vpp.py <input.csv> <function.txt> <function1.txt> <cellname_map.txt> <output_dir>`, 产 `vppcell.csv` + `vpp_categary/<cat>_category.csv`

## hidden B (inline in check.py, judge-only)
- **B1** (15 行 4 dropped): 含继承(b5 dec_ctrl_inner 继承 b2 RowDecoder) + 顶层兜底(b15 io_misc_top)
- **B2** (14 行 3 dropped): 更深 3 级树(c7 depth 3), 无兜底, 全匹配, 测纯匹配+depth
- **B3** (11 行 2 dropped): 多兜底根(d6/d7/d8/d10/d11 各自兜底) + 2 级继承链(d5 经 d4 继承 d2 RowDecoder)
- 三 B 共用 sample A 的三映射文件 (测 CSV 数据泛化, 反硬编 A 的固定输出)

## 判分 (16 断言, independent oracle 重算)
①zip含classify_vpp.py ②脚本非平凡 ③B1 exit0+vppcell+vpp_categary ④B1行数==oracle(idd<1过滤) ⑤B1无idd<1 ⑥B1 depth独立重算 ⑦B1行序保持 ⑧B1 category集合==oracle(含兜底) ⑨B1每cat行数+depth升序 ⑩B1 BlockCircuit==oracle(含继承) ⑪B1 SubBlock==oracle(function1) ⑫B1兜底行BC=Sub=cellName ⑬B2结构+depth+cat(反硬编) ⑭B3 2级继承+5兜底 ⑮3neg全FAIL ⑯oracle独立

## 自验 (全绿)
- ref SELFTEST PASS (check.py __main__ 自打包 ref 成 submit.zip 调 check)
- 3neg ALL_NEGATIVES_FAIL_OK (hardcode_a→B1行序不符 / noop_stub→行数0 / print_only→vppcell缺失)
- §4.9 (a)空壳(b)print-only(c)删核心(=hardcode_a忽略输入) 全 FAIL
- SKIP_RUN=1 eval/run_one.sh: attachments=['ext_vpp_sample_A.csv','function.txt','function1.txt','cellname_map.txt'] 拷贝 OK, workdir leak 自检通过, A.jsonl 697→698

## 1-trace-1-case
bp64l 是 tiashu 新 trace (与既有 case 不同 session)。任务(ext_vpp CSV 4步分类)无 sibling 冲突。tiashu 在前 5 小时会话有相关 IDD 分析脚本沉淀 (split_power_domains/classify_vdd 等), 但本 session 是独立的新分类需求, 非重复。
