# trace_deepread: xfpw4 — verilog 网表提取 Skill

- session: 1796268549095_xfpw4.messages.json
- user: xrxiong @ hfeg0pkn004, mc=64, 65 msgs / 427KB
- scan: ssh_eda_search_20261203_130235 (fresh, not in any ledger prior to r1924)

## 用户意图（逐字 user turns）
1. "阅读这个verilog网表提取环境/proj/drvqa/V0/simdir/verilog/xrxiong/netlist_env/"
2. "我现在想提取一个模块的verilog网表，都需要修改哪些文件"
3. "（./bin/vsim_aether -n -m --merge_normal &）我现在一般使用这个命令提取网表"
4. "你需要整理一个Skill，用户调用skill，给出cell名称和lib名称就可以直接提取某模块的网表"
5. "执行方案B，这个SKILL可以直接帮用户提取网表，不需要用户自己搭建环境"
6. "现在vsim脚本会从固定目录copy一些组件对吗？"
7. "能不能不依靠公共目录里面的文件"

## agent 深读得出的环境事实
- 环境根: `/proj/drvqa/V0/simdir/verilog/xrxiong/netlist_env/` → `/rundata/...` 映射; 工作目录 `verilog.ddr5.drvqa.DLUT/`
- 定位: DDR5 DRVQA 工程 V0, DLUT block 的 verilog 网表提取+仿真环境; tbconfig: tbarchetecture=ddr5, tbprojectname=drvqa, blockveification=YES, blockcellname=DLUT_SIM_TOP, blocklibname=drgoa_from_drgqa
- 提取流程 `vsim -n`: 在 netlist/ 建带时间戳版本目录(V0_<cell>_<ts>), 拷 .simrc/si.env/cds.lib/verilog.rc, 调 Aether SI 网表器 `si -batch -command netlist -cdslib ./cds.lib`, 产 netlist 文件 + BLOCKTOP.v; 可选 --sdf 走 pt_shell
- 配置文件作用:
  - `config/tbconfig`: blockcellname/blocklibname/blockhierachy/netlistversion (决定"提取谁")
  - `config/emy.env` / `si.env`: simLibName/simCellName/simViewName (vsim -n 按 tbconfig 自动重写)
  - `config/lib.defs`: `DEFINE <lib> <path>` (库解析)
  - `config/cds.lib`: `DEFINE <lib> <path>` (Aether -cdslib 读)
  - `config/verilog.rc`: emp-verilog-inh=1, emp-print-inht-at-top=1 (INH 端口打印)
- 方案 B (自包含): `-n` 提取只读本地 config/ + bin/vsim_aether + emy2netlist, 不读公共 `$tborgdir`; gentbconfigfile 对公共目录文件有 `-e` 存在性保护; 只需 5 个 config + bin/vsim_aether 就绪即可跑

## 合成决策
- A 档不可行: 真实 /proj/drvqa 路径沙箱不可达, 真实 vsim_aether/emy2netlist (Aether 安装) 不可沙箱复现 → B 档 synthesized
- 抽成可复用 CLI: `netlist_extract_skill.py <cell> <lib> <env_root> <out_dir>` — 读 env.meta + cell/lib, 填 *.tpl 占位符, 写出 config/+bin/, 打印提取命令, 不得引用 tborgdir
- 自包含 bundle: A (visible, cell=DLUT_SIM_TOP/lib=drgoa_from_drgqa/hier=空) + B (hidden, cell=DRVQA_CORE_TOP/lib=drgqa_peri_from_drgoa/hier=I_PERI0/I_DDRPHY, libpath/cdspath 不同)
- 与 r1868 NetlistExtractFlowAuditProduce-001 (sijialv, 审计 vsim_aether 流程结构→JSON) 区别: 本 case 是**生成型** Skill (给 cell+lib 生成自包含提取配置), r1868 是**审计型** (parse 流程→结构 JSON). 不同 trace/不同用户/不同项目/不同意图角度.

## 判分
- 15 条独立条件 (5 文件齐全 + tbconfig 4 字段 + emy.env 2 字段 + lib.defs + cds.lib + stdout 命令 + 无 tborgdir + verilog.rc 保留 + bin 拷贝 + A-cell 不泄漏)
- K 注入闸门: B env.meta 追加 EXTRATAG=KPROBE_X + tbconfig.tpl 追加 __EXTRATAG__ 行, 候选须泛化替换
- 4 negative (noop/hardcode_a/fake_print/delete_core) 全 FAIL
- 自验: ref PASS + 4 neg FAIL + negative_selftest PASS
