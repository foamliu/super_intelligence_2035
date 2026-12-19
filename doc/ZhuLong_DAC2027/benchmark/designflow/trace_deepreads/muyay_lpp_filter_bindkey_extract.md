# Deepread: 1796087577216_muyay (stivens @ hfeg0plg11, mc301, layout_aether)

**Session**: `/home/stivens/.cline/data/sessions/1796087577216_muyay/1796087577216_muyay.messages.json` (1.036MB, 237 msgs)
**User**: stivens (drgqaw group), AetherADV Layout Editor
**Cell**: drgqa_array_core / Ary16G_A / layout (read-only lib)

## 用户真实意图（8 段 user_input 逐字）

1. `帮我load ('/home/stivens/stivens.py')` — 加载个人脚本集（stivens.py 内 load Aetherscript.py / auto_m0a_v2.py / bindkey.py）
2. `帮我打开 library是drgqa_array_core cell是Ary16G_A view是layout的版图` — 打开目标 layout
3. `display resource editor设置merge /proj/train/drgqa_V0/workdir/stivens/display.drf settings中grid minor spaceing设置为0` — drf merge + grid 设置
4. `grid设置为0.0001` — grid minor spacing = 0.0001 um
5. `调用grid修改的快捷键是e` — Settings form bindkey = E
6. `成功了么 我看你打开了七八个layout每次都会弹窗WARNING: Library "drgqa_array_core" is Read Only` — 质疑是否真生效 + read-only 警告
7. （1601ch）`并没有设置成功 现在格点还是0.01 ...` — 贴 Aether-LE Settings 文档（Grid: Minor Spacing / Major Step / X/Y Snap / Type / Brightness / Instance ...），称 GUI 仍显示 0.01
8. `读取 /home/stivens/stivens.py这个脚本扣出ctrl+0的代码另存为一个脚本并命名为layerfilter` — 从 stivens.py（实为它 load 的 Aetherscript.py）提取 ctrl+0 的 LppFilter 代码，另存为 layerfilter.py

## 两条主线

### 主线 A：grid minor spacing 设置（msg#0–204，未完全闭合）
- DBU = 10000 dbu/um（`techGetDBUPerUUEx`），0.0001 um = 1 dbu → `SleDrawArea.setGridLen(1)`
- `getGridLen()` 回读 = 1 dbu（API 层成功），但 GUI Settings form 的 Minor Spacing 仍显示 0.01（100 dbu）
- 排查方向：多窗口枚举（实际只 1 个 workbench + 1 个 Ary16G_A layout，非多窗口问题）→ AetherADV 模式 vs 普通 Aether → Settings form 字段名探测（CWidget_find / aeGetFromWidgetByName / dumpObjectTree 均未命中 widget 名）→ 结论：setGridLen 改 drawarea，Settings form 的 Minor Spacing 是打开时缓存的旧值，重新打开应显示 0.0001
- 关键 API 链：`aeGetActiveDa()` → `da.setGridLen(1)` / `da.getGridLen()` / `da.getGridMulti()` / `da.getGridStyle()`；`sleRedraw()`；`drLoadDrf(file)`；`sleGuiSettings()` 打开 Settings form
- 本线是 GUI 交互调试，离线不可判分，**不作为合成子任务**

### 主线 B：ctrl+0 LppFilter 代码提取（msg#205–236，闭合）★ 合成子任务来源
- 用户要：从 stivens.py 扣出 ctrl+0 代码 → 另存 layerfilter.py
- ctrl+0 代码实位于 Aetherscript.py（stivens.py 第 1 行 `load('/home/stivens/Aetherscript.py')`）
- Aetherscript.py 中 ctrl+0 绑定：`ae.aeSetBindKeys("layout", [["ctrl+0","LppFilter_gui()"]])`
- **LppFilter_gui()**：`hiCreateStringField` + `hiCreateAppForm`（OKCancel，callback=`classify_excute(filter.value)`）+ `.show()`
- **contains_any(values)**：case-insensitive 子串匹配 implant 关键词表 `["nsd","psd","nl","pl","pch","nch","dgx","kgx","sgd","pmr","pdr","sab","pcp"]`；命中且 `("NSD","drawing") not in lswGetAllLppPairs()` → `lswChangeLayerSet("implant",True)` 预加载 implant 层集
- **classify_excute(values)** ★ 核心：whitespace 分词 → 按前缀分 4 桶
  - `~token` → values_and（LppFilter_and，findwith=3，逐词 pnlSetNoneVisible(True)）
  - `!token` → values_not（LppFilter_not，findwith=0，逐词 pnlSetNoneVisible(True)）
  - `+token` → values_or（LppFilter_or，findwith=0，逐词 pnlSetAllVisible(True)）
  - plain token → base_parts → values_with = " ".join（LppFilter_with，findwith=1，select first lpp，pnlSetNoneVisible(False)+pnlSetAllVisible(True)）
  - 每个 token 还 `rstrip(',')`；空 token 丢弃
  - dispatch 顺序：with → and → not → or（仅非空桶）
- agent 工作：读 stivens.py + Aetherscript.py → 识别 ctrl+0 代码在 Aetherscript.py → 提取 LppFilter_gui/contains_any/classify_excute/LppFilter_with/and/not/or + bindkey → port SKILL 风格 `hiCreate*`/`caar`/`cadar` 到 pyAether `ae.aeCreate*`/`ae.caar`/`ae.cadar`（RAG 查到 aeCreateStringField/aeCreateAppForm/aeDisplayForm/aeBaseAppFormCallBack）→ 写 layerfilter.py → py_compile SYNTAX_OK → sandbox 验证所有 API 存在（ALL_APIS_EXIST）→ aeDisplayForm 在 headless 超时（预期，模态 GUI）→ 回调类创建 OK

## 合成 reframe
- 沙盒无 live LSW / Aether GUI，pnlSetSearchText/lswChangeLayerSet 等真副作用不可判分
- 抽离离线可判分子任务：**layer filter 表达式分类器 + 执行计划生成器** `plan_lpp_filter(filter_text, lpp_pairs) -> dict`
- 输入：filter 字符串 + 当前 lpp pairs 快照（list of [layer,purpose]）
- 输出：implant 预加载决策 + 4 桶分类 + with_text + 有序 ops（每 op 含 handler/findwith/ordered search_texts/ordered visibility actions/clear_search/reset_findwith）
- 完整保留 classify_excute 的分词/前缀/逗号/空 token/implant 子串匹配/dispatch 顺序语义
- A=可见（3 case），B/B2/B3=隐藏（不同 filter + 不同 snapshot，含空串/纯逗号/混合大小写 implant/NSD drawing 在与不在/+~! 组合）

## trace_source
- user=stivens, host=hfeg0plg11, session_file=1796087577216_muyay, match_count=301
- real_task_summary: AetherADV layout editor 维护 ctrl+0 LppFilter bindkey skill（从 stivens.py/Aetherscript.py 提取 LppFilter_gui+classify_excute+LppFilter_with/and/not/or，port 到 pyAether，另存 layerfilter.py）
