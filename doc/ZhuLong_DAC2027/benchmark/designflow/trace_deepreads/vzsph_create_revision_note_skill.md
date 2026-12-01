# vzsph — taodu create_revision_note skill (deepread)

- session: 1795852472759_vzsph.messages.json (taodu@hfeg0pkn002, mc=98, 127 msgs, 465KB)
- domain: schematic_netlist (Virtuoso SKILL procedure development)
- FRESH: not in any ledger (claimed r2000 D)

## 用户意图 (msg0)
开发基于 Virtuoso 平台的 Agent skill — circuit_assistant 下的 **create revision note** agent skill。
- 参考 /home/taodu/.cline/skills/circuit_assistant 结构 + /apps/imctf/.../CXMTseRevisionNote.il
- 用户输入 libName/cellName/viewName；viewName 不输入时默认 "schematic" 并告知用户
- 只支持 schematic view 类型，其他报错
- dbOpenCellViewByType **5 参数 append 模式**打开，记录 cvId（替代 cv=geGetEditRep()）
- 用户输入 net 配置参数，无默认的均为必填

## 关键产物
- `CCScreateRevisionNote.il` — SKILL procedure（headless 版，原 CXMTseRevisionNote 是 GUI 版）
- `SKILL.md` — skill 定义 + 路由
- 实战调用 (msg99): 给 CADTest1/AF_AryDecCtrl2 加 note，描述 "CAD agent skill note"，位置 10:15

## 核心逻辑（msg36 内联实现 = 最终版）

### CCScreateRevisionNoteNum(val) — 数值转换
- numberp -> 直接返回
- stringp -> errset(evalstring) -> 若 numberp 返回，否则 nil
- 否则 nil

### CCScreateRevisionNotePoint(pt) — 坐标解析
- list(x y) 且都是 number -> 原样返回
- string -> parseString(pt ": ") -> 两段各转 number -> list(x y)
- 否则 nil

### CCScreateRevisionNoteText(date revision owner description) — 文本布局
```
descList = parseString(description "\n")
descFinal = car(descList)
foreach(desc cdr(descList)
    descFinal = strcat(descFinal "\n               " desc))   ;; 15 空格缩进
noteItem = strcat("Date        : " date "\n"
                  "Revision    : " revision "\n"
                  "Owner       : " owner "\n"
                  "Description : " descFinal)
```
- 空 description -> " "（单空格）
- 标签字段补齐到 11 字符 + ": "（=14 字符前缀）：
  - "Date" + 8 spaces, "Revision" + 4 spaces, "Owner" + 7 spaces, "Description" + 1 space
- 多行 description 续行 = 15 空格缩进（msg42 确认：与参考脚本 "\n               " 一致 = 15 空格，非 16）

### 主函数 CCScreateRevisionNote(libName cellName notePoint @key ...)
- @key 参数: viewName="schematic", date=getCurrentTime(), revision="RevA", owner=getShellEnvVar("USER"), height="0.0625", description="", newFlag=t
- msg26: 不能同时用 @optional 和 @key，改为纯 @key
- view 非 schematic -> 编辑前报错（msg64: 非法 view 从不触碰数据库）
- newFlag=nil + headless 无选中集 -> 报错（msg70-72）

## 落盘属性 (msg55/109)
- note label 在 cv->shapes 里，objType=="label"
- isRev 属性 = "TRUE"（字符串，非 t）
- textHeight 存为字符串 "0.0625"，读回也是字符串
- xy 坐标 = (10.0 15.0)

## 实测输出样例 (msg109)
```
TEXT = "Date        : Nov 28 20:02:53 2026\nRevision    : RevA\nOwner       : taodu\nDescription : CAD agent skill note"
xy = (10.0 15.0)  textHeight = "0.0625"  height = 0.0625
```

## reframe
offline-python-reframe (LIVE-NA，纯文本生成 + 输入解析无 EDA tool 依赖)
- judge_layers = [L0, L1]，无 check_live
- A=visible 单行 description config, B=hidden 多行 description + 不同参数
- 参考生成器 revnote_ref.py: parse_number/parse_point/validate_view/build_note_text/main
- 核心验点: 11 字符标签补齐、15 空格续行缩进、数值/坐标解析、view 校验、空 description->空格
