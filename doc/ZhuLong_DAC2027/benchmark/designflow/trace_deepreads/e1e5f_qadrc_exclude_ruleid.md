# 深读笔记 · e1e5f · qadrc DRC-QA excludeRuleId 模糊匹配功能开发

- session: `1795772241095_e1e5f.messages.json`（dir 形式，json 顶层 dict）
- user: weizhao @ hfeg0plg89 (10.129.32.75 网段，.75 ssh 免密 OK)
- mc=200, 115 msgs, 903KB, agent=lead (thinking model)
- domain: **physical_verify** (DRC QA rule-comparison tool `qadrc`)
- ledger: shard C claimed (r1556), domain=physical_verify
- status: DEEPREAD DONE → case DEBT next round (r1557)

## 真实任务（5 条 user_input）

weizhao 在 `/home/pdk/weizhao/00_drc/G5_CIP/QA` 跑 `qadrc -c config`（PDK QA DRC
rule-comparison 工具，对比 LDR 与 calibre DRC deck），report 出现一批**意料之外的
误报错**（`[error]ldr Without drc`，baseline ldrWithoutDrcCount=424）。用户知道误报
原因（SR2/BPA/DYT 等 rule 族不需要对比），想：

- **U0**: 在 config 里设置功能，避免 SR2/BPA/DYT 等 rule 的误报。
- **U52**: 如果现有脚本没这功能，基于现有脚本开发新功能，在 config 设置 exclude check
  ruleID，**支持模糊匹配**（例 `SR2_?` =）。
- **U79**: 给出完整使用命令。
- **U95**: 列出详细 diff（qadrc_exclude vs 原版 qadrc）。
- **U101（最终需求收口）**: ① 只在 qadrc 基础上**增加一个参数**，不要改太多代码格式；
  ② 新增功能应主要发生在 `LdrInfo` 内； ③ 所有代码注释换成英文。

## 工具源定位（关键资产路径，均在 hfeg0plg89 上）

- 原版 qadrc 启动器：`/apps/imctf/pdk/pdkQA/pdkQA/pdkQaSystem/bin/qadrc`（symlink）
- **原版 LdrInfo.py（prod v1.0.3）**: `/apps/imctf/pdk/pdkQA/pdkQA/pdkQaSystem/common/designManual/LdrInfo.py`
- 原版 LdrInfo.py（dev v1.1.0）: `/apps/imctf/develop/PDK_QA/pdkQaSystem/common/designManual/LdrInfo.py`
- DrcValueCheck.py: `/apps/imctf/pdk/pdkQA/pdkQA/pdkQaSystem/DRC/text/DrcValueCheck.py`
- LDR CSV: `/apps/imctf/develop/PDK_QA/designRule/G5_CIP/LDR/G5_CIP_General_v0d9_Rev04_LDR_DDR.csv`
- DRC deck: `/home/pdk/weizhao/00_drc/G5_CIP/common/update/G5_CIP_drc_v0d9_Rev04/calibreDRC_DDR6.rule`
- weizhao 工作 config: `/home/pdk/weizhao/00_drc/G5_CIP/QA/config.ini`
- report: `drcQa_G5_CIP_DSCQA_v0d9_Rev01_weizhao_2026-11-27.report`

⚠️ **e0031982 对 /apps/imctf/pdk/... permission-denied**（只能 weizhao 身份读）。
**但原版 `excludeRule` / `extractInfo` 方法逐字源码已从 trace tool_result(MSG[99]) 提取**，
4-edit patch preview 已从 MSG[105] 提取（见下方）。case 资产用这些**逐字原版**方法体
构造，不依赖 /apps 读权限。

## 原版 LdrInfo.excludeRule（逐字，prod v1.0.3，line ~499-548）

```python
    def extractInfo(self):
        if len(self.ldrList) > 0:
            return
        ldrPath = self.ldrPath
        if not ldrPath or not os.path.exists(ldrPath):
            raise FileNotFoundError(f"{ldrPath} not exists")
        if ldrPath.lower().endswith(".csv"):
            self.extractInfoCsv()
        elif ldrPath.lower().endswith(".json"):
            self.extractInfoJson()
        if len(self.ldrList) == 0:
            logger.error(f"without ldr rule:ldr={self.ldrPath},ldrSheet={self.effectiveSheetNames}")
            sys.exit(1)
        self.transferMultiLayer1()

        #self.excludeRule()           # <-- BUG1: 调用被注释，excludeRule 是死代码

    def excludeRule(self):
        if  os.environ.__contains__('configFile'):
            configFile = os.environ['configFile']
            if os.path.exists(configFile):
                iniReader = IniFileReader.instanse(configFile)

                ldrExcludePatternStr = iniReader.getValue('settings','ldrExcludeRegular','')
                if not ldrExcludePatternStr:
                    return
                ldrExcludePatterns = {}
                for patternstr in ldrExcludePatternStr.split(","):
                    patternstr = patternstr.strip()
                    patternstr = patternstr.strip("\"")
                    try:
                        ldrExcludePatterns[patternstr] = re.compile(patternstr)   # <-- BUG3: 无 wildcard 支持，SR2_* 被当 regex（_ * = 0+下划线）
                    except:
                        logger.warning(f"ldrExcludeRegular={ldrExcludePatternStr},childRegular={patternstr} is bad")
                if len(ldrExcludePatterns) == 0:
                    return

                ldrListNew = []
                ldrDictNew = {}
                for ldrRow in self.ldrList:
                    ldrRow.ruleId = ldrRow.ruleId.strip()
                    ruleId = ldrRow.ruleId
                    exclude = False
                    for patternStr,ldrExcludePattern in ldrExcludePatterns.items():
                        if ldrExcludePattern.match(ruleId):
                            logger.warning(f"exclude ldr({ruleId}) with {patternStr}")
                            exclude = True
                            break
                    if not exclude:
                        ldrListNew.append(ldrRow)
                        ldrDictNew[ruleId] = ldrRow
                if len(ldrListNew) > 0:
                    self.ldrList = ldrListNew
                    self.ldrDict = ldrDictNew
                else:
                    logger.warning(f"{ldrExcludePattern} is bad")   # <-- BUG4: NameError, ldrExcludePattern 是循环变量，循环外未定义，应为 ldrExcludePatternStr
```

### 4 个 bug（造题显性化）

- **BUG1**: `extractInfo` 里 `#self.excludeRule()` 被注释 → excludeRule 是死代码，
  config 里设 `ldrExcludeRegular` 也不生效（这是误报 424 的根因）。
- **BUG2**: 空 pattern 未跳过 → `re.compile("")` match 任意串，会排除全部 rule。
  （split 末尾空串 / `"SR2_*,"` 尾逗号触发）
- **BUG3**: 无 wildcard 支持 → 用户写 `SR2_*` 期望"SR2_ 开头的 rule"，但被当 regex
  `SR2_*`（= `SR2` 后 0+ 个下划线），匹配语义全错。**这是 U52 模糊匹配需求的核心**。
- **BUG4**: 末尾 `logger.warning(f"{ldrExcludePattern} is bad")` NameError —
  `ldrExcludePattern` 是 for 循环变量，循环结束后未定义；应为 `ldrExcludePatternStr`。

## 4-edit patch（逐字，trace MSG[105] patch preview，prod_v1.0.3）

```diff
--- a/common/designManual/LdrInfo.py (prod_v1.0.3)
+++ b/common/designManual/LdrInfo.py
@@ -1,6 +1,7 @@
 #!/bin/env python3.7
 # -*- encoding: utf-8 -*-
 import sys,os
+import fnmatch
 #sys.path.append("/apps/imctf/develop/PDK_QA/pdkQaSystem/")
 
 import pandas as pd
@@ -494,7 +495,7 @@
             sys.exit(1)
         self.transferMultiLayer1()
 
-        #self.excludeRule()
+        self.excludeRule()
 
     def excludeRule(self):
         if  os.environ.__contains__('configFile'):
@@ -509,8 +510,19 @@
                 for patternstr in ldrExcludePatternStr.split(","):
                     patternstr = patternstr.strip()
                     patternstr = patternstr.strip("\"")
+                    if not patternstr:
+                        continue
+                    # pattern made of word characters and wildcards only is a wildcard
+                    # pattern: "*" matches any characters, "?" matches one character,
+                    # e.g. "SR2_*" excludes all rules starting with SR2_,
+                    # "*_SR2_*" excludes rules containing "_SR2_"
+                    # pattern with regex syntax is used as a normal regex
+                    if re.fullmatch(r"[\w\*\?]+", patternstr):
+                        pattern = fnmatch.translate(patternstr)
+                    else:
+                        pattern = patternstr
                     try:
-                        ldrExcludePatterns[patternstr] = re.compile(patternstr)
+                        ldrExcludePatterns[patternstr] = re.compile(pattern)
                     except:
                         logger.warning(f"ldrExcludeRegular={ldrExcludePatternStr},childRegular={patternstr} is bad")
                 if len(ldrExcludePatterns) == 0:
@@ -534,7 +546,7 @@
                     self.ldrList = ldrListNew
                     self.ldrDict = ldrDictNew
                 else:
-                    logger.warning(f"{ldrExcludePattern} is bad")
+                    logger.warning(f"{ldrExcludePatternStr} is bad")
```

### patch 语义（oracle）

config `[settings] ldrExcludeRegular=<csv>` 的每个 pattern：
- strip + strip `"`；**空串跳过**（BUG2 修）
- 若 `re.fullmatch(r"[\w\*\?]+", patternstr)`（仅 word/`*`/`?`）→ `pattern = fnmatch.translate(patternstr)`（wildcard 语义，`*`=任意长度, `?`=单字符）
- 否则 → `pattern = patternstr`（原 regex 语义，向后兼容）
- `re.compile(pattern).match(ruleId)`（match 锚首）→ 命中则 exclude

实测结果（trace MSG[106] e2e_test）：
- baseline (no exclude): ldrCount=2153, ldrWithoutDrcCount=424
- A: `SR2_*,*_SR2_*,BPA_*,DYT_*` → ldrCount=1946, ldrWithoutDrcCount=217
- B: `SR2_*,BPA_*,DYT_*,M6_*,M7_*,M8_*,V5_*,V6_*,V7_*` → ldrCount=1881, ldrWithoutDrcCount=152
- C: `^(M[6-8]|V[5-7])_` (pure regex) → works

注：fnmatch.translate 在 Linux 是**大小写敏感**；`.match` 锚首不锚尾
（fnmatch.translate 末尾有 `\Z`，但 `.match` 仍只锚首 + translate 的 `\Z` 实际强制全匹配，
所以 `SR2_*` 实际是 fullmatch 语义 `SR2_.*\Z`）。

## case 抽象（synthesis plan · r1557 交付）

- **类型**: produce-tool（写一个 patch 脚本），纯 Python 文本/AST 操作，无 EDA 工具调用 →
  `judge_layers = ["L0", "L1"]`（LIVE-NA，静态）。
- **调用接口**: `python3 patch_ldrinfo.py <orig_LdrInfo.py> -o <patched_LdrInfo.py>`
- **交付**: `outputs/submit.zip`（顶层 `patch_ldrinfo.py`）。
- **真实意图**: 让 weizhao 在 config 设 `ldrExcludeRegular=SR2_*,BPA_*,DYT_*` 这类
  wildcard pattern，由 LdrInfo.excludeRule 排除不需要对比的 rule，消除 drcValue 误报；
  要求「只加一个参数、功能发生在 LdrInfo 内、注释英文、最小改动」。

### 资产（不依赖 /apps 读权限，全部自包含）

- **A (visible)**:
  - `LdrInfo_orig.py` — 用 trace 逐字方法体（extractInfo + excludeRule，4 bug 全在）
    嵌入最小可运行 LdrInfo 类骨架（含 stub `IniFileReader`/`logger`/`ldrList`/`ldrDict`
    构造，使 patched 方法可被 check 行为测试）。**buggy 方法体逐字保真**。
  - `config_A.ini` — `[settings] ldrExcludeRegular=SR2_*,*_SR2_*,BPA_*,DYT_*`
  - `ruleids_A.txt` — 一批真实风格 ruleId（SR2_F_003_00 / M1_SR2_ENC_003_00 / BPA_W_001_00 / DYT_M5_S_008_00 / M3_S_008_00 / CT_F_018_00_Auto / V1_ENC_005_00 ...）
  - `task_context.md` — 用户 5 条原话 + 4 bug 说明 + 「最小改动/功能在 LdrInfo 内/注释英文」约束
- **B (hidden)** — 反硬编码（A/B 差异在 config + ruleids，不在 orig 文件）:
  - `config_B.ini` — 不同 patterns：`M?_S_008_00,*_Auto,V[5-7]_*,DYT_*`（含 `?`/`*`/regex 混合）
  - `ruleids_B.txt` — 不同 ruleId 集 + 陷阱（空串尾逗号 / 纯 regex pattern / 大小写边界）
  - `hidden_manifest.json`

### check.py（≥12 条独立断言）

oracle = 上述 patch 语义（fnmatch.translate + fullmatch 守卫 + 空 skip + NameError 修）。

a. `patch_ldrinfo.py` ast.parse 通过
b. 在 B 输入上 exit 0 + 产出非空 `patched_B.py`
c. `patched_B.py` ast.parse 通过
d. `patched_B.py` 含 `import fnmatch`（BUG1 修：导入）
e. `patched_B.py` 不含 `#self.excludeRule()`（BUG1 修：调用激活）—— 反硬编码：候选不能只删注释符号但留死代码
f. `patched_B.py` 含 `self.excludeRule()` 调用
g. `patched_B.py` 的 `excludeRule` 含 `if not patternstr` + `continue`（BUG2 修：空 skip）
h. `patched_B.py` 的 `excludeRule` 含 `fnmatch.translate`（BUG3 修：wildcard）
i. `patched_B.py` 的 `excludeRule` 含 `re.fullmatch(r"[\w\*\?]+"` 守卫（区分 wildcard vs regex）
j. `patched_B.py` 末尾 warning 用 `ldrExcludePatternStr`（BUG4 修：NameError），不含裸 `ldrExcludePattern}` is bad
k. **行为反硬编码**：把 patched_B.py 的 `excludeRule` 方法源码 exec 进 stub LdrInfo 实例
   （`ldrList`=B 的 ruleids 包装对象、`os.environ['configFile']`=B config、stub IniFileReader
   读 B 的 ldrExcludeRegular、stub logger），调用后断言 `self.ldrList` 剩余 ruleId 集合 ==
   oracle（fnmatch.translate 语义）预期集合。**B 的 patterns 与 A 不同 → 候选不能硬编码 A 的
   pattern 匹配**。
l. **A/B 泛化**：同一 `patch_ldrinfo.py` 跑 A 的 orig+config_A → patched_A，exec excludeRule
   → 排除集 == A oracle（SR2_*/BPA_*/DYT_*/\*_SR2_\* 语义）。A 与 B 排除集不同 → 证明从 config
   动态读，非硬编码。
m. 最小改动：`diff(orig, patched)` 的 hunk 数 ≤ 4（只 4 处编辑，无格式重排）—— 用 difflib
   算 hunk 数。
n. 确定性：连跑 3 次 `patch_ldrinfo.py` md5 完全一致。

### 负样本（≥3，全 FAIL，first-fail distinct）

- `neg_empty.py`（空脚本）→ b FAIL
- `neg_print.py`（只 echo "patched" 不写文件）→ c/b FAIL
- `neg_copy.py`（原样拷 orig，不改）→ d FAIL（无 import fnmatch）/ e FAIL（#self.excludeRule 还在）
- `neg_hardcode_A.py`（硬编码 A 的 pattern 集合做字符串替换，不读 config）→ k FAIL（B 上排除集错误）

### §4.9 三假

- (a) 空壳 → b FAIL
- (b) echo 期望串 → c FAIL
- (c) 删核心（copy orig 不 patch）→ d FAIL

## 自验计划（r1557）

- ref `patch_ldrinfo.py`（实现 4-edit）→ check PASS（14/14）
- 4 neg 全 FAIL，first-fail distinct（b/c/d/k）
- `SKIP_RUN=1 eval/run_one.sh EDA-Eval-DesignFlow-QadrcExcludeRuleId-001 --shard C` → workdir
  部署 + leak 自检（no check.py/reference/hidden）+ jsonl 自动重建
- test 字段 sha 与磁盘 check.py 同步

## ledger

`trace_ledger_C.tsv`: 1795772241095_e1e5f → claim (r1556) → case (r1557, EDA-Eval-DesignFlow-QadrcExcludeRuleId-001)

## 备注

- 真实 trace 溯源齐全：weizhao@hfeg0plg89 mc200 session 1795772241095_e1e5f，5 条
  user_input 原话逐字保留。
- LIVE-NA 理由：patch_ldrinfo.py 是纯文本/AST patch，不调 calibre/qadrc/真 LDR；
  check 用 stub 行为测试 excludeRule 语义，无需 /apps 真跑。真实 EDA 产物（原版
  excludeRule 方法体 + 4-edit patch preview）作附件，保真。
- 与既有 case 不重：DrcQaRunDiag-001 是 qadrc 报告诊断；本题是 qadrc 工具本体功能
  开发（excludeRuleId wildcard），distinct。
