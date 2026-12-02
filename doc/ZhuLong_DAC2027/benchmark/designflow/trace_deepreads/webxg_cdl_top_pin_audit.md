# trace_deepread · 1796087427997_webxg (ivyli @ hfeg0plg79)

- **user**: ivyli  
- **host**: hfeg0plg79  
- **session**: 1796087427997_webxg.messages.json (170KB, 55 msgs, post-scan fresh 2026-11-30 11:09)  
- **match_count**: 23 (post-scan fresh, 不在 041358 summary.tsv；density-derived A-domain kw 计数)  
- **domain**: eda_other (CDL netlist / LVS / pin audit)

## 用户意图（trace-faithful）

U@0: `/proj/drvqa/V0/ver/lvs/drvqa_cmos_top/DDR5TOP/DDR5TOP.cdl 统计这个 cdl 中 DDR5TOP 的 top pin 数量`

## assistant 工具链与关键产物

1. `get_agent_policy_status` + `read_files`（前 60 行）→ 文件 ~5.6GB，读不动。
2. editor `ddr5top_pins.py`（Python 流式扫 `.SUBCKT DDR5TOP` header + `+` 续行，数 pin）→ run_approved_command 报错：远端 Python 3.7.1 locale 坏（zh_CN.UTF-8）。
3. editor `check_env.sh` 探环境 → 确认 locale 坏。
4. editor `subs_all.sh`：`awk` 扫所有 `.SUBCKT` 行数 pin → 列出 `DDR5TOP : 201 pins`（初步，未算续行）。
5. editor `ddr5top_pins.sh`：`grep -n` 定位 `.SUBCKT DDR5TOP` 行号 + `awk` 数续行 token。
6. editor `ddr5top_summary.sh`：分类统计 → 报 **64,875,365 pins**（初步）。
7. editor `ddr5top_bounds.sh`：发现 header 有 **649,135 行 `+` 续行**（ends @ line 1,105,046），后接 `*.PININFO`，再接 instances。判定 **flatten 后网表**（内部节点全提升到 top 端口）。
8. editor `ddr5top_verify.sh` / `ddr5top_verify2.sh`：两种独立数法交叉验证 → 差 67。
9. editor `ddr5top_diag.sh`：定位差异原因——**`awk split()` 在 >1MB 单行静默截断**。
10. editor `ddr5top_final.sh`：改用 `grep -o` 流式 token 计数（不持内存）→ 稳定。
11. editor `ddr5top_sanity.sh`：sanity check（末尾 token 完整、char count）。
12. editor `ddr5top_cmp.sh`：与兄弟单元对比（m512Meg 2,028,748 / Array8G_T 32,441,721 pins）。

## 最终结论（U@54）

`DDR5TOP` top pin = **64,875,432**：
- `.SUBCKT` 行 = 780618，续行（`+`）数 = 324,428，header 总行 = 324,429
- bus pin（带 `<n>`）= 64,873,035
- 以 `!` 结尾 = 496
- plain 单 bit = 1,901
- 唯一 pin 名 = 64,875,432（无重复）
- 最大 bus 下标 = 591
- `*.PININFO` 方向条目 = 3,240
- 判定：flatten 网表（内部节点全提升到 top 端口）

## 工程含义

- flatten 网表：原内部节点被全部提升为 top 端口，故 pin 数爆炸（64M 量级）。
- `awk split()` 对 >1MB 单行静默截断（field ceiling），必须用流式 token 计数（`grep -o` 或 Python `str.split`）。
- top cell = 文件最后一条 `.SUBCKT`（CDL 惯例：top 定义在所有 subcell 之后）。

## 抽成 case

真实 5.6GB 生产网表不可沙箱复现 → 抽成 `cdl_top_pin_audit.py <cdl_file>` CLI，结构同构精简 bundle：
- **bundle_a**（可见）：TopA，18 pins（bus 10 / bang 3 / plain 5），cont 7，max_idx 255，pininfo 8，siblings {sub_cell1:2, sub_cell2:3, sub_cell3:4}。
- **bundle_b**（隐藏）：AnalogTop，25 pins（bus 14 / bang 4 / plain 7），cont 10，max_idx 201，pininfo 9，siblings {adc_core:5, dac_core:6, ldo:3}。每维不同。
- check 自带独立 per-line regex tokenizer 在 B 上复算期望（与 ref 的 join-then-split 策略不同）。
- 反硬编码 K 注入闸门：往 B 副本注入 K 行 `+` 续行（每行 1 bus pin `<900+i>` + 1 plain pin），total/bus/plain/cont/max_idx/unique 须精确随 K 变。
- 20 断言，4 negative（empty/noop_print/hardcode_a/delete_core）全 FAIL。
