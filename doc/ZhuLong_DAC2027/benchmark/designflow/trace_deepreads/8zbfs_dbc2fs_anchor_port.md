# deepread: 1795767094604_8zbfs (chentong @ hfeg0pkn003)

- shard A, domain eda_other, mc108 (verilog:206 / lvs:61 / netlist:54)
- 30 msgs, 158KB, L1 离线 Python 脚本编辑, 单轮闭环
- trace-faithful A 档, 交付 case `Dbc2FsAnchorPort-001`

## 真实任务

`/home/chentong/1fenzu`（库精简流水线 .pyw，433 行）的 `family_base()` 用 `'DBC'` 做几何前缀
锚点归一族。用户要把锚点改成 `'FS'`，**其它基础逻辑不动**。后续追加「整体逻辑再检查一遍
基础逻辑和原来是否有变化 除了识别方式」——明确禁止加额外逻辑。

## family_base 原版逻辑（DBC 锚点）

```python
def family_base(name):
    idx = name.find("DBC")
    if idx == -1: return name
    j = idx - 1
    while j >= 0 and name[j].isdigit(): j -= 1
    if (idx - 1 - j) > 0: return name[:j+1] + "x"   # DBC 前有数字→去数字补 x
    return name[:idx]                                 # DBC 前无数字→截到 DBC 前
```

- `AIOI21D1DBCP51..` → `AIOI21Dx`（DBC 前有数字 1）
- `TIELDBCP51..` → `TIEL`（DBC 前无数字）
- `CLK_GEN` → `CLK_GEN`（无 DBC）

## agent 流水线

1. read_files 读 1fenzu（433 行）
2. editor 改顶部 docstring 第 8 行 DBC→FS + family_base docstring 与 body DBC→FS
   **并额外加 `if idx == 0: return name` guard**（FS 开头名如 FSBUF.. 截不出基名）
3. 写 test_1fenzu_fs.py：先用 ast 提取 family_base 源码 → 失败（Python<3.8 无 `end_lineno`）
   → 改按行切片提取 + exec
4. 9 用例全 PASS（含 FSBUF4→FSBUF4，因 guard）
5. 用户追问「基础逻辑是否变化 除了识别方式」
6. agent 逐函数比对，发现 guard 超范围 → **撤掉 guard**，family_base 与原版逐行一致仅锚点不同
7. 重跑 9 用例全 PASS：**FSBUF4 → `""`**（空串，与原版 DBC 开头行为对等）

## 关键判分巧思

trace 里 agent 第一版（带 guard）被用户驳回。故把以下做成硬断言：
- `FSBUF4` → `""`（FS 开头返回空串，禁止 guard）—— 带 guard 的提交在此 FAIL
- 源码审查：family_base 体不含 `idx == 0` 字样
- 旧 DBC 名（`AIOI21D1DBCP40..`）返回原名（证明 DBC 已移除）

负样本 over_guard.py（agent 第一版）必然 FAIL；noop_dbc.py（未改）与
wrong_anchor_fsp.py（错锚点 "FSP"）亦 FAIL。

## 交付

- A = 原版 1fenzu.py（DBC 锚点，忠实副本）
- B = hidden family_base_cases_b.json（8 条 input/expected，P40H160 几何后缀 +
  FSBUF4/ANALOG_BLK/DBC 旧名边界 + 源码审查规则），B 永不进 SUT 沙箱
- check.py：按行切片提取 family_base + exec，在 B 8 用例上验证行为 + 源码审查
  （FS 锚点 / DBC 消失 / 无 guard），13 断言
- ref = 原版 DBC→FS（sed 全局替换），0 DBC、无 guard
- 6 负样本全 FAIL（over_guard / noop_dbc / wrong_anchor_fsp / 3 degraded）
