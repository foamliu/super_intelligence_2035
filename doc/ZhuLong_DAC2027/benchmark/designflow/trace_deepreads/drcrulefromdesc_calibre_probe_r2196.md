# DrcRuleFromDesc-001 L2.live 升级探针 (r2196)

**日期**: 2026-12-06 · **session**: designflowC_r2196-probe · **host**: .75 hfhds201
**calibre**: v2020.1_36.18 (`/apps/mentor/calibre/2020.1_36/aoi_cal_2020.1_36.18/bin/calibre`)
**目的**: 判定 DrcRuleFromDesc-001 (kenwang mc241, @description→SVRF code 开发器, 14 static regex, 无真 calibre) 是否可通病A 升级。

## 1. case 性质

候选 **author SVRF**（自己写 INT/ENCLOSURE/AREA/NOTCH 语句从 @description）→ 静态 regex 只查 op 类型 + 层名 + 阈值存在性，不验 SVRF 语法合法性 → 通病A 牙**可能**存在。表面上是高价值升级候选。

deliverable `gen_rules.py` 读 rules 卡（含已开发参考规则 + 仅 @description 未开发规则）→ 按描述补 SVRF code。hidden B = M3 connectivity deck（M3_W_2/M3_S_2/M3_E_1/M3_A_1/M3_N_1 五条待开发）。

## 2. .75 calibre 实跑探针

### 2.1 reference (golden) deck 编译

judge-built preamble（LAYOUT SYSTEM GDSII + LAYER MAP M3/M3_drawing/M3_dummy/M4 + DRC RESULTS/CHECK TEXT）+ strip @description 行 + reference gen_rules.py 在 B 上的输出 deck：

```
M3_W_2 { INT M3 < 0.018 ABUT < 90 SINGULAR REGION }
M3_E_1 { ENCLOSURE M3 M4 < 0.008 REGION }
M3_A_1 { AREA M3 < 0.040 REGION }
M3_N_1 { NOTCH M3 < 0.016 REGION }
```

`calibre -drc probe.deck` → **ERROR SYN1 line 36 "unrecognized operation"**（NOTCH 行）。

### 2.2 NOTCH 操作合法性隔离测试

| deck | 语句 | calibre 结果 |
|:--|:--|:--|
| notch_test | `M3_N = NOTCH M3 < 0.016` | **SYN1 unrecognized operation** |
| notch_int | `M3_N = INTERNAL M3 NOTCH < 0.016` | SPC2 (preamble DRC CHECK TEXT 参数问题，未达 NOTCH 语义) |

⇒ **`NOTCH` 不是 calibre v2020.1 SVRF 的合法顶层操作**。reference solve 把 @Notch 映射到 `NOTCH` op → golden deck 必 COMPILE_FAIL。

### 2.3 broken control deck

构造通过静态 14 regex 但 SVRF 语法破损的 control deck（`INT M3 0.018 ABUT 90` 去 `<`、`ENCLOSURE M3 0.008` 去 M4+`<`）→ calibre 仍报 line 36 NOTCH SYN1（calibre 先报 NOTCH unrecognized，未达 INT/ENCLOSURE 语义错）。

## 3. 升级判定 — **skip_na（不可升级，会造假阴性）**

- reference (golden) deck 因 `NOTCH` op calibre 编译失败 → 加 check_live 会制造**假阴性**（正确解被判 FAIL），破坏 case。
- `NOTCH` 是 reference solve 的 op 映射选择（@Notch → NOTCH），不是候选产出属性。修 reference solve 改用合法 calibre notch 等价（如 INTERNAL/EXTERNAL + NOTCH 修饰）= 越界改 reference + 改 static check (h) op-type 映射 + 偏离 trace（用户 kenwang 的 PDK QA 流是静态规则开发，模板里 NOTCH 写法来自既有 rules 卡）。
- 与 r2172 DrcDeckCodegenFromDesc 同型：**给定模板/reference 产出 deck 因非法 SVRF op calibre 编译失败 → check_live 不可加**。
- trace 真实意图 = 从 @description 静态开发 SVRF code（规则卡是 description-stub 集合，非可运行 deck；用户做的是 codegen + 静态校验，未跑 calibre）。任务形态忠实 L1。
- check.py 14 断言已覆盖：op 类型对应(h) + 层名一致(i,含 ENCLOSURE 双层) + 阈值一致(j) + 规则名保留(f) + 全部补出 code(n) + 交叉输入 guard(l) + 无禁调用(m)。通病A 牙虽理论上存在（regex 不验语法），但被 reference 自身 NOTCH 非法阻塞，无法安全加 check_live。

## 4. 结论

| case | 判定 | 理由 |
|:--|:--|:--|
| DrcRuleFromDesc-001 | **skip_na（不可升级）** | 候选 author SVRF（通病A 理论适用）BUT reference solve emit `NOTCH` op calibre v2020.1 SYN1 拒 → golden deck COMPILE_FAIL → check_live 制造假阴性；修 reference = 越界改 case 语义；trace 忠实 L1 静态规则开发 |

**附注（供 reference 维护参考，非本轮动作）**：reference gen_rules.py 的 `@Notch → NOTCH` 映射产出的 deck 在真 calibre 下不可编译。若未来要让本 case 支持 L2.live，需先把 NOTCH 改为合法 calibre notch 检查形式（并同步 static check h 的 op-type 映射 + test_rationale），属 case 重设计而非非侵入升级。

## 5. 证据
- .75 session `designflowC_r2196-probe_DrcRuleFromDesc-probe_0`（已 close）
- probe.deck / broken.deck / notch_test.deck / notch_int.deck（session 已清理，结论存证于此文件）
- calibre v2020.1_36.18 @ hfhds201
- 本文件即结论存证；未触任何 case JSON / check.py / assets（纯探针）
