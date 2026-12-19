# deepread: 3v1or — nlvt_dbc LDE 表征 DUT list 生成

## trace
- user: yansonw @ hfeg0plg54 (10.129.35.73)
- session: 1796192179281_3v1or.messages.json (814KB / 203 msgs)
- domain: characterization (LDE)
- mc=123, hspice:300 cmos:31 mosfet:29

## 对话流
1. msg0-11: 检测 MQAP2 MCP server（connect/verify 通过）
2. msg12-36: 读入 SPICE 模型卡 model_thick.sp（parse_model_card，28 文件 / 127 sections / 15 subckts / 4736 params）
3. msg37-43: 枚举 MOSFET（15 器件：10 subckt + 5 bare .model）
4. msg44-61: 生成 cfg for ntk（DUT list w/l/sa/sb，scale=0.855，6 行）
5. msg62-70: 更新 DUT（w 与 l 数值互换）
6. msg71-95: build_plan → precheck → dry_run → 真仿真（HSPICE，36 值产出）
7. msg96-104: 画 etest vs SA 图（SA=0.0877u 基准，vt 相减，id 百分比）
8. msg105-137: 读 35H model.lib，枚举 16 MOS（8 族 × 2 corner dbc/fs）
9. msg138-150: device_dims 拿 nlvt_dbc 12-bin 格点（NFIN 1.0-8.2，L 6nm-58.2nm）
10. msg151-170: 生成 DUT 尺寸列表（采样：L 区间端点并集 × nfin 整数；w=0.049u*(nfin-1)+0.035u*nfin；wgaa=0.035u；40 行）
11. msg171-202: 生成 cfg（35H_*，corner=tt，vdd=0.75）→ 阻塞于模型包缺件 dio_esd_dbc.lib

## reframe
核心 judgeable kernel = **DUT 尺寸列表生成器**（`gen_dut_list.py`）：
- 输入：bin 格点 JSON（device/wgaa_um/fin_pitch_um/bins，每 bin 含 nfin_min/nfin_max/l_min_um/l_max_um）
- 采样：L 端点并集（所有 bin l_min/l_max 去重排序）× NFIN 整数（全局 [min,max] 内整数）笛卡尔积
- 公式：w = fin_pitch*(nfin-1) + wgaa*nfin
- 输出：`w wgaa l nfin` 行（u 后缀，nfin 升序 + L 升序）

为何选此 kernel：纯 Python、可移植、判分对象明确（结构化表）、换 config 仍正确 → 防硬编码 + hidden B 可行。
cfg 生成 / 真仿真 / 画图 依赖 MQAP2 MCP + HSPICE + 生产路径模型包，沙箱不可达，不进 case。

## 资产
- A: bins_A.json（nlvt_dbc 12-bin，wgaa=0.035，fin_pitch=0.049）+ prompt.txt + AI_USAGE.md
- hidden B: bins_B.json（nsvt_dbc 6-bin，wgaa=0.040，fin_pitch=0.042，NFIN 1.0-6.0，L 3 区间 0.008-0.060，24 行 vs A 40 行）

## check.py 15 断言
(a)无泄漏 (b)py_compile (c)无参非零退出 (d)B跑exit0非空 (e)行格式解析 (f)行数=L端点×nfin整数 (g)wgaa恒定==config (h)w公式逐行 (i)L集合==端点并集 (j)nfin集合==整数 (k)笛卡尔积完整无重复 (l)防硬编码B!=40且无0.0582且wgaa!=0.035 (m)幂等 (n)行序nfin升L升 (o)3seed排序不变

## 自验
ref PASS 15/15 / 3 neg(empty/print_expected/hardcoded_a)全 FAIL / ref A 40 行 / ref B 24 行
