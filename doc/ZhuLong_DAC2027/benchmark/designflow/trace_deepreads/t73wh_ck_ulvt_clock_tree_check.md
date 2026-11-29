# t73wh deepread — CK*ULVT clock-tree check & swap report (PrimeTime TCL)

- trace: 1795589240196_t73wh (e0045128 @ hfeg0pkn002, mc34, verification/A-domain)
- msgs: 129, 795KB. agent=vibe (cline). 产物: /home/e0045128/sandbox/pt/check_ck_ulvt_report.tcl (199 行, 8557B) + test_logic.py (206 行 Python 端口验证).
- scp OK (hfeg0pkn002 world-readable).

## 用户真实意图（trace-faithful，U1→U115 迭代精化）

e0045128 要写一个 **PrimeTime TCL 脚本** `check_ck_ulvt_report.tcl`，检查 clock tree 上所有 cell 是否都是 `CK*ULVT`（clock-type ultra-low-VT），产 3 个 report：

1. **ill_ck_type.rpt** — 所有「不是 CK*ULVT」的 cell (inst_name + ref_name)。
2. **swap_ck_type.rpt** — CK-type cell 但 VT 后缀是 SVT/LVT/LVTLL/ULVTLL → 改名成对应 ULVT 名（中间部分不变）；以及非 CK cell 但找到了 CK*ULVT/宽松 ULVT 候选 → 输出 inst + old_ref -> chosen_alternative。
3. **cannot_swap_to_CK_ULVT.rpt** — 非 CK cell 且**确实换不到 CK*ULVT**（候选列表空 NO_ULLVT_ALTERNATIVE，或无任何候选匹配 NO_MATCH_IN_ULVT_LIBS）。

## 关键技术点（判分「牙」锚点）

### A. cell size 提取
`get_size_from_ref`: ref_name 里第一个 `D` 后跟的数字串 = size。e.g. `BUFFD10DBCP...` → 10, `CKLNQD1DBCP...` → 1。用 `regexp {D([0-9]+)}`。

### B. CK VT 分类（顺序敏感）
`classify_ck_vt(ref)` 用 `string match`（glob）判后缀，**顺序必须 ULVTLL → LVTLL → ULVT → SVT → LVT**：
- 因为 `CK*ULVT` 会匹配 ULVTLL 结尾？不会（ULVTLL 结尾 = "ULVTLL"，*ULVT 要求结尾 "ULVT" 4 字符，ULVTLL 结尾 4 = "VTLL"≠"ULVT"）。但 `CK*LVT` **会**匹配 `...ULVT`（结尾 3 = "LVT"）⇒ 必须先判 ULVT 再判 LVT。
- 返回 ULVT/SVT/LVT/LVTLL/ULVTLL/other。

### C. to_ulvt_name（VT 后缀改名）
`string range $n 0 end-N` 砍尾 N 字符再接 "ULVT"：ULVTLL→end-6, LVTLL→end-5, SVT/LVT→end-3。中间部分（CK 与 VT 后缀之间）保持不变。

### D. pick_candidate 优先级搜索（核心难点 · U29/U53/U71 三轮精化）
对 `get_alternative_lib_cells -libraries [get_libs *ULVT*] $inst` 返回的候选 list，按**有序关键词逐个扫整个 list**，第一个命中的关键词返回 `{cell pattern}`，整个 list 都不命中才换下一个关键词：

```
1. CK*D${size}[A-Z]*ULVT   (CK 类 + 同 size + size 后必跟字母)
2. CK*D4*ULVT              (CK 类 + D4 兜底)
3. CK*ULVT                 (CK 类任意)
4. *D${size}[A-Z]*ULVT     (宽松 同 size)
5. *ULVT                   (宽松 任意)
```

**`[A-Z]` 约束（U53）**：`$size` 后必须紧跟一个大写字母才算匹配，防止 `D10` 被当成 size=`D1` 的子串匹配（`D1` 后是 `0` 数字非字母）。

**TCL 括号转义（U71）**：`[A-Z]` 在双引号字符串里会被 Tcl 解析器当命令替换起始符 ⇒ 必须写成 `\[A-Z\]`（转义成字面 `[A-Z]`），再交给 `string match` 当字符类。

### E. 库前缀剥离（U81 real-case debug）
`get_alternative_lib_cells` 返回的候选名带 `library_name/` 前缀（e.g. `DBCP51H180L6W25T5_BASE_ULVT_.../BUFFD12...ULVT`）。必须先用 `regexp {^.*/([^/]*)$}` 剥前缀取 base cell name，再 match `CK*ULVT` 模式。否则带前缀的名永远不匹配 CK*。**U130 real case**：BUFFD12...LVT (size12) 的候选 list 含 `CKBD12...ULVT`，剥前缀后 P1 命中 `CK*D12[A-Z]*ULVT`；不剥前缀则落到 *ULVT 宽松匹配，错过 CK 类。

### F. report 路由语义（U97/U115 两轮精化）
- `swap_ck_type.rpt`：**所有有替换方案的 cell**（CK-type VT 改名 + 非 CK 找到候选，不管是 CK 命中还是宽松命中）。
- `cannot_swap_to_CK_ULVT.rpt`：**只有确实换不了的**（候选列表空 / 无任何候选匹配）。
- U97 纠正：之前把宽松命中的也写进 cannot 是错的（宽松命中说明有 ULVT 候选，只是非 CK 类，仍算「有替换」）。
- U115 纠正：swap 漏了非 CK 找到候选的行，应包含所有有替换方案的。

## 判分「牙」设计

deliverable = check_ck_ulvt_report.tcl。check.py 用 **tclsh stub 模拟器**真跑候选脚本 on 隐藏 B 数据：
- stub get_clock_network_objects/get_object_name/get_attribute/get_libs/get_alternative_lib_cells/sizeof_collection/foreach_in_collection
- B 喂 11 个 cell（不同 PDK FSP51H302L7W40T7、不同 top chip2、不同 inst/ref、不同 alt 候选 list）
- source 候选脚本 → 产 3 个 report → 断言路由/分类/pick 正确
- 特别测 [A-Z] 约束：size=1 cell 的候选含 D10 CK cell，必须走 P2(CK*D4) 不走 P1(CK*D1 匹配 D10)
- 特别测库前缀剥离：B 候选带前缀，不剥则漏 CK 命中
- 结构断言：3 report 文件名 / get_clock_network_objects / get_alternative_lib_cells / \[A-Z\] 转义 / D4 兜底 / 前缀剥离 regexp

## 3 negative
- neg_stub: 空壳只 print 期望 report（stub puts），tclsh 跑无 procs/无 get_clock_network_objects → 结构断言 FAIL
- neg_nobracket: 不转义 [A-Z]（裸 `[A-Z]` 在 source 时 Tcl 命令替换报错）→ tclsh source 出错 returncode≠0 FAIL
- nod4: 删 P2 CK*D4*ULVT 兜底 → B buff5(size1, 候选含 D10+D4) 走不到 P2，落到 P3 CK*ULVT 选了 CKBD10 而非 CKBD4 → pick 断言 FAIL

## 参考脚本
落 .scratch/r1710/check_ck_ulvt_report_ref.tcl (199 行, verbatim from /home/e0045128/sandbox/pt/)。
