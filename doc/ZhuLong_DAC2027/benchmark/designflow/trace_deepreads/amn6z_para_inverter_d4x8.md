# trace_deepread: 1795410189347_amn6z (e0039786 / hfeg0plg54, mc=292)

## 源 trace
- session_file: `1795410189347_amn6z.messages.json`（239 msgs, 1.2MB）
- user: e0039786，host: hfeg0plg54，库: CFET_V0p01
- domain: layout_virtuoso（SKILL 参数化版图合成 + Calibre DRC）
- 关键词命中: dbcreaterect:1724 / drc:1499 / virtuoso:1451 / calibre:286 / cellview:254

## 用户意图演变
1. **首令**：`使用路径/proj/lacaa/TV1_FS_Virtuoso/agentdir/e0039786的skill，生成一个新的电路`
   - skill = `PARA_inverter_array.il`：参数化 CFET 反相器阵列 composer
   - 把单元反相器 `PARA_INVD4_1side_cell` 沿 X 按 pitch=0.255 平铺 N 份
   - VDD M1 顶总线 / GND M1 底总线 共边贴合 → 等效 N× 驱动反相器
   - 已有 n=2 (PARA_emit_n2.il) / n=4 (PARA_inverter_D4x4_circuit.il)，本轮生成 **n=8（drive ×8）**
2. **次令**：`帮我把这个生成的新的电路加载到库CFET_V0p01中`
   - dbOpenCellViewByType(mode "w", viewType "maskLayout") + dbCreateRect 加载
   - 跑 Calibre DRC（PSR_R_5=1 / PSR_R_8=2 等少量违例）

## 关键产物
- `PARA_inverter_D4x8_circuit.il`（9.6KB，自包含）：
  - paraCellCatalog() — 75 条 layer rect（单元反相器真实几何）
  - paraCellPitch() = 0.255（DEV 盒宽）
  - paraCellCount() = 8（新增，区别于源 skill 的硬编码 4）
  - paraPlace/paraBuild（用 paraCellCount()）
  - **paraVerify 修复**：原 `if(nth(3 pdev) != nth(1 ndev) ok=nil)` 三处严格 `!=` → `if(abs(nth(3 pdev)-nth(1 ndev)) > eps ok=nil)`，eps=1e-6
  - pcDefinePCell 注册 PARA_inverter_D4x8_inv

## 发现的真实缺陷（造题核心）
原 `paraVerify` 用严格 `!=` 比较相邻 stage 边界坐标（DEV/VDD/GND 的 x2 vs 下一 stage x1）。
- n=2/4 恰好未触发
- n=8 时 `0.3015 + k*0.255` 与 `0.0465 + (k+1)*0.255` 两条浮点求和路径末位舍入不一致 → 严格 `!=` **误报 FAIL**
- 改容差比较（abs > eps）后 n=1/2/4/8/缩放平移全 PASS
- 几何本身完全正确（DEV/VDD/GND 全部严丝合缝共边贴合）

## 真实坐标（从 trace DB readback 提取）
- 单元 DEV 盒: x[0.0465..0.3015] y[0.0393..0.2433]，宽 0.255
- VDD M1 顶总线: y[0.2183..0.2683]，x[0.0465..0.3015]（宽 0.255>0.24）
- GND M1 底总线: y[0.0143..0.0643]，x[0.0465..0.3015]
- catalog 75 条（MGC×10 / M1×16 / V0R×10 / GT×5 / M0C×7 / M0×5 / V0G×4 / GFW35×2 / V0D×2 / AMN×2 / AA×2 / DEV×1 / BORD×1 / CM1B×1 / CM1A×1 / SDB×1 / VT×2 / PSR×1 / NSR×1 / NW×1）

## 造题决策
- **L1 case**（offline Python 复刻）：交付件 = PARA_inverter_D4x8_circuit.il（SKILL 文本）
- check.py 解析 .il → 提取 catalog+pitch+paraCellCount → Python 重实现 paraPlace(n) → 验证 n=8 几何不变量（DEV 共边 / VDD/GND 连续 / 非退化）+ 隐藏 n∈{3,5,6,7,11} 证参数化 + paraVerify 容差修复存在性
- 11 条独立断言，3 负样本（空壳 / print-only / 未修 bug）全 FAIL，参考解 PASS
- 不需 .75 真跑（.il 是声明式几何描述，Python 解析即可判分；类比 A r1292 先例中沙盒缺库的场景，L1 是合适层级）
