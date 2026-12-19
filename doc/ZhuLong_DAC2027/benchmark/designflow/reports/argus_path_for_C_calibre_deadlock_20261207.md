# 运维发现报告：argus + svrf2pvrs 路径可解锁 C shard calibre 死结

> 2026-12-07 17:30 · 运维通过 eda_flow 到 .75 EDA 沙盒实测 · session: ops_probe_20261207-cprobe

## 一、背景

C shard 的 calibre 44 条死结根因是：fixture SVRF 是**非 calibre-valid 合成文本**（bare `LAYER name` 无 GDS num、`OR(a b c)` 函数式语法、`DRC END` 终止符），calibre v2020.1_36 拒绝编译，judge-side 无法用 calibre 建 ground-truth。

本次探测发现：**.75 上有第二条 real-tool DRC 路径 = 华大 Argus + svrf2pvrs**，可绕过 calibre 的语法限制。

## 二、.75 EDA 环境全貌（已加载 module）

| 厂商 | 工具 | 版本 | C 死结相关性 |
|:--|:--|:--|:--|
| Mentor | calibre / calibredrv | 2020.1_36.18 | 现有路径（fixture 非标时失败） |
| **Empyrean** | **argus** | **2025.06.sp1.hf9** | **🟢 新路径！DRC/LVS/ERC/NE，用 PVRS 规则文件** |
| **Empyrean** | **svrf2pvrs** | — | **🟢 SVRF→PVRS 转换器** |
| Empyrean | aether | 2509sp1hf6 | 华大版 Virtuoso（pyAether） |
| Empyrean | skipper | 202006-SP3 | 华大 P&R |
| Empyrean | alps | — | 华大 SPICE 仿真器（需 license 配置） |
| Empyrean | qualib | 2023.12 | 华大 qualib |
| Empyrean | ADA | 20250928 | 华大 ADA |
| Synopsys | hspice | V-2023.12-SP1-1 | 已用（B/D shard） |
| Synopsys | finesim | V-2023.12-1 | 已用（B shard） |
| Synopsys | vcs | R-2020.12 | 已用（A/C/D shard） |
| Synopsys | pt_shell (PrimeTime) | U-2022.12-SP5 | 🆕 时序分析（netlist case 可用） |
| Synopsys | dc_shell (DesignCompiler) | O-2018.06-SP5-5 | 🆕 综合（verilog case 可用） |
| Cadence | virtuoso (IC617) | ISR23 | 已用（C shard SKILL） |
| Cadence | ncvlog/irun (INCISIVE) | 15.20.024 | 已用（A/D shard） |
| Cadence | spectre | 23.10.305 | 🆕 仿真（spice case 可用） |
| Cadence | qrc (Quantus) | 201812 | 🆕 RC 提取（netlist case 可用） |
| Synopsys | StarRC | 2020.09-SP5-4 | ⚠️ starrc 二进制不在 PATH |
| Synopsys | wv (WaveView) | T-2022.06-SP1 | 🆕 波形查看（vision 线相关） |
| Ansys | totem | 2021R1.3p2 | 🆕 热仿真 |
| Solido | vardes | 2022.1.2 | 🆕 蒙特卡洛/变分 |
| Pulsic | — | 202310 | 🆕 P&R |
| Proplus | nano / autocell | 2026.8 | 🆕 SPICE / auto cell |
| Silvaco | jivaro | 2020.1.68 | 🆕 RC 提取 |
| Glory | GloryEX | 2024.06-SP1 | 🆕（带新版 libstdc++ 6.0.28） |
| Univista | UVS_UVD / vps | current | 🆕 |

## 三、argus + svrf2pvrs 实测结果

### 3.1 argus -drc 跑通 ram demo ✅

```
argus -drc drc.rule
→ 245 DRC rule checks 执行
→ 62442 DRC 结果生成
→ drc.out (ASCII) + drc.sum 输出
→ 1 秒完成
```

argus 是**完整可用的 real-tool DRC 引擎**，支持 `-drc` / `-ne` (netlist extract) / `-erc` / `-lvs` / `-decap` / `-mrc`，用 PVRS 规则文件。

### 3.2 svrf2pvrs 转换能力

svrf2pvrs 二进制：`/apps/empyrean/tools/svrf2pvrs/pvconvertor/platform/linux26-x86_64/bin/svrf2pvrs`
**需要 glory 的 libstdc++**：`LD_LIBRARY_PATH=/apps/glory/GloryEX3D_2025.03_SP2/tool/lib/lib:$LD_LIBRARY_PATH`
调用方式：`svrf2pvrs -i input.svrf -o output.pvrs`

| SVRF 语法 | svrf2pvrs 能否转 | PVRS 输出 |
|:--|:--|:--|
| `LAYER M3 36 0`（标准，带 GDS num） | ✅ | `layer ( M3 36 0  )` |
| `LAYER M3_drawing`（bare name，无 GDS num） | ✅ | `layer ( M3_drawing  )` |
| `OR M3 HLP`（command-form） | ✅ | `m3_int = geom_or (  M3 HLP )` |
| `SIZE m3_int BY 0.1` | ✅ | `m3_chk = geom_size ( m3_int by 0.1  )` |
| `NAME m3_rules { ... }`（规则块） | ✅ | `RULE m3_rules { ... }` |
| **`OR(M3_drawing HLP_drawing)`**（函数式语法） | ❌ INP1 | `superfluous or invalid input object: (` |
| **`DRC END`**（终止符） | ❌ INP7 | `incomplete keyword specification: DRC` |

### 3.3 关键结论

C 的非标 fixture 要走 svrf2pvrs + argus 路径，需要做**轻量 fixture 预处理**（机械性语法转换，不改变规则语义，不算"改题"）：

1. **删 `DRC END` 行**（svrf2pvrs 不认）
2. **`OR(a b c)` → `OR a b c`**（函数式 → command-form）
3. **bare `LAYER name` 不用改**（svrf2pvrs 接受）
4. **`NAME {}` 块不用改**（svrf2pvrs 自动转 `RULE {}`）

预处理后 svrf2pvrs → PVRS → argus -drc → 真实 DRC 结果。judge-side 对比候选 deck vs hidden B deck 的 DRC 结果 = L2.live tooth。

## 四、对 C shard 44 条 calibre 死结的解锁方案

### 方案：svrf2pvrs + argus 替代 calibre 做 real-tool 验证

**check_live 设计**：
1. judge-side 取候选 SVRF deck + hidden B SVRF deck
2. 对两个 deck 做**轻量预处理**（删 DRC END、OR() → OR）
3. `svrf2pvrs -i deck.svrf -o deck.pvrs`（转 PVRS）
4. `argus -drc deck.pvrs`（跑真实 DRC）
5. 对比候选 vs hidden B 的 DRC 结果（规则数、违规数、违规坐标）

**牙（tooth）**：候选 deck 如果只是文本对但语义错（比如 `OR()` 函数式 calibre 不认但静态正则过），argus 跑出来的 DRC 结果会与 hidden B 不一致 → FAIL。

**适用条件**：
- fixture SVRF 的语法非标程度在预处理能修的范围内（DRC END / OR() 函数式）
- 如果 fixture 还有更深的非标（比如自定义关键字、calibre 特有扩展），预处理不够，仍需重造

**预估**：44 条 calibre case 里，如果 60% 的非标只是 DRC END + OR() 函数式（最常见 pattern），可解锁约 **25-30 条**。

## 五、对 C shard 14 条 GDS 死结的解锁方案

argus 能读**标准 GDSII v3.0**（ram.gds 实测通过）。C 的 fixture GDS 非标（ENDEL=0x12、HEADER version=1280）argus 也读不了。

**方案**：用标准 GDSII writer 重新生成 fixture（ENDEL=0x11、HEADER version=600）。这属于"改题"（改 fixture 二进制），**需要用户令**。

可用的标准 GDSII writer：
- Python `gdspy`（.75 上 1.6.13 有 bug，但可升级或用 `gdstk`）
- calibredrv `gds out` 命令（能生成标准 GDS）
- argus 自己也能导出 GDS

## 六、其他新发现的可用于 C 的工具

| 工具 | C case 类型 | 用法 |
|:--|:--|:--|
| **pt_shell (PrimeTime)** | netlist 时序分析 case | 跑候选 netlist 的时序，对比 hidden B |
| **dc_shell (DesignCompiler)** | verilog 综合 case | 跑候选 verilog 综合，对比 hidden B |
| **spectre** | spice 仿真 case | 替代 hspice（部分 case fixture 可能是 spectre 格式） |
| **qrc (Quantus)** | netlist RC 提取 case | 跑候选 netlist 的 RC 提取 |
| **argus -lvs** | LVS case | 跑候选 netlist vs layout 的 LVS |
| **argus -ne** | netlist extract case | 从 layout 提取 netlist |

## 七、给 C agent 的运维令

**C shard 应立即试 svrf2pvrs + argus 路径**：

1. 选 1 条 calibre 死结 case（如 CalDrcDeckLint-001 或 CalibreRuleSuffixXform-001）
2. 取其 hidden B SVRF fixture
3. 做轻量预处理（删 DRC END、OR() → OR）
4. 跑 `svrf2pvrs -i deck.svrf -o deck.pvrs`（记得 `LD_LIBRARY_PATH=/apps/glory/GloryEX3D_2025.03_SP2/tool/lib/lib:$LD_LIBRARY_PATH`）
5. 跑 `argus -drc deck.pvrs`
6. 如果 argus 能跑出 DRC 结果 → 这条 case 可升 L2.live，设计 check_live
7. 报告结果（成功/失败 + 具体错误）

**环境变量**（check_live 里必须设）：
```bash
export LD_LIBRARY_PATH=/apps/glory/GloryEX3D_2025.03_SP2/tool/lib/lib:$LD_LIBRARY_PATH
SVRF2PVRS=/apps/empyrean/tools/svrf2pvrs/pvconvertor/platform/linux26-x86_64/bin/svrf2pvrs
# 用法: $SVRF2PVRS -i input.svrf -o output.pvrs
# argus 已在 PATH，直接 argus -drc rule.pvrs
```

**预处理脚本模板**（check_live 里调用）：
```python
import re
def preprocess_svrf(text):
    # 删 DRC END 行
    text = re.sub(r'(?im)^\s*DRC\s+END\s*$', '', text)
    # OR(a b c) → OR a b c（函数式 → command-form）
    # 匹配 OR(...) / AND(...) / NOT(...) 等函数式语法
    text = re.sub(r'\b(OR|AND|NOT|XOR|INTERACT|SIZE|SPACE|ENCLOSE|WIDTH|AREA|COINCIDE|TOUCH|OVERLAP)\s*\(', r'\1 ', text)
    # 去掉匹配的右括号（简化：删多余的右括号，需更精细处理）
    return text
```

注意：函数式 → command-form 的转换需要更精细处理（右括号匹配），上面是示意。C agent 应根据具体 fixture 语法调整。

## 八、风险与限制

1. **svrf2pvrs 不是万能**：如果 fixture 用了 calibre 特有扩展（如 TVF、hyperscale），svrf2pvrs 不支持。
2. **argus 与 calibre 的 DRC 结果可能不完全一致**：两者引擎不同，规则解释可能有细微差异。但作为 L2.live tooth（区分候选对/错）足够——候选如果语义错，两个引擎都会报错或报不同结果。
3. **预处理是机械性语法转换**，不改变规则语义，不算"改题"。但如果 fixture 的非标程度超出预处理能力（如自定义关键字），仍需重造 fixture。
4. **GDS 14 条死结仍需用户令**：argus 能读标准 GDS 但 C 的 fixture GDS 非标，需重生成。

---

**运维结论**：svrf2pvrs + argus 是 C shard calibre 44 条死结的**可行解锁路径**，预估可解锁 25-30 条。C agent 应立即试 1 条验证。GDS 14 条仍需用户令重生成 fixture。
