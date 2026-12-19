# trace_deepread: vtg8g (yh1yang @ hfeg0plg94, mc=50, spice_sim)

**session**: `1796268232810_vtg8g.messages.json` (302KB, 60 msgs, single-task)
**user 原话**: `/home/yh1yang/coding/SAsimu/d0worst.sp —— 解析下这个脚本的依赖关系，注意每层解析完全，包含.lib/.inc，注意不要下探的电路，即如果当前没有激励相关，就可停下。不要修改文件，只准读取。`
**真实任务**: 解析 FineSim/HSPICE 顶层仿真网表 d0worst.sp 的 .lib/.inc/.include 包含依赖树，递归展开到叶子；遇到纯电路/无激励的子网表停止下探；只读不改。

## 依赖结构（实测自 trace 真实文件）
```
d0worst.sp (顶层 TB, 115 行)
├─ .lib V2B_HK_Model_D5_v0d1.sp  section=ss        → model 容器 (246 行, .lib/.endl 分区)
│   └─ .lib 'incFile_V1_HKMG' mos_ss/mos/bjt/...   → incFile_V1_HKMG (335k 行 PDK 模型卡, 叶子)
├─ .lib V2B_HK_Model_D5_v0d1.sp  section=ss_array  → 同一 model 容器
│   └─ .lib 'incFile_V1_HKMG' mos_ss_array/mos_array
├─ .inc option.sp   (finesim options, 叶子)
├─ .inc power.sp    (power table + dc v-sources)
│   └─ .inc "./Array_vcap_Param.sp"  (嵌套! .param defs, 叶子)
├─ .inc vcap.sp     (vcap params, 叶子)
├─ .inc ./netlist   (13647 行纯子电路, 27 .subckt, 无 include → 电路叶子)
├─ .inc CBCC_SA_cmos_..._addtsv.spf   (DSPF 寄生, 叶子)
├─ .inc CBCC_2M_..._unit_C_69.spf     (DSPF, 叶子)
├─ .inc CBCC_2M_..._unit2_C_69.spf    (DSPF, 叶子)
├─ .inc ./ideal.sp   (pwl 电压源 = 激励, 叶子)
├─ .inc ./toc_sweep.sp (.alter sweep = 激励, 叶子)
└─ 顶层 .tran/.meas/.alter (激励在 d0worst.sp 本身)
```

## 智力核心（判分要区分的）
1. `.lib 'file' section` = 文件引用+激活 section（下探）vs `.lib section ... .endl` = 当前文件内 section 定义（不下探）
2. `*.inc` / `*.lib` 注释行（`*` 开头）必须忽略
3. `.inc`/`.include` 文件引用要下探；相对路径按"包含文件的目录"解析（power.sp 里的 `./Array_vcap_Param.sp`）
4. 激励边界：纯电路（.subckt/.model/.param/instance，无 .tran/.meas/.alter/pwl-pulse-vsrc）= 电路叶子，停下；DSPF = 寄生叶子；含 .tran/.meas/.alter/pwl-vsrc = 激励文件
5. 同一文件被多次引用（model.sp 被 ss 和 ss_array 两次 .lib）不重复展开

## 可移植性
- 小文件（d0worst.sp 6.6KB / model.sp 6.7KB / 6 个 local .sp 共 ~36KB）原样保留
- 大文件保真骨架替换（保 .lib/.inc 指令结构与 section 划分，裁剪体积）：incFile_V1_HKMG (22.9MB→section 骨架)、netlist (1.1MB→subckt 骨架)、3× SPF (DSPF 头+骨架)
- 生产绝对路径（/apps/imctf/...、/rundata/...、/proj/...）改写为 deck_A/ 内相对路径
- 原话 + session 锚点保留在 prompt

## case 合成
- task_id: EDA-Eval-DesignFlow-SpiceDeckDepTreeParse-001
- A (visible): deck_A/ 上述结构（real d0worst.sp + model.sp + local + stub 大文件）
- B (hidden): deck_B/ 结构不同（corner tt 而非 ss；supplies.sp 嵌套 .inc supply_table.sp；logic.sp 含注释 *.inc 陷阱；不同 SPF/node 数）—— 校验泛化
- 交付: submit.zip { analyzer.py (通用解析器, CLI prints JSON) + report.json (deck_A 树) }
- check: check_static (deck_A 报告 5 cond) + check_dynamic (跑 analyzer.py on deck_B, 9 cond) = 14 断言
- 4 negatives: empty_shell / print_only(hardcode A) / hardcode_A / comment_bug(不忽略注释+误判 section 定义) — 全 FAIL
- 自验: negative_selftest ALL_NEG_FAIL=True REF_PASS=True; check_static/check_live/check(compat) on ref deliverable 全 PASS
- judge_layers=[L0,L1]（纯文本解析，离线诚实披露：大文件骨架替换在 prompt 明示）
