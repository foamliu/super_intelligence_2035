# trace_deepread · 7bjmu · RandTbCoverageAuditProduce-001

- **session**: `1794296382826_7bjmu.messages.json` (+ .messages.archive.json)
- **user/host**: wellesc @ hfeg0pkn004 (Welles Chen, PDC/Design Team 3)
- **mc**: 42 (verilog:67;netlist:14;drc:4;lvs:2); archive kw verilog:4177/lvs:1765/drc:598/netlist:308
- **agent**: lead (cline_cli)
- **取料**: .75 open_session 秒级 + ssh hfeg0pkn004 scp 7bjmu.messages.json 47KB + archive 2.3MB RC0
- **结构**: recent 32 msgs (continuation, cleanup temp scripts) + archive 428 msgs (主体覆盖分析)

## 用户原话 (archive msg0, ts=1794296384181)
> 「/home/wellesc/VerilogLibVerifiy/b_random_TB 请你分析一下该生成randTB的脚本对 /home/wellesc/VerilogLibVerifiy/01_veriloglib_golden 的覆盖情况。请你把所有的情况都写出来，写成一个文档，我交接给隔离环境的Agent来独立改进」

## 真实任务流
- **对象**: `b_random_TB/rand_stim_gen.py` (随机激励 TB 生成器) vs `01_veriloglib_golden/` (3 子库: 00_drcoa_stdcell_dut / 01_drcoa_digital_dut / 02_drcoa_stdcell_ac_dut)
- agent 跑 `coverage_analyzer.py --analyze-refs`:
  - 数量覆盖 100%: lib00 1529/1529, lib01 622/622, lib02 1982/1982, 合计 4133/4133, missing=0, extra=0
- agent 写 `_deep_analysis.py` 做质量分级:
  - lib00: ref_assert=500, xor_check=3, capture_only=1026 (total 1529)
  - lib01: ref_assert=133, xor_check=51, capture_only=438 (total 622)
  - lib02: ref_assert=721, xor_check=34, capture_only=1227 (total 1982)
  - **结论**: ~33% TB 带功能断言 (check_level/check_xor), ~67% 仅 CAPTURE 冒烟
- 发现 bug: `rand_stim_gen.py` NET 路径硬编码 (指向 `BASE/00_drcoa_stdcell_dut/...` 而非 `BASE/01_veriloglib_golden/00_...`), `--list` 崩; `split_netlist()` 剥离端口总线位宽
- 产出 `coverage_handover.md` 交接文档 (9 节, 后续会话又补第 9 节自评 7 项完备性缺口)
- recent 32 msgs = 后续会话: cleanup 临时构建脚本 (_v2s_*/_build_v2.py 等)

## 造题子任务
取「可复用覆盖审计脚本」核心子任务造题, A 档 trace-faithful (保留 wellesc/b_random_TB/rand_stim_gen.py/01_veriloglib_golden 真实场景与 33%/67% 实测质量缺口作为背景)。

交付 `rand_tb_coverage_audit.py` (纯 stdlib, 接口 `python3 rand_tb_coverage_audit.py <golden.v> <tb_dir>`, JSON 打印 stdout):
- 解析 golden `^module\s+(\w+)` (MULTILINE, 反 endmodule/注释误匹配)
- 扫 tb_dir `tb_<cell>.sv` → cell 名
- covered/missing/extra + coverage_pct(2位小数)
- by_category (仅 covered TB): check_level→ref_assert, check_xor→xor_check, else capture_only
- pattern_distribution (golden 全集, first-match-wins): 子串 [nand2,nand3,nor2,nor3,aoi21,aoi22,oai21,oai22,xor,and2,or2] (xor 在 or2 前, nand2 在 and2 前, nor2 在 or2 前) + 前缀 [inv,buf,ff,lat,mx] + other
- category_examples (≤3 sorted) + diagnosis

A=golden_A.v(16 cell)+tb_dir_A(16 TB: 15 covered+1 extra, 1 missing); 隐藏 B=golden_B.v(14 cell)+tb_dir_B(13 TB: 12 covered+1 extra, 2 missing). A≠B 全维度 (count/coverage/category/pattern).

check 13 断言 (①zip+compile ②9顶层键 ③B summary ④B by_category ⑤B missing ⑥B extra ⑦B pattern ⑧B cat_examples ⑨B diagnosis含85.71 ⑩交叉A守卫 ⑪确定性 ⑫退化空输入全0 ⑬pattern优先级 nand2>and2/nor2>or2/xor>or2).

自验: ref PASS(13/13) + 4 negative (empty/print_only/hardcode_b/core_deleted) 全 FAIL + negative_selftest 过 + SKIP_RUN 框架部署干净无泄漏 (A shard 619 cases, 总仓 2696).

台账: mark 7bjmu → case (RandTbCoverageAuditProduce-001). covered 629→630.
